# accounts/views.py

import random
import secrets

from django.conf import settings
from django.core.cache import cache
from django.core.mail import send_mail

from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken

from .models import User, UserSkill, Skill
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
    """POST /api/auth/register/"""
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            user   = serializer.save()
            tokens = get_tokens_for_user(user)
            return Response(
                {
                    "message": "Inscription réussie. Bienvenue sur IFRI MentorLink !",
                    "user":    UserPrivateSerializer(user).data,
                    "tokens":  tokens,
                },
                status=status.HTTP_201_CREATED,
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginView(APIView):
    """POST /api/auth/login/"""
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        # Accepte "identifier" (frontend fusionné) OU "email" (ancien format)
        data = request.data.copy()
        if "email" in data and "identifier" not in data:
            data["identifier"] = data["email"]

        serializer = LoginSerializer(data=data)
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
    """POST /api/auth/logout/"""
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
    """PUT /api/auth/change-password/"""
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
    Corps POST : { "matiere": "Python", "type": "maitrise"|"lacune"|"strength"|"weakness" }
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        competences = request.user.competences.all()
        return Response(
            UserSkillSerializer(competences, many=True).data,
            status=status.HTTP_200_OK,
        )

    def post(self, request):
        matiere = request.data.get('matiere', '').strip()
        type_   = request.data.get('type', '').strip()

        # Mapping frontend → Django
        type_map = {
            "strength": "maitrise",
            "weakness": "lacune",
            "maitrise": "maitrise",
            "lacune":   "lacune",
        }
        type_django = type_map.get(type_, "")

        if not matiere or not type_django:
            return Response(
                {'error': "Les champs 'matiere' et 'type' sont obligatoires. type = maitrise|lacune|strength|weakness"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        skill, _ = Skill.objects.get_or_create(
            nom__iexact=matiere,
            defaults={'nom': matiere}
        )

        competence, created = UserSkill.objects.get_or_create(
            user=request.user,
            skill=skill,
            type=type_django,
        )

        return Response(
            {
                'id':      competence.id,
                'matiere': skill.nom,
                'type':    competence.type,
                'skill':   skill.id,
            },
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )


class MyCompetenceDetailView(APIView):
    """DELETE /api/profile/me/competences/<id>/"""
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
# MATCHING
# ════════════════════════════════════════════════════════

class MatchingView(APIView):
    """
    GET /api/matching/
    Lance l'algorithme pour l'utilisateur connecté et retourne
    la liste des mentors compatibles triés par score.
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        from matching.algorithm import lancer_matching

        mentore = request.user

        # Vérifier que l'utilisateur a des lacunes
        lacunes = UserSkill.objects.filter(user=mentore, type='lacune')
        if not lacunes.exists():
            return Response(
                [],
                status=status.HTTP_200_OK,
            )

        try:
            resultats = lancer_matching(mentore)
        except Exception as e:
            return Response(
                {"error": f"Erreur lors du matching : {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        # Enrichir avec les infos du mentor pour le frontend
        enriched = []
        for r in resultats:
            try:
                mentor = User.objects.prefetch_related('competences__skill').get(pk=r['mentor_id'])
                competences = [
                    us.skill.nom
                    for us in mentor.competences.filter(type='maitrise')
                ]
                enriched.append({
                    "mentor_id":    mentor.id,
                    "mentor_nom":   mentor.nom,
                    "mentor_prenom": mentor.prenom,
                    "filiere":      mentor.filiere or "",
                    "niveau":       mentor.niveau  or "",
                    "bio":          mentor.bio     or "",
                    "score":        r["score"],
                    "skill":        r["skill"],
                    "competences":  competences,
                })
            except User.DoesNotExist:
                continue

        return Response(enriched, status=status.HTTP_200_OK)


# ════════════════════════════════════════════════════════
# PROFILS PUBLICS
# ════════════════════════════════════════════════════════

class UserListView(generics.ListAPIView):
    """GET /api/users/ — Liste tous les utilisateurs actifs sauf soi-même"""
    permission_classes = [permissions.IsAuthenticated]
    serializer_class   = UserPublicSerializer

    def get_queryset(self):
        return (
            User.objects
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
                .get(pk=pk)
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


# ════════════════════════════════════════════════════════
# RÉCUPÉRATION DE MOT DE PASSE
# ════════════════════════════════════════════════════════

class PasswordResetRequestView(APIView):
    """POST /api/auth/password-reset/"""
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        email = request.data.get("email", "").strip().lower()
        if not email:
            return Response(
                {"email": ["Ce champ est obligatoire."]},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            user = User.objects.get(email__iexact=email)
        except User.DoesNotExist:
            return Response(
                {"detail": "Si un compte correspond à cet email, un code a été envoyé."},
                status=status.HTTP_200_OK,
            )

        code      = str(random.randint(100000, 999999))
        cache_key = f"pwd_reset:{email}"
        cache.set(cache_key, code, timeout=600)

        send_mail(
            subject="IFRI MentorLink — Code de récupération",
            message=(
                f"Bonjour {user.prenom},\n\n"
                f"Votre code de récupération est : {code}\n\n"
                f"Ce code est valable 10 minutes.\n"
                f"Si vous n'avez pas fait cette demande, ignorez cet email.\n\n"
                f"— L'équipe IFRI MentorLink"
            ),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[email],
            fail_silently=False,
        )

        return Response(
            {"detail": "Si un compte correspond à cet email, un code a été envoyé."},
            status=status.HTTP_200_OK,
        )


class PasswordResetVerifyView(APIView):
    """POST /api/auth/password-reset/verify/"""
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        email = request.data.get("email", "").strip().lower()
        code  = request.data.get("code",  "").strip()

        if not email or not code:
            return Response(
                {"detail": "Les champs 'email' et 'code' sont obligatoires."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        cache_key   = f"pwd_reset:{email}"
        stored_code = cache.get(cache_key)

        if stored_code is None:
            return Response(
                {"detail": "Code expiré. Recommencez depuis le début."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if stored_code != code:
            return Response(
                {"detail": "Code incorrect."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        reset_token = secrets.token_urlsafe(32)
        cache.set(f"pwd_reset_token:{reset_token}", email, timeout=900)
        cache.delete(cache_key)

        return Response({"reset_token": reset_token}, status=status.HTTP_200_OK)


class PasswordResetConfirmView(APIView):
    """POST /api/auth/password-reset/confirm/"""
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        token                = request.data.get("token",                "").strip()
        new_password         = request.data.get("new_password",         "")
        new_password_confirm = request.data.get("new_password_confirm", "")

        if not token:
            return Response({"detail": "Token manquant."}, status=status.HTTP_400_BAD_REQUEST)
        if not new_password or not new_password_confirm:
            return Response({"detail": "Les deux champs mot de passe sont obligatoires."}, status=status.HTTP_400_BAD_REQUEST)
        if new_password != new_password_confirm:
            return Response({"new_password": ["Les mots de passe ne correspondent pas."]}, status=status.HTTP_400_BAD_REQUEST)
        if len(new_password) < 8:
            return Response({"new_password": ["Le mot de passe doit contenir au moins 8 caractères."]}, status=status.HTTP_400_BAD_REQUEST)

        token_key = f"pwd_reset_token:{token}"
        email     = cache.get(token_key)

        if email is None:
            return Response({"detail": "Token expiré ou invalide."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = User.objects.get(email__iexact=email)
        except User.DoesNotExist:
            return Response({"detail": "Utilisateur introuvable."}, status=status.HTTP_404_NOT_FOUND)

        user.set_password(new_password)
        user.save()
        cache.delete(token_key)

        return Response(
            {"detail": "Mot de passe réinitialisé avec succès."},
            status=status.HTTP_200_OK,
        )
