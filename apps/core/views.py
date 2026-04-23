import json
from datetime import timedelta
from django.shortcuts import render, redirect
from django.http import JsonResponse, Http404
from django.views import View
from django.views.generic import TemplateView, CreateView
from django.views.decorators.csrf import csrf_exempt
from django.contrib import messages
from django.contrib.auth.views import LoginView, PasswordChangeView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.utils.decorators import method_decorator
from django.utils import timezone
from django.utils.translation import gettext as _
from .forms import RegistrationForm, LoginForm
from .models import User, UserPredictions, Match, CurrentTournamentPhase
from utils.common_translations import MsgIndicator, TRANS_MSG
from utils.global_constants import Indicators, GlobalConstants


@method_decorator(csrf_exempt, name='dispatch')
class SetTimeZoneView(View):
    """Utility view to set the local timezone on every page load."""

    def post(self, request, *args, **kwargs):
        data = json.loads(request.body)
        tz = data.get("timezone")
        if tz:
            request.session['django_timezone'] = tz
        return JsonResponse({"status": "ok"})


def test_404(request):
    raise Http404("Test 404")


class HomeView(TemplateView):
    """The View for the Home page."""
    template_name = "core/index.html"

    def get_context_data(self, **kwargs):
        context = super(HomeView, self).get_context_data(**kwargs)
        context['site_title'] = TRANS_MSG.get(MsgIndicator.SITE_TITLE)
        context['home'] = TRANS_MSG.get(MsgIndicator.HOME)
        context['welcome'] = TRANS_MSG.get(MsgIndicator.WELCOME)
        context['current_time'] = timezone.now()

        return context


class RulesView(TemplateView):
    """The View for the Rules page."""
    template_name = "core/rules.html"

    def get_context_data(self, **kwargs):
        context = super(RulesView, self).get_context_data(**kwargs)
        context['site_title'] = TRANS_MSG.get(MsgIndicator.SITE_TITLE)
        context['rules'] = TRANS_MSG.get(MsgIndicator.RULES)
        context['register'] = TRANS_MSG.get(MsgIndicator.REGISTER)

        return context


class RegistrationView(CreateView):
    """The View for the Registration page."""
    model = User
    form_class = RegistrationForm
    template_name = "core/register.html"
    success_url = reverse_lazy("login")

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            messages.warning(
                request,
                _("To register a new user you need to log out first.")
            )
            return redirect("home")  # or "account"
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super(RegistrationView, self).get_context_data(**kwargs)
        context['site_title'] = TRANS_MSG.get(MsgIndicator.SITE_TITLE)
        context['register'] = TRANS_MSG.get(MsgIndicator.REGISTER)

        return context


class UserLoginView(LoginView):
    """The View for the Login page."""
    template_name = "core/login.html"
    authentication_form = LoginForm
    next_page = reverse_lazy("home")

    def get_context_data(self, **kwargs):
        context = super(UserLoginView, self).get_context_data(**kwargs)
        context['site_title'] = TRANS_MSG.get(MsgIndicator.SITE_TITLE)
        context['login'] = TRANS_MSG.get(MsgIndicator.LOGIN)

        return context


class UserAccountView(PasswordChangeView):
    template_name = "core/account.html"
    success_url = reverse_lazy("logout")

    def get_context_data(self, **kwargs):
        context = super(UserAccountView, self).get_context_data(**kwargs)
        context['site_title'] = TRANS_MSG.get(MsgIndicator.SITE_TITLE)
        context['username'] = TRANS_MSG.get(MsgIndicator.USERNAME)
        context['account'] = TRANS_MSG.get(MsgIndicator.ACCOUNT)

        return context


