# ============================================================
# APP SESSIONS — admin.py
# Interface d'administration Django pour les sessions
# ============================================================

from django.contrib import admin
from django.utils.html import format_html
from .models import Session


@admin.register(Session)
class SessionAdmin(admin.ModelAdmin):
    """
    Interface d'administration pour les sessions de mentorat.
    Permet aux admins de voir, créer, modifier et supprimer les sessions.
    """

    # Colonnes affichées dans la liste
    list_display = (
        'id',
        'sujet_short',
        'get_mentor_display',
        'get_mentore_display',
        'format_display',
        'date_heure',
        'duree',
        'statut_colored',
        'created_at',
    )

    # Colonnes par lesquelles on peut filtrer
    list_filter = (
        'statut',
        'format',
        'created_at',
    )

    # Champs de recherche
    search_fields = (
        'sujet',
        'mentor__first_name',
        'mentor__last_name',
        'mentore__first_name',
        'mentore__last_name',
    )

    # Champs affichés dans le formulaire de détail
    fieldsets = (
        ('Participants', {
            'fields': ('mentor', 'mentore'),
        }),
        ('Compétence', {
            'fields': ('skill',),
        }),
        ('Détails de la session', {
            'fields': (
                'format',
                'date_heure',
                'duree',
                'sujet',
            ),
        }),
        ('Localisation/Lien', {
            'fields': (
                'lien_reunion',
                'lieu',
            ),
        }),
        ('Statut', {
            'fields': ('statut',),
        }),
        ('Informations système', {
            'fields': ('created_at',),
            'classes': ('collapse',),
        }),
    )

    # Champs en lecture seule
    readonly_fields = ('created_at',)

    # Tri par défaut
    ordering = ('-date_heure',)

    # Pagination
    list_per_page = 50

    # Méthodes pour formatter les colonnes
    def sujet_short(self, obj):
        """Afficher le sujet tronqué"""
        return obj.sujet[:50] + '...' if obj.sujet and len(obj.sujet) > 50 else obj.sujet
    sujet_short.short_description = 'Sujet'

    def get_mentor_display(self, obj):
        """Afficher le mentor avec lien"""
        return f"{obj.mentor.first_name} {obj.mentor.last_name}"
    get_mentor_display.short_description = 'Mentor'

    def get_mentore_display(self, obj):
        """Afficher le mentoré avec lien"""
        return f"{obj.mentore.first_name} {obj.mentore.last_name}"
    get_mentore_display.short_description = 'Mentoré'

    def format_display(self, obj):
        """Afficher le format avec couleur"""
        colors = {
            'presentiel': '#28a745',  # vert
            'en_ligne': '#007bff',    # bleu
        }
        color = colors.get(obj.format, '#6c757d')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 8px; border-radius: 3px;">{}</span>',
            color,
            obj.get_format_display()
        )
    format_display.short_description = 'Format'

    def statut_colored(self, obj):
        """Afficher le statut avec couleur"""
        colors = {
            'en_attente': '#ffc107',    # orange
            'confirmee': '#28a745',     # vert
            'annulee': '#dc3545',       # rouge
            'terminee': '#6c757d',      # gris
        }
        color = colors.get(obj.statut, '#6c757d')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 8px; border-radius: 3px;">{}</span>',
            color,
            obj.get_statut_display()
        )
    statut_colored.short_description = 'Statut'
