# matching/serializers.py

from rest_framework import serializers
from .models import Annonce, Match


# ══════════════════════════════════════════════════════════
# ANNONCE
# ══════════════════════════════════════════════════════════
class AnnonceSerializer(serializers.ModelSerializer):
    skill_nom = serializers.CharField(source='skill.nom', read_only=True)
    user_nom  = serializers.SerializerMethodField()

    class Meta:
        model  = Annonce
        fields = [
            'id', 'skill', 'skill_nom', 'user_nom',
            'type', 'format', 'description', 'active', 'created_at'
        ]
        read_only_fields = ['id', 'created_at', 'user_nom', 'skill_nom']

    def get_user_nom(self, obj):
        return f"{obj.user.prenom} {obj.user.nom}"


# ══════════════════════════════════════════════════════════
# MATCH
# ══════════════════════════════════════════════════════════
class MatchSerializer(serializers.ModelSerializer):
    mentor_nom  = serializers.SerializerMethodField()
    mentore_nom = serializers.SerializerMethodField()
    skill_nom   = serializers.CharField(source='skill.nom', read_only=True)

    class Meta:
        model  = Match
        fields = [
            'id', 'mentor_id', 'mentor_nom',
            'mentore_id', 'mentore_nom',
            'skill_id', 'skill_nom',
            'score', 'created_at'
        ]
        read_only_fields = [
            'id', 'mentor_id', 'mentor_nom',
            'mentore_id', 'mentore_nom',
            'skill_id', 'skill_nom',
            'score', 'created_at'
        ]

    def get_mentor_nom(self, obj):
        return f"{obj.mentor.prenom} {obj.mentor.nom}"

    def get_mentore_nom(self, obj):
        return f"{obj.mentore.prenom} {obj.mentore.nom}"
