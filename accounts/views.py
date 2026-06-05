# accounts/views.py

from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken

from .models import Competence, Profile, User
from .serializers import (
    ChangePasswordSerializer,
    CompetenceSerializer,
    LoginSerializer,
    ProfileSerializer,
    RegisterSerializer,
    UserPrivateSerializer,
    UserPublicSerializer,
    UserUpdateSerializer,
)


# ── Fonction utilitaire ──────────────────────────────────
def get_tokens_for_user(user):
    """
    Génère une paire de tokens JWT pour un utilisateur.

    ACCESS TOKEN  → carte d'identité numérique (durée courte : 2h)
                    Le frontend l'envoie avec chaque requête protégée.
    REFRESH TOKEN → permet de renouveler l'access token (durée longue : 7j)
                    sans demander le mot de passe à nouveau.
    """
    refresh = RefreshToken.for_user(user)
    return {
        "refresh": str(refresh),
        "access": str(refresh.access_token),
    }


# ════════════════════════════════════════════════════════
# AUTHENTIFICATION
# ════════════════════════════════════════════════════════

class RegisterView(APIView):
    """
    POST /api/auth/register/
    Inscription d'un nouvel utilisateur.
    Accessible sans être connecté.
    """
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            tokens = get_tokens_for_user(user)
            return Response(
                {
                    "message": "Inscription réussie. Bienvenue sur IFRI_MentorLink !",
                    "user": UserPrivateSerializer(user).data,
                    "tokens": tokens,
                },
                status=status.HTTP_201_CREATED,
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginView(APIView):
    """
    POST /api/auth/login/
    Connexion avec email OU téléphone + mot de passe.
    Retourne les tokens JWT.
    """
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.validated_data["user"]
            tokens = get_tokens_for_user(user)
            return Response(
                {
                    "message": f"Bienvenue, {user.get_full_name()} !",
                    "user": UserPrivateSerializer(user).data,
                    "tokens": tokens,
                },
                status=status.HTTP_200_OK,
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LogoutView(APIView):
    """
    POST /api/auth/logout/
    Déconnexion : invalide le refresh token côté serveur.
    Requiert d'être connecté (token access valide dans le header).
    """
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
            token.blacklist()  # Inscrit le token sur la liste noire
            return Response(
                {"message": "Déconnexion réussie."},
                status=status.HTTP_200_OK,
            )
        except TokenError:
            return Response(
                {"error": "Token invalide ou déjà expiré."},
                status=status.HTTP_400_BAD_REQUEST,
            )


class ChangePasswordView(APIView):
    """
    PUT /api/auth/change-password/
    Changer son mot de passe (utilisateur connecté uniquement).
    """
    permission_classes = [permissions.IsAuthenticated]

    def put(self, request):
        serializer = ChangePasswordSerializer(
            data=request.data,
            context={"request": request},  # Passe le user connecté au serializer
        )
        if serializer.is_valid():
            request.user.set_password(serializer.validated_data["new_password"])
            request.user.save()
            return Response(
                {"message": "Mot de passe modifié avec succès."},
                status=status.HTTP_200_OK,
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ════════════════════════════════════════════════════════
# PROFIL PERSONNEL
# ════════════════════════════════════════════════════════

class MeView(APIView):
    """
    GET /api/profile/me/  → Voir son profil complet
    PUT /api/profile/me/  → Modifier ses infos + profil en un seul appel

    Corps de la requête PUT (tous les champs sont optionnels) :
    {
        "first_name": "Brian",
        "last_name": "Mensah",
        "phone_number": "97000001",
        "filiere": "GL",
        "niveau": "L1",
        "bio": "Passionné de développement web",
        "disponibilites": "Lundi-Vendredi 17h-20h",
        "interets": "Django, Python"
    }
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        serializer = UserPrivateSerializer(request.user)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def put(self, request):
        user = request.user
        data = request.data

        # ── Mise à jour des champs User ──────────────────
        user_serializer = UserUpdateSerializer(user, data=data, partial=True)
        if not user_serializer.is_valid():
            return Response(user_serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        user_serializer.save()

        # ── Mise à jour des champs Profile ───────────────
        profile_serializer = ProfileSerializer(
            user.profile, data=data, partial=True
        )
        if not profile_serializer.is_valid():
            return Response(profile_serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        profile_serializer.save()

        # Retourne le profil complet mis à jour
        return Response(
            {
                "message": "Profil mis à jour avec succès.",
                "user": UserPrivateSerializer(user).data,
            },
            status=status.HTTP_200_OK,
        )


class ProfilePhotoView(APIView):
    """
    PUT /api/profile/me/photo/
    Upload ou modification de la photo de profil.
    La requête doit être de type multipart/form-data (pas JSON).
    """
    permission_classes = [permissions.IsAuthenticated]

    def put(self, request):
        if "photo" not in request.FILES:
            return Response(
                {"error": "Aucune photo fournie. Utilisez le champ 'photo'."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        profile = request.user.profile
        profile.photo = request.FILES["photo"]
        profile.save()

        photo_url = (
            request.build_absolute_uri(profile.photo.url)
            if profile.photo else None
        )
        return Response(
            {
                "message": "Photo de profil mise à jour.",
                "photo_url": photo_url,
            },
            status=status.HTTP_200_OK,
        )


# ════════════════════════════════════════════════════════
# COMPÉTENCES PERSONNELLES
# ════════════════════════════════════════════════════════

class MyCompetencesView(APIView):
    """
    GET  /api/profile/me/competences/  → Voir toutes ses compétences
    POST /api/profile/me/competences/  → Ajouter une compétence

    Corps POST :
    { "matiere": "Python", "type": "strength" }
    ou
    { "matiere": "Mathématiques", "type": "weakness" }
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        competences = request.user.competences.all()
        serializer = CompetenceSerializer(competences, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = CompetenceSerializer(data=request.data)
        if serializer.is_valid():
            # Associe automatiquement la compétence à l'utilisateur connecté
            serializer.save(user=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class MyCompetenceDetailView(APIView):
    """
    DELETE /api/profile/me/competences/<id>/
    Supprime une compétence.
    Sécurisé : on ne peut supprimer QUE ses propres compétences.
    """
    permission_classes = [permissions.IsAuthenticated]

    def delete(self, request, pk):
        try:
            # La double condition (pk ET user) empêche de supprimer
            # la compétence d'un autre utilisateur
            competence = Competence.objects.get(pk=pk, user=request.user)
        except Competence.DoesNotExist:
            return Response(
                {"error": "Compétence introuvable."},
                status=status.HTTP_404_NOT_FOUND,
            )
        competence.delete()
        return Response(
            {"message": "Compétence supprimée."},
            status=status.HTTP_200_OK,
        )


# ════════════════════════════════════════════════════════
# PROFILS PUBLICS (utilisés par le module Matching)
# ════════════════════════════════════════════════════════

class UserListView(generics.ListAPIView):
    """
    GET /api/users/
    Liste tous les utilisateurs actifs (sauf soi-même).
    Utilisé par le module de Matching pour proposer des mentors/mentorés.
    """
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = UserPublicSerializer

    def get_queryset(self):
        return (
            User.objects
            .filter(is_active=True)
            .exclude(id=self.request.user.id)
            .select_related("profile")          # Optimisation : évite les requêtes N+1
            .prefetch_related("competences")    # Optimisation : charge les compétences
        )


class UserDetailView(APIView):
    """
    GET /api/users/<id>/
    Voir le profil public d'un utilisateur spécifique.
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, pk):
        try:
            user = (
                User.objects
                .select_related("profile")
                .prefetch_related("competences")
                .get(pk=pk, is_active=True)
            )
        except User.DoesNotExist:
            return Response(
                {"error": "Utilisateur introuvable."},
                status=status.HTTP_404_NOT_FOUND,
            )
        serializer = UserPublicSerializer(user)
        return Response(serializer.data, status=status.HTTP_200_OK)