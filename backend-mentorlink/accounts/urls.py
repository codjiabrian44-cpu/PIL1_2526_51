# accounts/urls.py
from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from . import views

app_name = "accounts"

urlpatterns = [
    # ── Authentification ─────────────────────────────────
    path("auth/register/",        views.RegisterView.as_view(),        name="register"),
    path("auth/login/",           views.LoginView.as_view(),            name="login"),
    path("auth/logout/",          views.LogoutView.as_view(),           name="logout"),
    path("auth/change-password/", views.ChangePasswordView.as_view(),   name="change-password"),
    path("auth/token/refresh/",   TokenRefreshView.as_view(),           name="token-refresh"),

    # ── Récupération de mot de passe (3 étapes) ──────────
    path("auth/password-reset/",         views.PasswordResetRequestView.as_view(), name="password-reset-request"),
    path("auth/password-reset/verify/",  views.PasswordResetVerifyView.as_view(),  name="password-reset-verify"),
    path("auth/password-reset/confirm/", views.PasswordResetConfirmView.as_view(), name="password-reset-confirm"),

    # ── Profil personnel ─────────────────────────────────
    path("profile/me/", views.MeView.as_view(), name="me"),

    # ── Compétences personnelles ─────────────────────────
    path("profile/me/competences/",
         views.MyCompetencesView.as_view(),      name="my-competences"),
    path("profile/me/competences/<int:pk>/",
         views.MyCompetenceDetailView.as_view(), name="competence-detail"),

    # ── Matching ─────────────────────────────────────────
    path("matching/", views.MatchingView.as_view(), name="matching"),

    # ── Profils publics ──────────────────────────────────
    path("users/",          views.UserListView.as_view(),   name="user-list"),
    path("users/<int:pk>/", views.UserDetailView.as_view(), name="user-detail"),
]
