# accounts/views.py

from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken

from .models import User, UserSkill
from .serializers import (
    ChangePasswordSerializer,
    LoginSerializer,
    RegisterSerializer,
    UserPrivateSerializer,
    UserPublicSerializer,
    UserSkillSerializer,
    UserUpdateSerializer,
)


# ── Utilitaire JWT ───────────────────────────────────────
def get_tokens_for_user(user):
    refresh = RefreshToken.for_user(user)
    return {
        "refresh": str(refresh),
        "access":  str(refresh.access_token),
    }


# ════════════════════════════════════════════════════════
# AUTHENTIFICATION
# ════════════════════════════════════════════════════════

class RegisterView(APIView):
    """POST /api/auth/register/ — Inscription"""
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            user   = serializer.save()
            tokens = get_tokens_for_user(user)
            return Response(
                {
                    "message": "Inscription réussie. Bienvenue sur IFRI_MentorLink !",
                    "user":    UserPrivateSerializer(user).data,
                    "tokens":  tokens,
                },
                status=status.HTTP_201_CREATED,
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginView(APIView):
    """POST /api/auth/login/ — Connexion"""
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            user   = serializer.validated_data["user"]
            tokens = get_tokens_for_user(user)
            return Response(
                {
                    "message": f"Bienvenue, {user.prenom} {user.nom} !",
                    "user":    UserPrivateSerializer(user).data,
                    "tokens":  tokens,
                },
                status=status.HTTP_200_OK,
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LogoutView(APIView):
    """POST /api/auth/logout/ — Déconnexion (invalide le refresh token)"""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        refresh_token = request.data.get("refresh")
        if not refresh_token:
            return Response(
                {"error": "Le champ 'refresh' est requis."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            token = RefreshToken(refresh_token)
            token.blacklist()
            return Response({"message": "Déconnexion réussie."}, status=status.HTTP_200_OK)
        except TokenError:
            return Response(
                {"error": "Token invalide ou déjà expiré."},
                status=status.HTTP_400_BAD_REQUEST,
            )


class ChangePasswordView(APIView):
    """PUT /api/auth/change-password/ — Changer son mot de passe"""
    permission_classes = [permissions.IsAuthenticated]

    def put(self, request):
        serializer = ChangePasswordSerializer(
            data=request.data,
            context={"request": request},
        )
        if serializer.is_valid():
            request.user.set_password(serializer.validated_data["new_password"])
            request.user.save()
            return Response({"message": "Mot de passe modifié avec succès."})
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ════════════════════════════════════════════════════════
# PROFIL PERSONNEL
# ════════════════════════════════════════════════════════

class MeView(APIView):
    """
    GET /api/profile/me/  → Voir son profil complet
    PUT /api/profile/me/  → Modifier ses informations
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        return Response(
            UserPrivateSerializer(request.user).data,
            status=status.HTTP_200_OK,
        )

    def put(self, request):
        serializer = UserUpdateSerializer(
            request.user, data=request.data, partial=True
        )
        if serializer.is_valid():
            serializer.save()
            return Response(
                {
                    "message": "Profil mis à jour avec succès.",
                    "user":    UserPrivateSerializer(request.user).data,
                },
                status=status.HTTP_200_OK,
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ════════════════════════════════════════════════════════
# COMPÉTENCES PERSONNELLES
# ════════════════════════════════════════════════════════

class MyCompetencesView(APIView):
    """
    GET  /api/profile/me/competences/ → Voir ses compétences
    POST /api/profile/me/competences/ → Ajouter une compétence
    Corps POST : { "skill": <id>, "type": "offre"|"demande", "niveau": "L1" }
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        competences = request.user.competences.all()
        return Response(
            UserSkillSerializer(competences, many=True).data,
            status=status.HTTP_200_OK,
        )

    def post(self, request):
        serializer = UserSkillSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(user=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class MyCompetenceDetailView(APIView):
    """DELETE /api/profile/me/competences/<id>/ — Supprimer une compétence"""
    permission_classes = [permissions.IsAuthenticated]

    def delete(self, request, pk):
        try:
            competence = UserSkill.objects.get(pk=pk, user=request.user)
        except UserSkill.DoesNotExist:
            return Response(
                {"error": "Compétence introuvable."},
                status=status.HTTP_404_NOT_FOUND,
            )
        competence.delete()
        return Response({"message": "Compétence supprimée."}, status=status.HTTP_200_OK)


# ════════════════════════════════════════════════════════
# PROFILS PUBLICS (utilisés par le module Matching)
# ════════════════════════════════════════════════════════

class UserListView(generics.ListAPIView):
    """GET /api/users/ — Liste tous les utilisateurs actifs sauf soi-même"""
    permission_classes = [permissions.IsAuthenticated]
    serializer_class   = UserPublicSerializer

    def get_queryset(self):
        return (
            User.objects
            .filter(is_active=True)
            .exclude(id=self.request.user.id)
            .prefetch_related("competences", "disponibilites")
        )


class UserDetailView(APIView):
    """GET /api/users/<id>/ — Profil public d'un utilisateur"""
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, pk):
        try:
            user = (
                User.objects
                .prefetch_related("competences", "disponibilites")
                .get(pk=pk, is_active=True)
            )
        except User.DoesNotExist:
            return Response(
                {"error": "Utilisateur introuvable."},
                status=status.HTTP_404_NOT_FOUND,
            )
        return Response(
            UserPublicSerializer(user).data,
            status=status.HTTP_200_OK,
        )
