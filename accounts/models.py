# accounts/models.py

from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from django.utils.translation import gettext_lazy as _


# ══════════════════════════════════════════════════════════
# GESTIONNAIRE PERSONNALISÉ DU USER
# ══════════════════════════════════════════════════════════
class UserManager(BaseUserManager):
    """
    Gestionnaire personnalisé : définit comment créer un utilisateur.
    Nécessaire car on remplace 'username' par 'email'.
    """

    def create_user(self, email, password=None, **extra_fields):
        """Crée un utilisateur standard."""
        if not email:
            raise ValueError(_("L'adresse email est obligatoire."))
        if not extra_fields.get('phone_number'):
            raise ValueError(_("Le numéro de téléphone est obligatoire."))

        email = self.normalize_email(email)  # Met l'email en minuscules
        extra_fields.setdefault('is_active', True)

        user = self.model(email=email, **extra_fields)
        user.set_password(password)  # Hash le mot de passe automatiquement
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        """Crée un super-administrateur (pour l'interface /admin)."""
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        extra_fields.setdefault('phone_number', '00000000')

        if not extra_fields.get('is_staff'):
            raise ValueError(_("Le superuser doit avoir is_staff=True."))
        if not extra_fields.get('is_superuser'):
            raise ValueError(_("Le superuser doit avoir is_superuser=True."))

        return self.create_user(email, password, **extra_fields)


# ══════════════════════════════════════════════════════════
# MODÈLE UTILISATEUR PRINCIPAL
# ══════════════════════════════════════════════════════════
class User(AbstractUser):
    """
    Modèle utilisateur personnalisé.

    Pourquoi on crée ce modèle au lieu d'utiliser celui de Django ?
    - Django utilise 'username' par défaut. On veut 'email' à la place.
    - On a besoin d'un champ 'phone_number' qui n'existe pas de base.

    AbstractUser nous donne gratuitement :
    - password (hashé)
    - first_name, last_name
    - is_active, is_staff, is_superuser
    - date_joined, last_login
    """

    # On supprime le champ username (on utilise email à la place)
    username = None

    email = models.EmailField(
        _("adresse email"),
        unique=True,
        error_messages={
            "unique": _("Un compte avec cette adresse email existe déjà.")
        },
    )

    phone_number = models.CharField(
        _("numéro de téléphone"),
        max_length=20,
        unique=True,
        error_messages={
            "unique": _("Un compte avec ce numéro de téléphone existe déjà.")
        },
    )

    # L'identifiant de connexion devient l'email
    USERNAME_FIELD = "email"

    # Champs demandés lors de la création via "createsuperuser"
    REQUIRED_FIELDS = ["first_name", "last_name", "phone_number"]

    # Notre gestionnaire personnalisé
    objects = UserManager()

    class Meta:
        verbose_name = _("utilisateur")
        verbose_name_plural = _("utilisateurs")
        ordering = ["-date_joined"]  # Les plus récents en premier

    def __str__(self):
        return f"{self.get_full_name()} <{self.email}>"

    def get_full_name(self):
        full_name = f"{self.first_name} {self.last_name}".strip()
        return full_name if full_name else self.email


# ══════════════════════════════════════════════════════════
# CHOIX POUR LE PROFIL (comme des menus déroulants)
# ══════════════════════════════════════════════════════════
class Filiere(models.TextChoices):
    """Filières disponibles à l'IFRI."""
    IA     = "IA",     "Intelligence Artificielle"
    GL     = "GL",     "Génie Logiciel"
    IM     = "IM",     "Informatique et Mathématiques"
    SI     = "SI",     "Systèmes d'Information"
    SE_IOT = "SE_IOT", "Systèmes Embarqués et IoT"


class Niveau(models.TextChoices):
    """Niveaux d'études."""
    L1 = "L1", "Licence 1"
    L2 = "L2", "Licence 2"
    L3 = "L3", "Licence 3"
    M1 = "M1", "Master 1"
    M2 = "M2", "Master 2"


