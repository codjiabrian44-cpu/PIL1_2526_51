# accounts/admin.py

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.translation import gettext_lazy as _

from .models import User, Profile, Competence


class ProfileInline(admin.StackedInline):
    model = Profile
    can_delete = False
    verbose_name = "Profil"
    verbose_name_plural = "Profil"
    fields = ("photo", "filiere", "niveau", "bio", "disponibilites", "interets")
    # extra=0 : ne pas afficher de formulaire vide pour "ajouter" un profil
    # (il est créé automatiquement par le signal)
    extra = 0


class CompetenceInline(admin.TabularInline):
    model = Competence
    extra = 1
    fields = ("matiere", "type")


@admin.register(User)
class UserAdmin(BaseUserAdmin):

    list_display = ("email", "first_name", "last_name", "phone_number", "is_active", "date_joined")
    list_filter = ("is_active", "is_staff", "date_joined")
    search_fields = ("email", "first_name", "last_name", "phone_number")
    ordering = ("-date_joined",)

    fieldsets = (
        (None, {"fields": ("email", "password")}),
        (_("Informations personnelles"), {"fields": ("first_name", "last_name", "phone_number")}),
        (_("Permissions"), {"fields": ("is_active", "is_staff", "is_superuser")}),
        (_("Dates"), {"fields": ("last_login", "date_joined")}),
    )

    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": ("email", "phone_number", "first_name", "last_name", "password1", "password2"),
        }),
    )

    def get_inlines(self, request, obj=None):
        """
        Logique clé :
        - obj=None  → on est en train de CRÉER un nouvel utilisateur
                      → on n'affiche PAS les inlines
                      → le signal créera le profil automatiquement
        - obj=<User> → on est en train de MODIFIER un utilisateur existant
                      → on affiche les inlines pour modifier profil et compétences
        """
        if obj is None:
            return []  # Aucun inline à la création
        return [ProfileInline, CompetenceInline]  # Inlines à la modification


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "filiere", "niveau", "updated_at")
    list_filter = ("filiere", "niveau")
    search_fields = ("user__email", "user__first_name", "user__last_name")


@admin.register(Competence)
class CompetenceAdmin(admin.ModelAdmin):
    list_display = ("user", "matiere", "type")
    list_filter = ("type",)
    search_fields = ("user__email", "matiere")