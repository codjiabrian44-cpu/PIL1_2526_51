# ============================================================
# APP SESSIONS — views.py
# Vues API pour gérer les sessions de mentorat
# ============================================================

from django.db.models import Q
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied, ValidationError

from .models import Session
from .serializers import SessionSerializer


# ══════════════════════════════════════════════════════════════
# VUE 1: LISTER + CRÉER DES SESSIONS
# ══════════════════════════════════════════════════════════════

class SessionListCreateView(generics.ListCreateAPIView):
    """
    GET  /api/sessions/
         Retourne toutes les sessions de l'utilisateur connecté
         (en tant que mentor OU mentoré)
         
         Paramètres optionnels:
         - statut=confirmee|en_attente|annulee|terminee
         - ordering=date_heure (défaut)

    POST /api/sessions/
         Crée une nouvelle session
         Le mentoré est automatiquement l'utilisateur connecté
         
         Payload:
         {
             "mentor_id": 3,
             "skill_id": 5,
             "format": "en_ligne",
             "date_heure": "2026-06-15T15:30:00",
             "duree": 60,
             "sujet": "Algorithmique - Tri et recherche",
             "lien_reunion": "https://meet.google.com/xxx-yyyy-zzz"
         }
    """

    permission_classes = [permissions.IsAuthenticated]
    serializer_class = SessionSerializer

    def get_queryset(self):
        """
        Retourner les sessions où l'utilisateur est mentor OU mentoré.
        Optimisé avec select_related pour éviter N+1 queries.
        """
        user = self.request.user

        queryset = Session.objects.filter(
            Q(mentor=user) | Q(mentore=user)
        ).select_related(
            'mentor',  # Récupérer l'objet mentor en même temps
            'mentore', # Récupérer l'objet mentoré en même temps
            'skill'    # Récupérer l'objet skill en même temps
        ).order_by('date_heure')

        # Filtre optionnel par statut via query param : ?statut=confirmee
        statut = self.request.query_params.get('statut')
        if statut:
            # Vérifier que le statut est valide
            statuts_valides = [s[0] for s in Session.STATUTS]
            if statut in statuts_valides:
                queryset = queryset.filter(statut=statut)
            else:
                raise ValidationError(f"Statut invalide: {statut}")

        return queryset

    def perform_create(self, serializer):
        """
        Créer une session.
        Le mentoré est toujours l'utilisateur connecté qui fait la demande.
        """
        serializer.save(mentore=self.request.user)

    def create(self, request, *args, **kwargs):
        """
        Override pour ajouter des logs/notifications.
        """
        response = super().create(request, *args, **kwargs)

        # Optionnel: envoyer une notification au mentor
        # send_notification(
        #     user=response.data['mentor'],
        #     message=f"Nouvelle demande de session du mentoré {request.user.get_full_name()}"
        # )

        return response


# ══════════════════════════════════════════════════════════════
# VUE 2: DÉTAIL + MODIFICATION DE SESSION
# ══════════════════════════════════════════════════════════════

class SessionDetailView(generics.RetrieveUpdateAPIView):
    """
    GET  /api/sessions/{id}/
         Retourne le détail d'une session
         
    PATCH /api/sessions/{id}/
         Modifie le statut de la session
         
         Payload:
         {
             "statut": "confirmee"  # ou "annulee", "terminee"
         }
         
         Règles métier:
         - Seul le mentoré peut ANNULER
         - Seul le mentor peut CONFIRMER ou TERMINER
    """

    permission_classes = [permissions.IsAuthenticated]
    serializer_class = SessionSerializer

    def get_queryset(self):
        """
        Retourner les sessions de l'utilisateur (mentor ou mentoré).
        """
        user = self.request.user
        return Session.objects.filter(
            Q(mentor=user) | Q(mentore=user)
        ).select_related('mentor', 'mentore', 'skill')

    def partial_update(self, request, *args, **kwargs):
        """
        Modification partielle (PATCH).
        Applique les règles métier sur les changements de statut.
        """
        session = self.get_object()
        user = request.user

        # Récupérer le nouveau statut demandé
        nouveau_statut = request.data.get('statut')

        if nouveau_statut:
            # ── RÈGLE 1: Seul le mentoré peut ANNULER ──
            if nouveau_statut == 'annulee':
                if session.mentore != user:
                    raise PermissionDenied(
                        detail="Seul le mentoré peut annuler cette session."
                    )

            # ── RÈGLE 2: Seul le mentor peut CONFIRMER ──
            elif nouveau_statut == 'confirmee':
                if session.mentor != user:
                    raise PermissionDenied(
                        detail="Seul le mentor peut confirmer une session."
                    )

            # ── RÈGLE 3: Seul le mentor peut TERMINER ──
            elif nouveau_statut == 'terminee':
                if session.mentor != user:
                    raise PermissionDenied(
                        detail="Seul le mentor peut marquer une session comme terminée."
                    )

            # ── VALIDATION: Vérifier les transitions valides ──
            transitions_valides = {
                'en_attente': ['confirmee', 'annulee'],
                'confirmee': ['annulee', 'terminee'],
                'annulee': [],
                'terminee': [],
            }

            if nouveau_statut not in transitions_valides.get(session.statut, []):
                raise ValidationError(
                    f"Transition invalide: {session.statut} → {nouveau_statut}"
                )

        # Effectuer la mise à jour
        kwargs['partial'] = True
        return self.update(request, *args, **kwargs)

    def update(self, request, *args, **kwargs):
        """
        Override pour ajouter des logs/notifications.
        """
        response = super().update(request, *args, **kwargs)

        # Optionnel: envoyer des notifications
        # nouveau_statut = response.data.get('statut')
        # if nouveau_statut == 'confirmee':
        #     send_notification(mentore, "Votre session a été confirmée!")

        return response
