# matching/models.py
from django.db import models
from accounts.models import User, Skill


# ══════════════════════════════════════════════════════════
# ANNONCE — table "annonces"
# Un utilisateur publie une offre ou une demande de tutorat
# ══════════════════════════════════════════════════════════
class Annonce(models.Model):
    TYPE_CHOICES   = [('offre', 'Offre'), ('demande', 'Demande')]
    FORMAT_CHOICES = [
        ('presentiel', 'Présentiel'),
        ('en_ligne',   'En ligne'),
        ('les_deux',   'Les deux'),
    ]

    user        = models.ForeignKey(
                      User,
                      on_delete=models.CASCADE,
                      related_name='annonces',
                      db_column='user_id'
                  )
    skill       = models.ForeignKey(
                      Skill,
                      on_delete=models.PROTECT,
                      db_column='skill_id'
                  )
    type        = models.CharField(max_length=10,  choices=TYPE_CHOICES)
    format      = models.CharField(max_length=15,  choices=FORMAT_CHOICES)
    description = models.TextField(blank=True, null=True)
    active      = models.BooleanField(default=True)
    created_at  = models.DateTimeField(auto_now_add=True, null=True)

    class Meta:
        managed  = False
        db_table = 'annonces'

    def __str__(self):
        return f"{self.user} — {self.type} — {self.skill}"


# ══════════════════════════════════════════════════════════
# MATCH — table "matches"
# Résultat de l'algorithme : un mentor compatible avec un mentoré
# ══════════════════════════════════════════════════════════
class Match(models.Model):
    mentor   = models.ForeignKey(
                   User,
                   on_delete=models.CASCADE,
                   related_name='matches_mentor',
                   db_column='mentor_id'
               )
    mentore  = models.ForeignKey(
                   User,
                   on_delete=models.CASCADE,
                   related_name='matches_mentore',
                   db_column='mentore_id'
               )
    skill    = models.ForeignKey(
                   Skill,
                   on_delete=models.PROTECT,
                   db_column='skill_id'
               )
    score    = models.DecimalField(max_digits=5, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True, null=True)

    class Meta:
        managed  = False
        db_table = 'matches'

    def __str__(self):
        return f"{self.mentor} → {self.mentore} [{self.skill}] score={self.score}"


# ══════════════════════════════════════════════════════════
# CONVERSATION — table "conversations"
# Canal de discussion entre deux utilisateurs
# ══════════════════════════════════════════════════════════
class Conversation(models.Model):
    user1      = models.ForeignKey(
                     User,
                     on_delete=models.CASCADE,
                     related_name='conversations_user1',
                     db_column='user1_id'
                 )
    user2      = models.ForeignKey(
                     User,
                     on_delete=models.CASCADE,
                     related_name='conversations_user2',
                     db_column='user2_id'
                 )
    created_at = models.DateTimeField(auto_now_add=True, null=True)

    class Meta:
        managed  = False
        db_table = 'conversations'

    def __str__(self):
        return f"Conversation {self.user1} ↔ {self.user2}"


# ══════════════════════════════════════════════════════════
# MESSAGE — table "messages"
# Un message dans une conversation
# ══════════════════════════════════════════════════════════
class Message(models.Model):
    conversation  = models.ForeignKey(
                        Conversation,
                        on_delete=models.CASCADE,
                        related_name='messages',
                        db_column='conversation_id'
                    )
    expediteur    = models.ForeignKey(
                        User,
                        on_delete=models.CASCADE,
                        related_name='messages_envoyes',
                        db_column='expediteur_id'
                    )
    contenu       = models.TextField()
    lu            = models.BooleanField(default=False)
    envoye_le     = models.DateTimeField(auto_now_add=True, null=True)

    class Meta:
        managed  = False
        db_table = 'messages'
        ordering = ['envoye_le']

    def __str__(self):
        return f"{self.expediteur} → conv#{self.conversation_id}"
