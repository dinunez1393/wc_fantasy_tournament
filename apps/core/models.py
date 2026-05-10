from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator
from django.utils.text import slugify
from django.utils.translation import get_language

# Create your models here.


class User(AbstractUser):
    email = models.EmailField(blank=True)
    phone_number = models.CharField(max_length=20, blank=True)
    slug = models.SlugField(unique=True, default="", blank=True, db_index=True, null=False)

    def save(self, *args, **kwargs):
        self.first_name = self.first_name.strip().title()
        self.last_name = self.last_name.strip().title()
        # auto-generate username: fist_name.last_name
        self.username = f"{self.first_name or 'admin'}.{self.last_name or 'user'}".lower()
        if not self.slug:
            self.slug = slugify(f"{self.first_name} {self.last_name}").lower()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.username


class UserScore(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="score")
    user_score = models.IntegerField(null=False, default=0, validators=[MinValueValidator(0)])
    num_matches_right_guessed = models.IntegerField(null=False, default=0, validators=[MinValueValidator(0)])
    num_matches_right_score = models.IntegerField(null=False, default=0, validators=[MinValueValidator(0)])
    total_predictions = models.IntegerField(null=False, default=0, validators=[MinValueValidator(0)])
    last_updated = models.DateTimeField(auto_now=True)  # auto_now updates everytime the record is saved

    def __str__(self):
        return f"{self.user.first_name} {self.user.last_name} | {self.user.username}"


class Nation(models.Model):
    name = models.CharField(max_length=100)
    name_es = models.CharField(max_length=100)
    flag_img = models.ImageField(upload_to="nations/", null=True, blank=True)

    def get_name(self):
        lang = get_language()
        if lang == "es":
            return self.name_es
        return self.name

    def __str__(self):
        return self.name


class TournamentPhase(models.Model):
    name = models.CharField(max_length=20)
    name_es = models.CharField(max_length=20)
    is_group_stage = models.BooleanField(default=True)

    def get_name(self):
        lang = get_language()
        if lang == "es":
            return self.name_es
        return self.name

    def __str__(self):
        return self.name


class Match(models.Model):
    class Meta:
        constraints = [
            models.UniqueConstraint(
            fields=["rival1", "rival2", "tournament_phase"],
            name="unique_match_pair"
        )
            ]

    tournament_phase = models.ForeignKey(TournamentPhase, on_delete=models.CASCADE)

    rival1 = models.ForeignKey(
        Nation,
        on_delete=models.CASCADE,
        related_name="matches_as_rival1"  # Reverse access name. Needed when more than one FK to the same table
    )

    rival2 = models.ForeignKey(
        Nation,
        on_delete=models.CASCADE,
        related_name="matches_as_rival2"
    )

    slug = models.SlugField(default="", blank=True, db_index=True, null=False, unique=True)

    rival1_score_under90 = models.IntegerField(null=True, blank=True, validators=[MinValueValidator(0)])
    rival2_score_under90 = models.IntegerField(null=True, blank=True, validators=[MinValueValidator(0)])
    rival1_score_et = models.IntegerField(null=True, blank=True, validators=[MinValueValidator(0)])
    rival2_score_et = models.IntegerField(null=True, blank=True, validators=[MinValueValidator(0)])
    rival1_score_ps = models.IntegerField(null=True, blank=True, validators=[MinValueValidator(0)])
    rival2_score_ps = models.IntegerField(null=True, blank=True, validators=[MinValueValidator(0)])
    match_datetime = models.DateTimeField(null=False, blank=False)

    def save(self, *args, **kwargs):
        if not self.slug and self.rival1 and self.rival2:
            self.slug = slugify(f"{self.rival1} vs {self.rival2} {self.tournament_phase}")
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.rival1} vs {self.rival2}"


class UserPredictions(models.Model):
    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "match"],
                name="unique_user_predictions"
            )
        ]

    match = models.ForeignKey(Match, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)

    rival1_score_under90_prediction = models.IntegerField(null=True, blank=True, validators=[MinValueValidator(0)])
    rival2_score_under90_prediction = models.IntegerField(null=True, blank=True, validators=[MinValueValidator(0)])
    rival1_score_et_prediction = models.IntegerField(null=True, blank=True, validators=[MinValueValidator(0)])
    rival2_score_et_prediction = models.IntegerField(null=True, blank=True, validators=[MinValueValidator(0)])
    rival1_score_ps_prediction = models.IntegerField(null=True, blank=True, validators=[MinValueValidator(0)])
    rival2_score_ps_prediction = models.IntegerField(null=True, blank=True, validators=[MinValueValidator(0)])
    is_match_result_right_guessed = models.BooleanField(default=False)
    is_score_right_guessed = models.BooleanField(default=False)
    is_late_submission = models.BooleanField(default=False)
    points_earned = models.IntegerField(null=True, blank=True, validators=[MinValueValidator(0)])
    last_updated = models.DateTimeField(auto_now=True)
    last_allowed_edit = models.DateTimeField(null=True, blank=True, default=None)

    def __str__(self):
        return f"{self.match}"


class ScoringSystem(models.Model):
    score = models.IntegerField(validators=[MinValueValidator(-1)])
    description = models.CharField(max_length=200)
    description_es = models.CharField(max_length=200)
    is_bonus_points = models.BooleanField(default=False)

    def get_description(self):
        lang = get_language()
        if lang == "es":
            return self.description_es
        return self.description

    def __str__(self):
        return f"{self.score} points"


class PointsBreakdown(models.Model):
    user_prediction = models.ForeignKey(UserPredictions, on_delete=models.CASCADE)
    score_obtained = models.ForeignKey(ScoringSystem, on_delete=models.CASCADE)

    def __str__(self):
        return (f"{self.user_prediction.user}: {self.user_prediction.match.tournament_phase} | "
                f"{self.user_prediction.match}: {self.score_obtained}")


class Invitee(models.Model):
    first_name = models.CharField(max_length=40)
    last_name = models.CharField(max_length=40)

    def __str__(self):
        return f"{self.first_name} {self.last_name}".title()


class CurrentTournamentPhase(models.Model):
    current_phase = models.OneToOneField(TournamentPhase, on_delete=models.CASCADE)

    def __str__(self):
        return self.current_phase.name


class PrizeMoney(models.Model):
    prize_money = models.IntegerField(null=True, blank=True, validators=[MinValueValidator(0)])

    def __str__(self):
        return f"{self.prize_money}"
