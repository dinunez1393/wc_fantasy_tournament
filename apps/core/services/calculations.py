from django.utils import timezone
from apps.core.models import UserPredictions, ScoringSystem, PointsBreakdown, UserScore
from django.db.models import Sum


def calculate_prediction_scores():
    """
    Function to calculate users score per match prediction.
    """
    current_time = timezone.now()
    users_predictions = UserPredictions.objects.filter(
        points_earned__isnull=True,
        match__rival1_score_under90__isnull=False,
        match__match_datetime__lt=current_time
    )
    scoring_system = ScoringSystem.objects.all()

    print(f"Total new predictions score to calculate: {users_predictions.count()}")
    for p in users_predictions:
        p_score = 0  # Score for no submission or totally wrong prediction

        if p.rival1_score_under90_prediction is None:  # Empty submission = 0 points
            p.points_earned = p_score
            p.save()
            PointsBreakdown.objects.create(
                user_prediction=p,
                score_obtained=scoring_system.get(id=6),
            )
            print(f"Prediction saved: {p.match} | {p.match.tournament_phase} | {p.user} -- Points: {p_score}")
            continue
        elif (  # Correct match score = 5 points
                p.match.rival1_score_under90 == p.rival1_score_under90_prediction and
                p.match.rival2_score_under90 == p.rival2_score_under90_prediction
        ):
            p_score += 5
            p.is_match_result_right_guessed = True
            p.is_score_right_guessed = True
            PointsBreakdown.objects.create(
                user_prediction=p,
                score_obtained=scoring_system.get(id=1),
            )
        elif (  # Correct goal difference = 4 points
                (p.match.rival1_score_under90 - p.match.rival2_score_under90) ==
                (p.rival1_score_under90_prediction - p.rival2_score_under90_prediction)
        ):
            p_score += 4
            p.is_match_result_right_guessed = True
            PointsBreakdown.objects.create(
                user_prediction=p,
                score_obtained=scoring_system.get(id=2),
            )
        elif (  # Correct winner and score of one team = 3 points
                (
                    (p.match.rival1_score_under90 - p.match.rival2_score_under90) > 0 and
                    (p.rival1_score_under90_prediction - p.rival2_score_under90_prediction) > 0
                )
            or
                (
                    (p.match.rival1_score_under90 - p.match.rival2_score_under90) < 0 and
                    (p.rival1_score_under90_prediction - p.rival2_score_under90_prediction) < 0
                )
            and
                (
                    p.match.rival1_score_under90 == p.rival1_score_under90_prediction or
                    p.match.rival2_score_under90 == p.rival2_score_under90_prediction
                )
        ):
            p_score += 3
            p.is_match_result_right_guessed = True
            PointsBreakdown.objects.create(
                user_prediction=p,
                score_obtained=scoring_system.get(id=3),
            )
        elif (  # Correct winner = 2 points
                (
                    (p.match.rival1_score_under90 - p.match.rival2_score_under90) > 0 and
                    (p.rival1_score_under90_prediction - p.rival2_score_under90_prediction) > 0
                )
            or
                (
                    (p.match.rival1_score_under90 - p.match.rival2_score_under90) < 0 and
                    (p.rival1_score_under90_prediction - p.rival2_score_under90_prediction) < 0
                )
        ):
            p_score += 2
            p.is_match_result_right_guessed = True
            PointsBreakdown.objects.create(
                user_prediction=p,
                score_obtained=scoring_system.get(id=4),
            )
        elif (  # Wrong prediction, but right score for one team = 1 point
            p.match.rival1_score_under90 == p.rival1_score_under90_prediction or
            p.match.rival2_score_under90 == p.rival2_score_under90_prediction
        ):
            p_score += 1
            PointsBreakdown.objects.create(
                user_prediction=p,
                score_obtained=scoring_system.get(id=5),
            )
        else:  # Totally wrong prediction
            PointsBreakdown.objects.create(
                user_prediction=p,
                score_obtained=scoring_system.get(id=6),
            )

        # Bonus points on knockout stage
        if not p.match.tournament_phase.is_group_stage:
            # Match extended beyond 90 minutes = +1
            if p.match.rival1_score_et is not None and p.rival1_score_et_prediction is not None:
                p_score += 1
                PointsBreakdown.objects.create(
                    user_prediction=p,
                    score_obtained=scoring_system.get(id=8),
                )
                # Bonus points for E.T.
                if (  # Correct winner at E.T. = +1
                        (
                            (p.match.rival1_score_et - p.match.rival2_score_et) > 0 and
                            (p.rival1_score_et_prediction - p.rival2_score_et_prediction) > 0
                        )
                        or
                        (
                            (p.match.rival1_score_et - p.match.rival2_score_et) < 0 and
                            (p.rival1_score_et_prediction - p.rival2_score_et_prediction) < 0
                        )
                ):
                    p_score += 1
                    p.is_match_result_right_guessed = True
                    PointsBreakdown.objects.create(
                        user_prediction=p,
                        score_obtained=scoring_system.get(id=17),
                    )
                if (  # Correct score at E.T. = +4
                    p.match.rival1_score_et == p.rival1_score_et_prediction and
                    p.match.rival2_score_et == p.rival2_score_et_prediction
                ):
                    p_score += 4
                    p.is_match_result_right_guessed = True
                    p.is_score_right_guessed = True
                    PointsBreakdown.objects.create(
                        user_prediction=p,
                        score_obtained=scoring_system.get(id=9),
                    )
                elif (  # Correct goal difference at E.T. = +3
                    (p.match.rival1_score_et - p.match.rival2_score_et) ==
                    (p.rival1_score_et_prediction - p.rival2_score_et_prediction)
                ):
                    p_score += 3
                    p.is_match_result_right_guessed = True
                    PointsBreakdown.objects.create(
                        user_prediction=p,
                        score_obtained=scoring_system.get(id=11),
                    )
                elif (  # Correct winner and score of one team at E.T. = +2
                    (
                        (p.match.rival1_score_et - p.match.rival2_score_et) > 0 and
                        (p.rival1_score_et_prediction - p.rival2_score_et_prediction) > 0
                    )
                    or
                    (
                        (p.match.rival1_score_et - p.match.rival2_score_et) < 0 and
                        (p.rival1_score_et_prediction - p.rival2_score_et_prediction) < 0
                    )
                    and
                    (
                        p.match.rival1_score_et == p.rival1_score_et_prediction or
                        p.match.rival2_score_et == p.rival2_score_et_prediction
                    )
                ):
                    p_score += 2
                    PointsBreakdown.objects.create(
                        user_prediction=p,
                        score_obtained=scoring_system.get(id=13),
                    )
                elif (  # Wrong prediction, but right score for one team = 1 point
                    p.match.rival1_score_et == p.rival1_score_et_prediction or
                    p.match.rival2_score_et == p.rival2_score_et_prediction
                ):
                    p_score += 1
                    PointsBreakdown.objects.create(
                        user_prediction=p,
                        score_obtained=scoring_system.get(id=15),
                    )

                # Bonus points for P.K.
                if p.match.rival1_score_ps is not None and p.rival1_score_ps_prediction is not None:
                    if (  # Correct winner at P.K. = +1
                            (
                                (p.match.rival1_score_ps - p.match.rival2_score_ps) > 0 and
                                (p.rival1_score_ps_prediction - p.rival2_score_ps_prediction) > 0
                            )
                            or
                            (
                                (p.match.rival1_score_ps - p.match.rival2_score_ps) < 0 and
                                (p.rival1_score_ps_prediction - p.rival2_score_ps_prediction) < 0
                            )
                    ):
                        p_score += 1
                        p.is_match_result_right_guessed = True
                        PointsBreakdown.objects.create(
                            user_prediction=p,
                            score_obtained=scoring_system.get(id=17),
                        )
                    if (  # Correct score at P.K. = +4
                            p.match.rival1_score_ps == p.rival1_score_ps_prediction and
                            p.match.rival2_score_ps == p.rival2_score_ps_prediction
                    ):
                        p_score += 4
                        p.is_score_right_guessed = True
                        PointsBreakdown.objects.create(
                            user_prediction=p,
                            score_obtained=scoring_system.get(id=10),
                        )
                    elif (  # Correct goal difference at P.K. = +3
                            (p.match.rival1_score_ps - p.match.rival2_score_ps) ==
                            (p.rival1_score_ps_prediction - p.rival2_score_ps_prediction)
                    ):
                        p_score += 3
                        PointsBreakdown.objects.create(
                            user_prediction=p,
                            score_obtained=scoring_system.get(id=12),
                        )
                    elif (  # Correct winner and score of one team at P.K. = +2
                            (
                                    (p.match.rival1_score_ps - p.match.rival2_score_ps) > 0 and
                                    (p.rival1_score_ps_prediction - p.rival2_score_ps_prediction) > 0
                            )
                            or
                            (
                                    (p.match.rival1_score_ps - p.match.rival2_score_ps) < 0 and
                                    (p.rival1_score_ps_prediction - p.rival2_score_ps_prediction) < 0
                            )
                            and
                            (
                                    p.match.rival1_score_ps == p.rival1_score_ps_prediction or
                                    p.match.rival2_score_ps == p.rival2_score_ps_prediction
                            )
                    ):
                        p_score += 2
                        PointsBreakdown.objects.create(
                            user_prediction=p,
                            score_obtained=scoring_system.get(id=14),
                        )
                    elif (  # Wrong prediction, but right score for one team = 1 point
                            p.match.rival1_score_ps == p.rival1_score_ps_prediction or
                            p.match.rival2_score_ps == p.rival2_score_ps_prediction
                    ):
                        p_score += 1
                        PointsBreakdown.objects.create(
                            user_prediction=p,
                            score_obtained=scoring_system.get(id=16),
                        )
        # Late submission penalty: -1
        if p_score > 1 and p.is_late_submission:
            p_score -= 1

        # Save the score:
        p.points_earned = p_score
        p.save()
        print(f"Prediction saved: {p.match} | {p.match.tournament_phase} | {p.user} -- Points: {p_score}")


def calculate_users_score():
    """
    Function to calculate users score. This function re-calculates the entire set of a user scores each time it runs.
    i.e. It adds all prediction points for a user. It is non-cumulative.
    """
    users_predictions = UserPredictions.objects.filter(
        points_earned__isnull=False,
    )
    users_score = UserScore.objects.all()

    print(f"Total predictions score to sum up: {users_predictions.count()}")
    print(f"Total users: {users_score.count()}")
    for user_score in users_score:
        user_match_scores = users_predictions.filter(user=user_score.user)

        if user_match_scores.count() < 1:
            print(f"User '{user_score.user}' has no predictions.")
            continue

        user_score_sum = user_match_scores.aggregate(Sum('points_earned'))['points_earned__sum']
        user_score.user_score = user_score_sum
        user_score.num_matches_right_guessed = user_match_scores.filter(is_match_result_right_guessed=True).count()
        user_score.num_matches_right_score = user_match_scores.filter(is_score_right_guessed=True).count()
        user_score.total_predictions = user_match_scores.count()
        user_score.save()

        print(f"User score saved: '{user_score.user}' | {user_score_sum} points.")