class UserPredictionsView(LoginRequiredMixin, View):
    """The View for the Predictions page of each user."""
    template_name = "core/predictions.html"

    def get(self, request):
        stage = request.GET.get("stage", "group")
        current_tournament_phase = CurrentTournamentPhase.objects.first()
        matches_predictions = UserPredictions.objects.filter(user=request.user)
        current_time = timezone.now()
        submission_cutoff = current_time + timedelta(hours=1)
        stage_with_empty = set()

        if stage == "group":
            matches_predictions = matches_predictions.filter(
                match__tournament_phase__is_group_stage=True
            )
        else:
            matches_predictions = matches_predictions.filter(
                match__tournament_phase__is_group_stage=False
            )

        matches_predictions = matches_predictions.order_by(
            "match__tournament_phase", "match__match_datetime"
        )

        # Getting the on-time cutoff display
        match_g = Match.objects.filter(
            tournament_phase__is_group_stage=True
        ).order_by("match_datetime").first()
        match_k = Match.objects.filter(
            tournament_phase__is_group_stage=False,
            tournament_phase_id=current_tournament_phase.current_phase_id  # Uses tournament phase ID
        ).order_by("match_datetime").first()

        ontime_cutoff_groups = match_g.match_datetime if match_g else None
        ontime_cutoff_ko = match_k.match_datetime if match_k else (current_time + timedelta(days=7))

        if current_tournament_phase.current_phase.is_group_stage:
            cutoff_time_display = ontime_cutoff_groups
        else:
            cutoff_time_display = ontime_cutoff_ko

        # Reminder context
        matches_predictions_for_reminder = UserPredictions.objects.filter(
            user=request.user,
            match__match_datetime__gte=submission_cutoff,
        ).order_by("match__match_datetime")
        for p in matches_predictions_for_reminder:
            if p.rival1_score_under90_prediction is None and p.rival2_score_under90_prediction is None:
                stage_with_empty.add(p.match.tournament_phase.get_name())

        context = self._build_context(
            predictions=matches_predictions,
            stage=stage,
            stage_with_empty=sorted(list(stage_with_empty)),
            cutoff_time_display=cutoff_time_display,
        )
        return render(request, self.template_name, context)

    def post(self, request):
        stage = request.GET.get("stage", "group")
        current_tournament_phase = CurrentTournamentPhase.objects.first()
        current_time = timezone.now()
        submission_cutoff = current_time + timedelta(hours=1)
        success_saves = []

        matches_predictions = UserPredictions.objects.filter(user=request.user)
        matches_predictions_to_validate = UserPredictions.objects.filter(
            user=request.user,
            match__match_datetime__gte=submission_cutoff,
        )

        # To render the correct tournament stage based on selected tab: groups or knockout
        if stage == "group":
            matches_predictions = matches_predictions.filter(
                match__tournament_phase__is_group_stage=True
            )
        else:
            matches_predictions = matches_predictions.filter(
                match__tournament_phase__is_group_stage=False
            )
        matches_predictions = matches_predictions.order_by(
            "match__tournament_phase", "match__match_datetime"
        )

        match_g = Match.objects.filter(
            tournament_phase__is_group_stage=True
        ).order_by("match_datetime").first()
        match_k = Match.objects.filter(
            tournament_phase__is_group_stage=False,
            tournament_phase_id=current_tournament_phase.current_phase_id  # Uses tournament phase ID
        ).order_by("match_datetime").first()

        ontime_cutoff_groups = match_g.match_datetime if match_g else None
        ontime_cutoff_ko = match_k.match_datetime if match_k else (current_time + timedelta(days=7))

        if current_tournament_phase.current_phase.is_group_stage:
            cutoff_time_display = ontime_cutoff_groups
        else:
            cutoff_time_display = ontime_cutoff_ko

        errors = {}  # match IDs that have any error
        sticky_values = {}  # only keep user input for fields with errors
        err_msg = None

        for p in matches_predictions_to_validate:
            match_str = f"{p.match.rival1.get_name()} vs. {p.match.rival2.get_name()}"
            tournament_stage_str = f"{p.match.tournament_phase.get_name()}"

            # input field names
            r1_name = f"r1_{p.match.id}"
            r2_name = f"r2_{p.match.id}"

            r1_val = request.POST.get(r1_name)
            r2_val = request.POST.get(r2_name)

            row_has_error = False

            # Validation
            if not r1_val and not r2_val:  # Skip when both are empty
                continue

            if not r1_val or not r2_val:
                row_has_error = True
                err_msg = _("%(stage)s: %(match)s → You need to fill scores for both teams.") % {
                    "stage": tournament_stage_str,
                    "match": match_str,
                }
            else:
                try:
                    r1_val = int(r1_val)
                    r2_val = int(r2_val)
                    if r1_val < 0 or r2_val < 0:
                        row_has_error = True
                        err_msg = _("%(stage)s: %(match)s → The score cannot be negative.") % {
                            "stage": tournament_stage_str,
                            "match": match_str,
                        }
                except ValueError:
                    row_has_error = True
                    err_msg = _("%(stage)s: %(match)s → Only enter numeric values.") % {
                        "stage": tournament_stage_str,
                        "match": match_str,
                    }

            # Separate Group Stage games and Knockout stage games
            # Only check if score for under 90' passed
            r1_name_et = r2_name_et = r1_name_pk = r2_name_pk = None
            r1_val_et = r2_val_et = r1_val_pk = r2_val_pk = None
            row_has_et = row_has_pk = False
            if not p.match.tournament_phase.is_group_stage and not row_has_error:
                # input field names
                r1_name_et = f"r1_et_{p.match.id}"
                r2_name_et = f"r2_et_{p.match.id}"
                r1_name_pk = f"r1_pk_{p.match.id}"
                r2_name_pk = f"r2_pk_{p.match.id}"

                r1_val_et = request.POST.get(r1_name_et)
                r2_val_et = request.POST.get(r2_name_et)
                r1_val_pk = request.POST.get(r1_name_pk)
                r2_val_pk = request.POST.get(r2_name_pk)

                # Extra Time validation
                if (r1_val != r2_val) and (not r1_val_et and not r2_val_et):
                    pass  # When no input is submitted for E.T.
                elif (r1_val_et and not r2_val_et) or (not r1_val_et and r2_val_et):
                    row_has_error = True
                    err_msg = _("%(stage)s: %(match)s → When filling E.T. you must enter a score for both teams.") % {
                        "stage": tournament_stage_str,
                        "match": match_str,
                    }
                else:
                    if r1_val == r2_val:  # To move to E.T. and P.K., first score must be tied
                        if not r1_val_et or not r2_val_et:
                            row_has_error = True
                            err_msg = _(
                                "%(stage)s: %(match)s → If the score for the first 90 minutes ends in a draw, you must fill E.T.") % {
                                          "stage": tournament_stage_str,
                                          "match": match_str,
                                      }
                        else:
                            try:
                                r1_val_et = int(r1_val_et)
                                r2_val_et = int(r2_val_et)
                                if r1_val_et < 0 or r2_val_et < 0:
                                    row_has_error = True
                                    err_msg = _("%(stage)s: %(match)s → The E.T. score cannot be negative.") % {
                                        "stage": tournament_stage_str,
                                        "match": match_str,
                                    }
                                elif r1_val_et < r1_val or r2_val_et < r2_val:
                                    row_has_error = True
                                    err_msg = _(
                                        "%(stage)s: %(match)s → The E.T. score must either be the same as the 90 minutes score or greater.") % {
                                                  "stage": tournament_stage_str,
                                                  "match": match_str,
                                              }
                                else:
                                    row_has_et = True
                            except ValueError:
                                row_has_error = True
                                err_msg = _("%(stage)s: %(match)s → Only enter numeric values for E.T.") % {
                                    "stage": tournament_stage_str,
                                    "match": match_str,
                                }
                    else:
                        row_has_error = True
                        err_msg = _(
                            "%(stage)s: %(match)s → To enter a score for E.T., the score for the first 90 minutes must end in a draw.") % {
                                      "stage": tournament_stage_str,
                                      "match": match_str,
                                  }

                # P.K. Validation
                if row_has_et and (r1_val_et != r2_val_et) and (not r1_val_pk and not r2_val_pk):
                    pass  # When no input is submitted for P.K.
                elif (r1_val_pk and not r2_val_pk) or (not r1_val_pk and r2_val_pk):
                    row_has_error = True
                    err_msg = _("%(stage)s: %(match)s → When filling P.K. you must enter a score for both teams.") % {
                        "stage": tournament_stage_str,
                        "match": match_str,
                    }
                else:
                    if r1_val_et == r2_val_et:  # To move to P.K., E.T. score must be tied
                        if not r1_val_pk or not r2_val_pk:
                            row_has_error = True
                            err_msg = _(
                                "%(stage)s: %(match)s → If the score for E.T. ends in a draw, you must fill P.K.") % {
                                          "stage": tournament_stage_str,
                                          "match": match_str,
                                      }
                        else:
                            try:
                                r1_val_pk = int(r1_val_pk)
                                r2_val_pk = int(r2_val_pk)
                                if r1_val_pk < 0 or r2_val_pk < 0:
                                    row_has_error = True
                                    err_msg = _("%(stage)s: %(match)s → The P.K. score cannot be negative.") % {
                                        "stage": tournament_stage_str,
                                        "match": match_str,
                                    }
                                elif r1_val_pk == r2_val_pk:
                                    row_has_error = True
                                    err_msg = _(
                                        "%(stage)s: %(match)s → The P.K. score cannot end in a draw.") % {
                                                  "stage": tournament_stage_str,
                                                  "match": match_str,
                                              }
                                else:
                                    row_has_pk = True
                            except ValueError:
                                row_has_error = True
                                err_msg = _("%(stage)s: %(match)s → Only enter numeric values for P.K.") % {
                                    "stage": tournament_stage_str,
                                    "match": match_str,
                                }
                    else:
                        row_has_error = True
                        err_msg = _(
                            "%(stage)s: %(match)s → To enter a score for P.K., the score for E.T. must end in a draw.") % {
                                      "stage": tournament_stage_str,
                                      "match": match_str,
                                  }

            if row_has_error:
                errors[p.match.id] = err_msg
                sticky_values[r1_name] = r1_val
                sticky_values[r2_name] = r2_val
                # Sticky for E.T. and P.K.
                if not p.match.tournament_phase.is_group_stage:
                    sticky_values[r1_name_et] = r1_val_et
                    sticky_values[r2_name_et] = r2_val_et
                    sticky_values[r1_name_pk] = r1_val_pk
                    sticky_values[r2_name_pk] = r2_val_pk
            else:
                # save immediately if valid
                p.last_allowed_edit = current_time

                # Check if submission is late or on time
                if p.match.tournament_phase.is_group_stage:  # Group stage
                    if current_time > ontime_cutoff_groups:
                        p.is_late_submission = True
                else:  # Knock-out stage
                    if current_time > ontime_cutoff_ko:
                        p.is_late_submission = True

                p.rival1_score_under90_prediction = r1_val
                p.rival2_score_under90_prediction = r2_val

                # Knockout stage fields
                if row_has_et:
                    p.rival1_score_et_prediction = int(r1_val_et)
                    p.rival2_score_et_prediction = int(r2_val_et)
                if row_has_pk:
                    p.rival1_score_pk_prediction = int(r1_val_pk)
                    p.rival2_score_pk_prediction = int(r2_val_pk)
                p.save()
                success_saves.append(p.id)

        # Decide: redirect if no errors, render if there are errors
        if not errors:
            if success_saves:
                messages.success(request, _("Your predictions have been saved successfully."))
            return redirect("predictions")  # replace with your URL name
        else:
            context = self._build_context(
                predictions=matches_predictions,
                errors=errors,
                sticky_values=sticky_values,
                success_saves=True if success_saves else False,
                stage=stage,
                cutoff_time_display=cutoff_time_display,
            )
            return render(request, self.template_name, context)

    def _build_context(self, **extra_context):
        context = {
            "now_plus_1h": timezone.now() + timedelta(hours=1),
            "play": TRANS_MSG.get(MsgIndicator.PLAY),
            "site_title": TRANS_MSG.get(MsgIndicator.SITE_TITLE),
            "rules": TRANS_MSG.get(MsgIndicator.RULES),
            "save": TRANS_MSG.get(MsgIndicator.SAVE),
            "group_stage": TRANS_MSG.get(MsgIndicator.GROUP_STAGE),
            "knockout_stage": TRANS_MSG.get(MsgIndicator.KNOCKOUT_STAGE),
            "extra_time": TRANS_MSG.get(MsgIndicator.ET),
            "penalty_kicks": TRANS_MSG.get(MsgIndicator.PK),
        }
        context.update(extra_context)

        return context
