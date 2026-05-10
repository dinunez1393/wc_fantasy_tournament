from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import (User, UserScore, Nation, TournamentPhase, Match, UserPredictions, ScoringSystem, PointsBreakdown,
                     Invitee, CurrentTournamentPhase, PrizeMoney)


# Register your models here.

class CustomUserAdmin(UserAdmin):
    list_display = UserAdmin.list_display + ("phone_number", "id",)

    fieldsets = UserAdmin.fieldsets + (
        ("Additional info", {"fields": ("phone_number",)}),
    )


class UserScoreAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "user_score", "num_matches_right_guessed", "num_matches_right_score",
                    "total_predictions", "last_updated")


class MatchAdmin(admin.ModelAdmin):
    readonly_fields = ("slug",)
    list_filter = ("tournament_phase", "rival1", "rival2")
    list_display = ("id", "rival1", "rival2", "tournament_phase", "rival1_score_under90", "rival2_score_under90",
                    "rival1_score_et", "rival2_score_et", "rival1_score_ps", "rival2_score_ps", "match_datetime")


class UserPredictionAdmin(admin.ModelAdmin):
    list_filer = ("match", "user", "last_updated")
    list_display = ("id", "user", "match", "rival1_score_under90_prediction", "rival2_score_under90_prediction",
                    "rival1_score_et_prediction", "rival2_score_et_prediction", "rival1_score_ps_prediction",
                    "rival2_score_ps_prediction", "is_match_result_right_guessed", "is_score_right_guessed",
                    "is_late_submission", "points_earned", "last_updated", "last_allowed_edit")


class TournamentPhaseAdmin(admin.ModelAdmin):
    list_filter = ("name", "is_group_stage")
    list_display = ("id", "name", "name_es", "is_group_stage")


class NationAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "name_es", "flag_img")


class ScoringSystemAdmin(admin.ModelAdmin):
    list_display = ("id", "score", "description", "is_bonus_points")


admin.site.register(User, CustomUserAdmin)
admin.site.register(UserScore, UserScoreAdmin)
admin.site.register(Match, MatchAdmin)
admin.site.register(UserPredictions, UserPredictionAdmin)
admin.site.register(Nation, NationAdmin)
admin.site.register(TournamentPhase, TournamentPhaseAdmin)
admin.site.register(ScoringSystem, ScoringSystemAdmin)
admin.site.register(PointsBreakdown)
admin.site.register(Invitee)
admin.site.register(CurrentTournamentPhase)
admin.site.register(PrizeMoney)
