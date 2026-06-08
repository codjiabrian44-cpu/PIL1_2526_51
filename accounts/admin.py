# accounts/admin.py
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.translation import gettext_lazy as _

from .models import Disponibilite, Skill, User, UserSkill


class UserSkillInline(admin.TabularInline):
    model  = UserSkill
    extra  = 1
    fields = ("skill", "type", "niveau")


class DisponibiliteInline(admin.TabularInline):
    model  = Disponibilite
    extra  = 1
    fields = ("jour", "heure_debut", "heure_fin")


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display  = ("email", "prenom", "nom", "filiere", "niveau")
    list_filter   = ("filiere", "niveau")
    search_fields = ("email", "prenom", "nom", "telephone")
    ordering      = ("email",)

    fieldsets = (
        (None, {
            "fields": ("email", "password")
        }),
        (_("Informations personnelles"), {
            "fields": ("prenom", "nom", "telephone",
                       "photo_profil", "filiere", "niveau", "bio")
        }),
    )

    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": ("email", "prenom", "nom", "telephone",
                       "filiere", "niveau", "password1", "password2"),
        }),
    )

    def get_inlines(self, request, obj=None):
        if obj is None:
            return []
        return [UserSkillInline, DisponibiliteInline]


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display  = ("nom", "categorie")
    search_fields = ("nom", "categorie")


@admin.register(UserSkill)
class UserSkillAdmin(admin.ModelAdmin):
    list_display  = ("user", "skill", "type")
    list_filter   = ("type",)
    search_fields = ("user__email", "skill__nom")


@admin.register(Disponibilite)
class DisponibiliteAdmin(admin.ModelAdmin):
    list_display  = ("user", "jour", "heure_debut", "heure_fin")
    list_filter   = ("jour",)
    search_fields = ("user__email",)
