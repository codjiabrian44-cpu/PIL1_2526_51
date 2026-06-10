# ============================================================
# APP SEANCES — serializers.py (CORRIGÉ)
# Transformation des modèles en JSON pour l'API
# ============================================================

from rest_framework import serializers
from django.contrib.auth import get_user_model
from skills.models import Skill
from .models import Session


# ──────────────────────────────────────────────────────────────
# SERIALIZERS LÉGERS (pour afficher dans les listes)
# ──────────────────────────────────────────────────────────────

class UserLightSerializer(serializers.Serializer):
    """
    Infos basiques d'un utilisateur.
    Utilisé pour afficher le mentor/mentoré dans une session.
    """
    id = serializers.IntegerField()
    prenom = serializers.CharField()
    nom    = serializers.CharField()
    photo_profil = serializers.CharField(allow_null=True)
    filiere = serializers.CharField()
    niveau = serializers.CharField()


class SkillLightSerializer(serializers.Serializer):
    """
    Infos basiques d'une compétence.
    """
    id = serializers.IntegerField()
    nom = serializers.CharField()


# ──────────────────────────────────────────────────────────────
# SERIALIZER PRINCIPAL
# ──────────────────────────────────────────────────────────────

class SessionSerializer(serializers.ModelSerializer):
    """
    Sérialise une Session complète.
    
    En LECTURE:
    - mentor et mentore sont des objets UserLightSerializer
    - skill est un objet SkillLightSerializer
    
    En ÉCRITURE (POST/PATCH):
    - mentor_id et skill_id sont des IDs numériques
    - mentore est défini automatiquement (utilisateur connecté)
    """

    # ──── LECTURE (objets imbriqués pour le frontend) ────
    mentor = UserLightSerializer(read_only=True)
    mentore = UserLightSerializer(read_only=True)
    skill = SkillLightSerializer(read_only=True)

    # ──── ÉCRITURE (IDs pour créer/modifier) ────
    mentor_id = serializers.PrimaryKeyRelatedField(
        write_only=True,
        queryset=get_user_model().objects.all(),
        source='mentor'
    )

    skill_id = serializers.PrimaryKeyRelatedField(
        write_only=True,
        queryset=Skill.objects.all(),
        source='skill',
        required=False,
        allow_null=True
    )

    class Meta:
        model = Session
        fields = [
            'id',
            # Participants (lecture + écriture)
            'mentor', 'mentor_id',
            'mentore',
            # Compétence (lecture + écriture)
            'skill', 'skill_id',
            # Détails de la session
            'format',
            'date_heure',
            'duree',
            'statut',
            'sujet',
            'lien_reunion',
            'lieu',
            'created_at',
        ]
        read_only_fields = [
            'id',
            'created_at',
            'mentore',  # défini automatiquement lors de la création
        ]

    def validate(self, data):
        """
        Validations métier.
        """
        mentor = data.get('mentor')
        mentore = self.context['request'].user

        # Vérification 1: mentor ≠ mentore
        if mentor and mentor == mentore:
            raise serializers.ValidationError(
                "Vous ne pouvez pas créer une session avec vous-même."
            )

        # Vérification 2: lien pour sessions en ligne
        format_session = data.get('format')
        lien = data.get('lien_reunion')

        if format_session == 'en_ligne' and not lien:
            raise serializers.ValidationError(
                "Un lien de réunion est obligatoire pour une session en ligne."
            )

        # Vérification 3: lieu pour sessions en présentiel
        lieu = data.get('lieu')
        if format_session == 'presentiel' and not lieu:
            raise serializers.ValidationError(
                "Une adresse/salle est obligatoire pour une session en présentiel."
            )

        return data

    def to_representation(self, instance):
        """
        Personnaliser la représentation JSON en sortie.
       
        """
        ret = super().to_representation(instance)

        # Ajouter le statut lisible
        ret['statut_label'] = instance.get_statut_display()

        # Ajouter si la session est à venir
        ret['est_a_venir'] = instance.est_a_venir

        return ret
