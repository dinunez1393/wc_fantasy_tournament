from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth import get_user_model
from .models import UserScore, Match, UserPredictions

User = get_user_model()


# Signal set-up to auto-create a UserScore record for every User created
@receiver(post_save, sender=User)
def create_user_score(sender, instance, created, **kwargs):
    if created:
        UserScore.objects.get_or_create(user=instance)


# Signal set-up to auto-create user prediction records for every new user
@receiver(post_save, sender=User)
def create_user_predictions_for_existing_matches(sender, instance, created, **kwargs):
    if created:
        matches = Match.objects.all()
        predictions = []

        for match in matches:
            if not UserPredictions.objects.filter(user=instance, match=match).exists():  # Skip duplicates
                predictions.append(UserPredictions(user=instance, match=match))
        if predictions:
            UserPredictions.objects.bulk_create(predictions)


# Signal set-up to auto-create user prediction records for every new match
@receiver(post_save, sender=Match)
def create_user_predictions_for_existing_users(sender, instance, created, **kwargs):
    if created:
        users = User.objects.all()
        predictions = []

        for user in users:
            if not UserPredictions.objects.filter(user=user, match=instance).exists():
                predictions.append(UserPredictions(user=user, match=instance))
        if predictions:
            UserPredictions.objects.bulk_create(predictions)
