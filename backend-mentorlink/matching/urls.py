# matching/urls.py
from django.urls import path
from . import views

app_name = "matching"

urlpatterns = [
    # ── Annonces ─────────────────────────────────────────
    path("annonces/",
         views.AnnonceListCreateView.as_view(),  name="annonces"),
    path("annonces/<int:pk>/",
         views.AnnonceDetailView.as_view(),      name="annonce-detail"),

    # ── Matching ──────────────────────────────────────────
    path("calculer/",
         views.LancerMatchingView.as_view(),     name="calculer"),
    path("suggestions/",
         views.SuggestionsView.as_view(),        name="suggestions"),
    path("mes-matches/",
         views.MesMatchesView.as_view(),         name="mes-matches"),

    # ── Conversations ─────────────────────────────────────
    path("conversations/",
         views.ConversationListCreateView.as_view(), name="conversations"),

    # ── Messages ──────────────────────────────────────────
    path("conversations/<int:pk>/messages/",
         views.MessageListCreateView.as_view(),  name="messages"),
]
