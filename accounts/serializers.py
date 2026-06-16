# accounts/serializers.py

from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from .models import Disponibilite, Skill, User, UserSkill


# ══════════════════════════════════════════════════════════
# COMPÉTENCES
# ══════════════════════════════════════════════════════════
class SkillSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Skill
        fields = ["id", "nom", "categorie"]


class UserSkillSerializer(serializers.ModelSerializer):
    skill_nom = serializers.CharField(source="skill.nom", read_only=True)

    class Meta:
        model  = UserSkill
        fields = ["id", "skill", "skill_nom", "type"]
        read_only_fields = ["id"]


# ══════════════════════════════════════════════════════════
# DISPONIBILITÉS
# ══════════════════════════════════════════════════════════
class DisponibiliteSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Disponibilite
        fields = ["id", "jour", "heure_debut", "heure_fin"]
        read_only_fields = ["id"]


# ══════════════════════════════════════════════════════════
# UTILISATEUR — VUE PUBLIQUE
# ══════════════════════════════════════════════════════════
class UserPublicSerializer(serializers.ModelSerializer):
    competences    = UserSkillSerializer(many=True, read_only=True)
    disponibilites = DisponibiliteSerializer(many=True, read_only=True)

    class Meta:
        model  = User
        fields = [
            "id", "prenom", "nom",
            "photo_profil", "filiere", "niveau", "bio",
            "competences", "disponibilites",
        ]


# ══════════════════════════════════════════════════════════
# UTILISATEUR — VUE PRIVÉE (soi-même)
# ══════════════════════════════════════════════════════════
class UserPrivateSerializer(serializers.ModelSerializer):
    competences    = UserSkillSerializer(many=True, read_only=True)
    disponibilites = DisponibiliteSerializer(many=True, read_only=True)

    class Meta:
        model  = User
        fields = [
            "id", "prenom", "nom", "email", "telephone",
            "photo_profil", "filiere", "niveau", "bio",
            "competences", "disponibilites",
        ]


# ══════════════════════════════════════════════════════════
# INSCRIPTION
# ══════════════════════════════════════════════════════════
class RegisterSerializer(serializers.ModelSerializer):
    password  = serializers.CharField(write_only=True, validators=[validate_password])
    password2 = serializers.CharField(write_only=True)

    class Meta:
        model  = User
        fields = [
            "prenom", "nom", "email", "telephone",
            "filiere", "niveau", "password", "password2"
        ]

    def validate(self, attrs):
        if attrs["password"] != attrs["password2"]:
            raise serializers.ValidationError(
                {"password": "Les mots de passe ne correspondent pas."}
            )
        return attrs

    def create(self, validated_data):
        validated_data.pop("password2")
        password = validated_data.pop("password")
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user


# ══════════════════════════════════════════════════════════
# CONNEXION
# ══════════════════════════════════════════════════════════
class LoginSerializer(serializers.Serializer):
    email    = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        user = authenticate(username=attrs["email"], password=attrs["password"])
        if not user:
            raise serializers.ValidationError("Email ou mot de passe incorrect.")
        if not user.is_active:
            raise serializers.ValidationError("Ce compte est désactivé.")
        attrs["user"] = user
        return attrs


# ══════════════════════════════════════════════════════════
# MISE À JOUR DU PROFIL
# ══════════════════════════════════════════════════════════
class UserUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model  = User
        fields = [
            "prenom", "nom", "telephone",
            "photo_profil", "filiere", "niveau", "bio",
        ]


# ══════════════════════════════════════════════════════════
# CHANGEMENT DE MOT DE PASSE
# ══════════════════════════════════════════════════════════
class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(
        write_only=True, validators=[validate_password]
    )

    def validate_old_password(self, value):
        user = self.context["request"].user
        if not user.check_password(value):
            raise serializers.ValidationError("Mot de passe actuel incorrect.")
        return value
