# accounts/serializers.py

from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from .models import Competence, Filiere, Niveau, Profile, User


# ══════════════════════════════════════════════════════════
# COMPÉTENCES
# ══════════════════════════════════════════════════════════
class CompetenceSerializer(serializers.ModelSerializer):
    """Lit et crée les compétences d'un utilisateur."""

    class Meta:
        model = Competence
        fields = ["id", "matiere", "type"]
        read_only_fields = ["id"]


# ══════════════════════════════════════════════════════════
# PROFIL
# ══════════════════════════════════════════════════════════
class ProfileSerializer(serializers.ModelSerializer):
    """Lit et modifie les détails du profil (filière, bio, etc.)."""

    class Meta:
        model = Profile
        fields = [
            "photo", "filiere", "niveau",
            "bio", "disponibilites", "interets",
            "updated_at",
        ]
        read_only_fields = ["updated_at"]


# ══════════════════════════════════════════════════════════
# UTILISATEUR — VUE PUBLIQUE (ce que les autres voient)
# ══════════════════════════════════════════════════════════
class UserPublicSerializer(serializers.ModelSerializer):
    """
    Données visibles par les autres utilisateurs.
    Utilisé par le module Matching de tes coéquipiers.
    On n'expose PAS l'email ni le téléphone (vie privée).
    """
    profile = ProfileSerializer(read_only=True)
    competences = CompetenceSerializer(many=True, read_only=True)

    class Meta:
        model = User
        fields = ["id", "first_name", "last_name", "profile", "competences"]


# ══════════════════════════════════════════════════════════
# UTILISATEUR — VUE PRIVÉE (ce que SOI-MÊME on voit)
# ══════════════════════════════════════════════════════════
class UserPrivateSerializer(serializers.ModelSerializer):
    """
    Données complètes de l'utilisateur connecté.
    Inclut email, téléphone, profil et compétences.
    """
    profile = ProfileSerializer(read_only=True)
    competences = CompetenceSerializer(many=True, read_only=True)

    class Meta:
        model = User
        fields = [
            "id", "email", "phone_number",
            "first_name", "last_name",
            "profile", "competences",
            "date_joined", "last_login",
        ]
        # Ces champs sont affichés mais ne peuvent pas être modifiés ici
        read_only_fields = ["id", "email", "date_joined", "last_login"]


# ══════════════════════════════════════════════════════════
# MISE À JOUR DES INFOS PERSONNELLES
# ══════════════════════════════════════════════════════════
class UserUpdateSerializer(serializers.ModelSerializer):
    """
    Permet de modifier : prénom, nom, téléphone.
    L'email ne peut PAS être changé (c'est l'identifiant de connexion).
    """

    class Meta:
        model = User
        fields = ["first_name", "last_name", "phone_number"]


# ══════════════════════════════════════════════════════════
# INSCRIPTION
# ══════════════════════════════════════════════════════════
class RegisterSerializer(serializers.ModelSerializer):
    """
    Valide et crée un nouvel utilisateur.
    Accepte des compétences initiales (optionnelles).
    """
    password = serializers.CharField(
        write_only=True,          # Ne sera JAMAIS retourné dans la réponse
        required=True,
        validators=[validate_password],  # Vérifie les règles Django (longueur, etc.)
        style={"input_type": "password"},
    )
    password_confirm = serializers.CharField(
        write_only=True,
        required=True,
        style={"input_type": "password"},
    )
    # Permet d'envoyer des compétences lors de l'inscription (facultatif)
    competences = CompetenceSerializer(many=True, required=False)

    class Meta:
        model = User
        fields = [
            "email", "phone_number",
            "first_name", "last_name",
            "password", "password_confirm",
            "competences",
        ]

    def validate_email(self, value):
        """Vérifie que l'email n'est pas déjà utilisé."""
        if User.objects.filter(email=value.lower()).exists():
            raise serializers.ValidationError(
                "Un compte avec cette adresse email existe déjà."
            )
        return value.lower()

    def validate_phone_number(self, value):
        """Vérifie que le téléphone n'est pas déjà utilisé."""
        if User.objects.filter(phone_number=value).exists():
            raise serializers.ValidationError(
                "Un compte avec ce numéro de téléphone existe déjà."
            )
        return value

    def validate(self, attrs):
        """Vérifie que les deux mots de passe sont identiques."""
        if attrs["password"] != attrs["password_confirm"]:
            raise serializers.ValidationError(
                {"password_confirm": "Les mots de passe ne correspondent pas."}
            )
        return attrs

    def create(self, validated_data):
        # Retire les champs qui ne sont pas dans le modèle User
        validated_data.pop("password_confirm")
        competences_data = validated_data.pop("competences", [])

        # Crée l'utilisateur (le signal créera le profil automatiquement)
        user = User.objects.create_user(**validated_data)

        # Crée les compétences si l'utilisateur en a fourni
        for comp in competences_data:
            Competence.objects.create(user=user, **comp)

        return user


# ══════════════════════════════════════════════════════════
# CONNEXION
# ══════════════════════════════════════════════════════════
class LoginSerializer(serializers.Serializer):
    """
    Valide les identifiants de connexion.
    Accepte email OU numéro de téléphone comme identifiant.
    """
    identifier = serializers.CharField(
        help_text="Votre adresse email OU votre numéro de téléphone"
    )
    password = serializers.CharField(
        write_only=True,
        style={"input_type": "password"},
    )

    def validate(self, attrs):
        identifier = attrs.get("identifier", "").strip()
        password = attrs.get("password")

        # Détermine si c'est un email ou un téléphone
        is_email = "@" in identifier

        try:
            if is_email:
                user = User.objects.get(email=identifier.lower())
            else:
                user = User.objects.get(phone_number=identifier)
        except User.DoesNotExist:
            # Message volontairement vague pour ne pas révéler
            # si un compte existe ou non (sécurité)
            raise serializers.ValidationError(
                {"non_field_errors": "Identifiants incorrects."}
            )

        # Vérifie le mot de passe
        if not user.check_password(password):
            raise serializers.ValidationError(
                {"non_field_errors": "Identifiants incorrects."}
            )

        # Vérifie que le compte est actif
        if not user.is_active:
            raise serializers.ValidationError(
                {"non_field_errors": "Ce compte a été désactivé."}
            )

        # Stocke l'objet user pour l'utiliser dans la vue
        attrs["user"] = user
        return attrs


# ══════════════════════════════════════════════════════════
# CHANGEMENT DE MOT DE PASSE
# ══════════════════════════════════════════════════════════
class ChangePasswordSerializer(serializers.Serializer):
    """Valide et change le mot de passe de l'utilisateur connecté."""
    old_password = serializers.CharField(
        write_only=True,
        style={"input_type": "password"},
    )
    new_password = serializers.CharField(
        write_only=True,
        validators=[validate_password],
        style={"input_type": "password"},
    )
    new_password_confirm = serializers.CharField(
        write_only=True,
        style={"input_type": "password"},
    )

    def validate_old_password(self, value):
        """Vérifie que l'ancien mot de passe est correct."""
        user = self.context["request"].user
        if not user.check_password(value):
            raise serializers.ValidationError("Le mot de passe actuel est incorrect.")
        return value

    def validate(self, attrs):
        if attrs["new_password"] != attrs["new_password_confirm"]:
            raise serializers.ValidationError(
                {"new_password_confirm": "Les nouveaux mots de passe ne correspondent pas."}
            )
        return attrs