# ══════════════════════════════════════════════════════════
# MODÈLE PROFIL
# ══════════════════════════════════════════════════════════
class Profile(models.Model):
    """
    Profil étendu d'un utilisateur.

    Relation OneToOne : 1 utilisateur = exactement 1 profil.
    Le profil est créé automatiquement à l'inscription (via signal).

    On sépare User et Profile car :
    - User contient les données d'authentification (email, mdp)
    - Profile contient les données de présentation (bio, filière, photo)
    C'est plus propre et plus modulaire.
    """

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,  # Si l'user est supprimé, son profil aussi
        related_name="profile",    # Permet d'écrire user.profile
        verbose_name=_("utilisateur"),
    )

    photo = models.ImageField(
        upload_to="profiles/photos/",  # Stocké dans media/profiles/photos/
        blank=True,
        null=True,
        verbose_name=_("photo de profil"),
    )

    filiere = models.CharField(
        max_length=10,
        choices=Filiere.choices,
        blank=True,
        verbose_name=_("filière"),
    )

    niveau = models.CharField(
        max_length=10,
        choices=Niveau.choices,
        blank=True,
        verbose_name=_("niveau d'études"),
    )

    bio = models.TextField(
        max_length=500,
        blank=True,
        verbose_name=_("biographie"),
        help_text=_("Présente-toi en quelques mots (500 caractères max)."),
    )

    disponibilites = models.TextField(
        blank=True,
        verbose_name=_("disponibilités horaires"),
        help_text=_("Ex : Lundi 8h-12h, Mercredi 14h-18h"),
    )

    interets = models.TextField(
        blank=True,
        verbose_name=_("centres d'intérêt académiques"),
    )

    # Dates de création et modification (gérées automatiquement)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("profil")
        verbose_name_plural = _("profils")

    def __str__(self):
        return f"Profil de {self.user.get_full_name()}"


# ══════════════════════════════════════════════════════════
# MODÈLE COMPÉTENCE
# ══════════════════════════════════════════════════════════
class TypeCompetence(models.TextChoices):
    FORCE     = "strength", "✅ Point Fort (je maîtrise)"
    FAIBLESSE = "weakness", "📚 Point Faible (j'ai besoin d'aide)"


class Competence(models.Model):
    """
    Compétence ou lacune d'un utilisateur dans une matière.

    Un utilisateur peut avoir PLUSIEURS compétences (ex: Python, Algo, SQL).
    C'est pourquoi on utilise ForeignKey (relation Many-to-One) :
    Plusieurs compétences → 1 utilisateur.
    """

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="competences",  # Permet d'écrire user.competences.all()
        verbose_name=_("utilisateur"),
    )

    matiere = models.CharField(
        max_length=100,
        verbose_name=_("matière / compétence"),
        help_text=_("Ex : Python, Algorithmique, Base de données..."),
    )

    type = models.CharField(
        max_length=10,
        choices=TypeCompetence.choices,
        verbose_name=_("type"),
    )

    class Meta:
        verbose_name = _("compétence")
        verbose_name_plural = _("compétences")
        # Empêche les doublons : un user ne peut pas avoir 2x "Python strength"
        unique_together = ("user", "matiere", "type")
        ordering = ["type", "matiere"]

    def __str__(self):
        icon = "✅" if self.type == "strength" else "📚"
        return f"{icon} {self.user.get_full_name()} — {self.matiere}"


# ══════════════════════════════════════════════════════════
# SIGNAUX DJANGO — Création automatique du Profil
# ══════════════════════════════════════════════════════════
from django.db.models.signals import post_save
from django.dispatch import receiver


@receiver(post_save, sender=User)
def create_profile_on_user_creation(sender, instance, created, **kwargs):
    """
    get_or_create = "Récupère le profil s'il existe déjà,
                     sinon crée-le."
    Cela évite l'erreur si quelque chose d'autre a déjà créé le profil.
    """
    if created:
        Profile.objects.get_or_create(user=instance)