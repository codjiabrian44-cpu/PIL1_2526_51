# accounts/urls.py

from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from . import views

# Convention de nommage : 'accounts:<name>'
app_name = "accounts"

urlpatterns = [
    # ── Authentification ─────────────────────────────────
    path("auth/register/",        views.RegisterView.as_view(),       name="register"),
    path("auth/login/",           views.LoginView.as_view(),           name="login"),
    path("auth/logout/",          views.LogoutView.as_view(),          name="logout"),
    path("auth/change-password/", views.ChangePasswordView.as_view(),  name="change-password"),

    # Renouvellement automatique du token JWT (fourni par la librairie)
    path("auth/token/refresh/",   TokenRefreshView.as_view(),          name="token-refresh"),

    # ── Profil personnel ─────────────────────────────────
    path("profile/me/",           views.MeView.as_view(),              name="me"),
    path("profile/me/photo/",     views.ProfilePhotoView.as_view(),    name="me-photo"),

    # ── Compétences personnelles ─────────────────────────
    path("profile/me/competences/",
         views.MyCompetencesView.as_view(),     name="my-competences"),
    path("profile/me/competences/<int:pk>/",
         views.MyCompetenceDetailView.as_view(), name="competence-detail"),

    # ── Profils publics (pour le module Matching) ────────
    path("users/",        views.UserListView.as_view(),   name="user-list"),
    path("users/<int:pk>/", views.UserDetailView.as_view(), name="user-detail"),
]