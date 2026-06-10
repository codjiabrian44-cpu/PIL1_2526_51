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
        fields = ["id", "nom"]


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

    # Alias pour compatibilité frontend (first_name / last_name)
    first_name = serializers.CharField(source="prenom", read_only=True)
    last_name  = serializers.CharField(source="nom",    read_only=True)

    class Meta:
        model  = User
        fields = [
            "id", "prenom", "nom", "first_name", "last_name",
            "photo_profil", "filiere", "niveau", "bio",
            "competences", "disponibilites",
        ]


# ══════════════════════════════════════════════════════════
# UTILISATEUR — VUE PRIVÉE (soi-même)
# ══════════════════════════════════════════════════════════
class UserPrivateSerializer(serializers.ModelSerializer):
    competences    = UserSkillSerializer(many=True, read_only=True)
    disponibilites = DisponibiliteSerializer(many=True, read_only=True)

    # Alias pour compatibilité frontend (first_name / last_name)
    first_name = serializers.CharField(source="prenom", read_only=True)
    last_name  = serializers.CharField(source="nom",    read_only=True)

    class Meta:
        model  = User
        fields = [
            "id", "prenom", "nom", "first_name", "last_name",
            "email", "telephone",
            "photo_profil", "filiere", "niveau", "bio",
            "competences", "disponibilites",
        ]


# ══════════════════════════════════════════════════════════
# INSCRIPTION
# ══════════════════════════════════════════════════════════
class CompetenceInputSerializer(serializers.Serializer):
    """
    Format attendu depuis le frontend :
    { "matiere": "Python", "type": "strength" | "weakness" }
    On mappe : strength → maitrise, weakness → lacune
    """
    matiere = serializers.CharField(max_length=150)
    type    = serializers.ChoiceField(choices=["strength", "weakness", "maitrise", "lacune"])

    def to_internal_type(self, value):
        mapping = {"strength": "maitrise", "weakness": "lacune"}
        return mapping.get(value, value)


class RegisterSerializer(serializers.ModelSerializer):
    password         = serializers.CharField(write_only=True, validators=[validate_password])
    password_confirm = serializers.CharField(write_only=True)
    # Alias frontend → champs Django
    first_name = serializers.CharField(source="prenom", required=False, allow_blank=True)
    last_name  = serializers.CharField(source="nom",    required=False, allow_blank=True)
    # Compétences optionnelles à l'inscription
    competences = serializers.ListField(
        child=serializers.DictField(),
        required=False,
        write_only=True,
    )

    class Meta:
        model  = User
        fields = [
            "prenom", "nom", "first_name", "last_name",
            "email", "telephone",
            "filiere", "niveau",
            "password", "password_confirm",
            "competences",
        ]

    def validate(self, attrs):
        if attrs["password"] != attrs["password_confirm"]:
            raise serializers.ValidationError(
                {"password": "Les mots de passe ne correspondent pas."}
            )
        return attrs

    def create(self, validated_data):
        # Extraire les champs non-model
        validated_data.pop("password_confirm")
        password    = validated_data.pop("password")
        competences = validated_data.pop("competences", [])

        # Créer l'utilisateur
        user = User(**validated_data)
        user.set_password(password)
        user.save()

        # ── Sauvegarder les compétences ──────────────────────
        # Mapping type frontend → type Django
        type_map = {
            "strength": "maitrise",
            "weakness": "lacune",
            "maitrise": "maitrise",
            "lacune":   "lacune",
        }

        for comp in competences:
            matiere = str(comp.get("matiere", "")).strip()
            type_   = type_map.get(str(comp.get("type", "")), "")

            if not matiere or not type_:
                continue  # Ignorer les entrées invalides

            # Créer la compétence si elle n'existe pas
            skill, _ = Skill.objects.get_or_create(
                nom__iexact=matiere,
                defaults={"nom": matiere}
            )

            # Créer le lien user ↔ compétence (sans doublon)
            UserSkill.objects.get_or_create(
                user=user,
                skill=skill,
                type=type_
            )

        return user


# ══════════════════════════════════════════════════════════
# CONNEXION
# ══════════════════════════════════════════════════════════
class LoginSerializer(serializers.Serializer):
    identifier = serializers.CharField()   # email ou téléphone
    password   = serializers.CharField(write_only=True)

    def validate(self, attrs):
        identifier = attrs.get("identifier", "").strip()
        password   = attrs.get("password", "")

        # Chercher par email d'abord, puis par téléphone
        user = None
        try:
            u = User.objects.get(email__iexact=identifier)
            user = authenticate(username=u.email, password=password)
        except User.DoesNotExist:
            try:
                u = User.objects.get(telephone=identifier)
                user = authenticate(username=u.email, password=password)
            except User.DoesNotExist:
                pass

        if not user:
            raise serializers.ValidationError(
                "Identifiants incorrects. Vérifiez votre email/téléphone et mot de passe."
            )
        if not user.is_active:
            raise serializers.ValidationError("Ce compte est désactivé.")

        attrs["user"] = user
        return attrs


# ══════════════════════════════════════════════════════════
# MISE À JOUR DU PROFIL
# ══════════════════════════════════════════════════════════
class UserUpdateSerializer(serializers.ModelSerializer):
    # Alias frontend
    first_name = serializers.CharField(source="prenom", required=False, allow_blank=True)
    last_name  = serializers.CharField(source="nom",    required=False, allow_blank=True)

    class Meta:
        model  = User
        fields = [
            "prenom", "nom", "first_name", "last_name",
            "telephone", "photo_profil", "filiere", "niveau", "bio",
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
