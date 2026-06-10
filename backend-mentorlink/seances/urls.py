# ============================================================
# APP SESSIONS — urls.py
# Routes API pour les sessions de mentorat
# ============================================================

from django.urls import path
from .views import SessionListCreateView, SessionDetailView

app_name = 'seances'

urlpatterns = [
    # Liste + Création
    # GET  /api/sessions/
    # POST /api/sessions/
    path(
        'sessions/',
        SessionListCreateView.as_view(),
        name='sessions-list-create'
    ),

    # Détail + Modification
    # GET   /api/sessions/{id}/
    # PATCH /api/sessions/{id}/
    path(
        'sessions/<int:pk>/',
        SessionDetailView.as_view(),
        name='sessions-detail-update'
    ),
]
