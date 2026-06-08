# accounts/models.py
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models


class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("L'adresse email est obligatoire.")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    """
    Mappe exactement la table 'users' du schéma partagé.
    Colonnes réelles : id, nom, prenom, email, telephone,
                       mot_de_passe, photo_profil, filiere,
                       niveau, bio, created_at
    """
    nom          = models.CharField(max_length=100)
    prenom       = models.CharField(max_length=100)
    email        = models.EmailField(max_length=150, unique=True)
    telephone    = models.CharField(max_length=20, unique=True)
    photo_profil = models.CharField(max_length=300, blank=True, null=True)
    filiere      = models.CharField(max_length=50)
    niveau       = models.CharField(max_length=10)
    bio          = models.TextField(blank=True, null=True)
    created_at   = models.DateTimeField(auto_now_add=True, null=True)

    # Colonne réelle : mot_de_passe
    password     = models.CharField(max_length=255, db_column='mot_de_passe')

    # Ces champs n'existent PAS dans la table SQL.
    # On les déclare comme propriétés Python pures (pas de colonne BDD).
    last_login   = None

    USERNAME_FIELD  = 'email'
    REQUIRED_FIELDS = ['nom', 'prenom']

    objects = UserManager()

    # Propriétés Python pures — jamais écrites en base
    @property
    def is_active(self):
        return True

    @property
    def is_staff(self):
        return False

    @property
    def is_superuser(self):
        return False

    @property
    def is_anonymous(self):
        return False

    @property
    def is_authenticated(self):
        return True

    def has_perm(self, perm, obj=None):
        return True

    def has_module_perms(self, app_label):
        return True

    class Meta:
        managed  = False
        db_table = 'users'

    def __str__(self):
        return f"{self.prenom} {self.nom} ({self.email})"


class Skill(models.Model):
    nom       = models.CharField(max_length=100)
    categorie = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        managed  = False
        db_table = 'skills'

    def __str__(self):
        return self.nom


class UserSkill(models.Model):
    user  = models.ForeignKey(
                User,
                on_delete=models.CASCADE,
                related_name='competences',
                db_column='user_id'
            )
    skill = models.ForeignKey(
                Skill,
                on_delete=models.CASCADE,
                db_column='skill_id'
            )
    type  = models.CharField(
                max_length=10,
                choices=[('maitrise', 'Maîtrise'), ('lacune', 'Lacune')]
            )

    class Meta:
        managed  = False
        db_table = 'user_skills'

    def __str__(self):
        return f"{self.user} - {self.skill} ({self.type})"


class Disponibilite(models.Model):
    user        = models.ForeignKey(
                      User,
                      on_delete=models.CASCADE,
                      related_name='disponibilites',
                      db_column='user_id'
                  )
    jour        = models.CharField(max_length=20)
    heure_debut = models.TimeField()
    heure_fin   = models.TimeField()

    class Meta:
        managed  = False
        db_table = 'disponibilites'

    def __str__(self):
        return f"{self.user} - {self.jour}"
