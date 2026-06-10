# ============================================================
# APP SESSIONS — models.py
# Gestion des sessions de mentorat
# ============================================================

from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError


class Session(models.Model):
    """
    Représente une session de mentorat entre un mentor et un mentoré.
    
    Règles métier:
    - mentor_id ≠ mentore_id (pas de session avec soi-même)
    - Le mentoré crée la demande de session
    - Le mentor confirme ou refuse
    - Seul le mentoré peut annuler (en_attente ou confirmée)
    - Seul le mentor peut marquer comme terminée
    """

    STATUTS = [
        ('en_attente', 'En attente de confirmation'),
        ('confirmee',  'Confirmée par le mentor'),
        ('annulee',    'Annulée'),
        ('terminee',   'Terminée'),
    ]

    FORMATS = [
        ('presentiel', 'En présentiel'),
        ('en_ligne',   'En ligne'),
    ]

    # ──────────────────────────────────────────────────────────
    # PARTICIPANTS
    # ──────────────────────────────────────────────────────────
    mentor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='sessions_as_mentor',
        help_text="L'utilisateur qui offre le mentorat"
    )

    mentore = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='sessions_as_mentee',
        help_text="L'utilisateur qui reçoit le mentorat"
    )

    # ──────────────────────────────────────────────────────────
    # COMPÉTENCE
    # ──────────────────────────────────────────────────────────
    skill = models.ForeignKey(
        'skills.Skill',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='sessions',
        help_text="La compétence/matière concernée"
    )

    # ──────────────────────────────────────────────────────────
    # DÉTAILS DE LA SESSION
    # ──────────────────────────────────────────────────────────
    format = models.CharField(
        max_length=15,
        choices=FORMATS,
        help_text="Format: en présentiel ou en ligne"
    )

    date_heure = models.DateTimeField(
        help_text="Date et heure de début de la session"
    )

    duree = models.IntegerField(
        help_text="Durée en minutes (ex: 60, 90, 120)"
    )

    statut = models.CharField(
        max_length=15,
        choices=STATUTS,
        default='en_attente',
        help_text="État actuel de la session"
    )

    sujet = models.CharField(
        max_length=200,
        blank=True,
        null=True,
        help_text="Sujet ou titre de la session (ex: 'Algorithmique - Tri')"
    )

    lien_reunion = models.CharField(
        max_length=300,
        blank=True,
        null=True,
        help_text="Lien de réunion (Zoom, Google Meet, etc.) si en_ligne"
    )

    lieu = models.CharField(
        max_length=200,
        blank=True,
        null=True,
        help_text="Adresse ou salle si présentiel"
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Quand la session a été créée"
    )

    class Meta:
        db_table = 'sessions'
        ordering = ['date_heure']
        indexes = [
            models.Index(fields=['mentor']),
            models.Index(fields=['mentore']),
            models.Index(fields=['statut']),
            models.Index(fields=['date_heure']),
        ]
       
       

    def __str__(self):
        """Représentation textuelle de la session"""
        sujet = self.sujet or 'Sans sujet'
        return f"Session #{self.pk} — {sujet} ({self.get_statut_display()})"

    def clean(self):
        """Validation métier avant sauvegarde"""
        # Vérifier que mentor ≠ mentore
        if self.mentor_id and self.mentore_id and self.mentor_id == self.mentore_id:
            raise ValidationError(
                "Un utilisateur ne peut pas être mentor et mentoré de la même session."
            )

        # Vérifier lien pour sessions en ligne
        if self.format == 'en_ligne' and not self.lien_reunion:
            raise ValidationError(
                "Un lien de réunion est obligatoire pour une session en ligne."
            )

        # Vérifier lieu pour sessions en présentiel
        if self.format == 'presentiel' and not self.lieu:
            raise ValidationError(
                "Une adresse/salle est obligatoire pour une session en présentiel."
            )

    def save(self, *args, **kwargs):
        """Exécuter clean() avant de sauvegarder"""
        self.full_clean()
        super().save(*args, **kwargs)
    @property
    def est_a_venir(self):
        from django.utils import timezone
        now = timezone.now()
        dt = self.date_heure
        if timezone.is_naive(dt):
            dt = timezone.make_aware(dt)
        return dt > now

@property
def est_passee(self):
    from django.utils import timezone
    now = timezone.now()
    dt = self.date_heure
    if timezone.is_naive(dt):
         dt = timezone.make_aware(dt)
    return dt < now