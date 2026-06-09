# matching/views.py

from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .algorithm import lancer_matching
from .models import Annonce, Match
from .serializers import (
    AnnonceSerializer,
    MatchSerializer,
)


# ════════════════════════════════════════════════════════
# ANNONCES
# ════════════════════════════════════════════════════════

class AnnonceListCreateView(APIView):
    """
    GET  /api/matching/annonces/  → liste toutes les annonces actives
    POST /api/matching/annonces/  → publier une nouvelle annonce
    Corps POST : { "skill": <id>, "type": "offre|demande",
                   "format": "presentiel|en_ligne|les_deux",
                   "description": "..." }
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        annonces = (
            Annonce.objects
            .filter(active=True)
            .select_related('user', 'skill')
            .order_by('-created_at')
        )
        return Response(
            AnnonceSerializer(annonces, many=True).data,
            status=status.HTTP_200_OK,
        )

    def post(self, request):
        serializer = AnnonceSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(user=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class AnnonceDetailView(APIView):
    """
    GET    /api/matching/annonces/<id>/  → détail d'une annonce
    DELETE /api/matching/annonces/<id>/  → supprimer son annonce
    PATCH  /api/matching/annonces/<id>/  → activer/désactiver son annonce
    """
    permission_classes = [IsAuthenticated]

    def _get_annonce(self, pk, user):
        try:
            return Annonce.objects.get(pk=pk, user=user)
        except Annonce.DoesNotExist:
            return None

    def get(self, request, pk):
        try:
            annonce = Annonce.objects.select_related('user', 'skill').get(pk=pk)
        except Annonce.DoesNotExist:
            return Response(
                {'error': 'Annonce introuvable.'},
                status=status.HTTP_404_NOT_FOUND,
            )
        return Response(AnnonceSerializer(annonce).data)

    def patch(self, request, pk):
        annonce = self._get_annonce(pk, request.user)
        if not annonce:
            return Response(
                {'error': 'Annonce introuvable ou non autorisée.'},
                status=status.HTTP_404_NOT_FOUND,
            )
        serializer = AnnonceSerializer(annonce, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        annonce = self._get_annonce(pk, request.user)
        if not annonce:
            return Response(
                {'error': 'Annonce introuvable ou non autorisée.'},
                status=status.HTTP_404_NOT_FOUND,
            )
        annonce.delete()
        return Response(
            {'message': 'Annonce supprimée.'},
            status=status.HTTP_200_OK,
        )


# ════════════════════════════════════════════════════════
# MATCHING
# ════════════════════════════════════════════════════════

class LancerMatchingView(APIView):
    """
    POST /api/matching/calculer/
    Lance l'algorithme de matching pour l'utilisateur connecté.
    """
    permission_classes = [IsAuthenticated]

    def post(self, request):
        resultats = lancer_matching(request.user)

        if not resultats:
            return Response(
                {
                    'message': (
                        'Aucun match trouvé. '
                        'Assurez-vous d\'avoir au moins une compétence '
                        'en lacune dans votre profil.'
                    ),
                    'matches': [],
                },
                status=status.HTTP_200_OK,
            )

        return Response(
            {
                'message': f'{len(resultats)} match(es) trouvé(s).',
                'matches': resultats,
            },
            status=status.HTTP_200_OK,
        )


class SuggestionsView(APIView):
    """
    GET /api/matching/suggestions/
    Retourne les matches existants pour l'utilisateur connecté.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        matches = (
            Match.objects
            .filter(mentore=request.user)
            .select_related('mentor', 'mentore', 'skill')
            .order_by('-score')
        )
        return Response(
            MatchSerializer(matches, many=True).data,
            status=status.HTTP_200_OK,
        )


class MesMatchesView(APIView):
    """
    GET /api/matching/mes-matches/
    Retourne tous les matches où l'utilisateur est impliqué.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        matches = (
            Match.objects.filter(mentor=user) |
            Match.objects.filter(mentore=user)
        )
        matches = matches.select_related(
            'mentor', 'mentore', 'skill'
        ).order_by('-score')
        return Response(
            MatchSerializer(matches, many=True).data,
            status=status.HTTP_200_OK,
        )
