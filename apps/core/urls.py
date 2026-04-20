from django.contrib.auth.views import LoginView
from django.urls import path
from django.contrib.auth.views import LogoutView
from .views import (HomeView, RegistrationView, UserLoginView, SetTimeZoneView, UserPredictionsView, UserAccountView,
                    test_404, RulesView)

urlpatterns = [
    path("", HomeView.as_view(), name="home"),
    path("register/", RegistrationView.as_view(), name="register"),
    path("login/", UserLoginView.as_view(), name="login"),
    path("logout/", LogoutView.as_view(next_page="home"), name="logout"),
    path("play/", UserPredictionsView.as_view(), name="predictions"),
    # path("play/<slug:slug>"),  # TODO -- HTML portion {% url 'match_detail' p.match.slug %}  -- https://chatgpt.com/c/69adbd4c-2de4-832b-84c0-4404191273e1
    path("set_timezone/", SetTimeZoneView.as_view(), name="set_timezone"),
    path("account/", UserAccountView.as_view(), name="account"),
    path("rules/", RulesView.as_view(), name="rules"),
    path("test-404/", test_404),
]
