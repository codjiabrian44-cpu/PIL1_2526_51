# matching/serializers.py

from rest_framework import serializers
from accounts.models import User
from .models import Annonce, Match, Conversation, Message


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


# ══════════════════════════════════════════════════════════
# MESSAGE
# ══════════════════════════════════════════════════════════
class MessageSerializer(serializers.ModelSerializer):
    expediteur_nom = serializers.SerializerMethodField()

    class Meta:
        model  = Message
        fields = [
            'id', 'conversation_id', 'expediteur_id',
            'expediteur_nom', 'contenu', 'lu', 'envoye_le'
        ]
        read_only_fields = [
            'id', 'conversation_id', 'expediteur_id',
            'expediteur_nom', 'lu', 'envoye_le'
        ]

    def get_expediteur_nom(self, obj):
        return f"{obj.expediteur.prenom} {obj.expediteur.nom}"


# ══════════════════════════════════════════════════════════
# CONVERSATION
# ══════════════════════════════════════════════════════════
class ConversationSerializer(serializers.ModelSerializer):
    user1_nom       = serializers.SerializerMethodField()
    user2_nom       = serializers.SerializerMethodField()
    dernier_message = serializers.SerializerMethodField()

    class Meta:
        model  = Conversation
        fields = [
            'id', 'user1_id', 'user1_nom',
            'user2_id', 'user2_nom',
            'created_at', 'dernier_message'
        ]
        read_only_fields = [
            'id', 'user1_id', 'user1_nom',
            'user2_id', 'user2_nom',
            'created_at', 'dernier_message'
        ]

    def get_user1_nom(self, obj):
        return f"{obj.user1.prenom} {obj.user1.nom}"

    def get_user2_nom(self, obj):
        return f"{obj.user2.prenom} {obj.user2.nom}"

    def get_dernier_message(self, obj):
        msg = obj.messages.order_by('-envoye_le').first()
        if msg:
            return {
                'contenu':   msg.contenu[:60],
                'envoye_le': msg.envoye_le,
                'lu':        msg.lu,
            }
        return None
