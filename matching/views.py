# matching/views.py

from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .algorithm import lancer_matching
from .models import Annonce, Conversation, Match, Message
from .serializers import (
    AnnonceSerializer,
    ConversationSerializer,
    MatchSerializer,
    MessageSerializer,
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
    L'utilisateur doit avoir au moins une compétence en 'lacune'.
    Retourne la liste des matches trouvés avec leurs scores.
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
    Retourne les matches existants pour l'utilisateur connecté,
    qu'il soit mentor ou mentoré, triés par score décroissant.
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
    Retourne tous les matches où l'utilisateur est impliqué
    (comme mentor OU comme mentoré).
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        matches = (
            Match.objects
            .filter(mentor=user) | Match.objects.filter(mentore=user)
        )
        matches = matches.select_related(
            'mentor', 'mentore', 'skill'
        ).order_by('-score')
        return Response(
            MatchSerializer(matches, many=True).data,
            status=status.HTTP_200_OK,
        )


# ════════════════════════════════════════════════════════
# CONVERSATIONS
# ════════════════════════════════════════════════════════

class ConversationListCreateView(APIView):
    """
    GET  /api/matching/conversations/
         → liste toutes les conversations de l'utilisateur connecté

    POST /api/matching/conversations/
         → ouvrir une conversation avec un autre utilisateur
         Corps : { "user2_id": <id> }
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        conversations = (
            Conversation.objects
            .filter(user1=user) | Conversation.objects.filter(user2=user)
        )
        conversations = conversations.select_related(
            'user1', 'user2'
        ).prefetch_related('messages').order_by('-created_at')

        return Response(
            ConversationSerializer(conversations, many=True).data,
            status=status.HTTP_200_OK,
        )

    def post(self, request):
        user2_id = request.data.get('user2_id')

        if not user2_id:
            return Response(
                {'error': 'Le champ user2_id est requis.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if str(user2_id) == str(request.user.id):
            return Response(
                {'error': 'Vous ne pouvez pas ouvrir une conversation avec vous-même.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            user2 = Conversation._meta.get_field('user2').related_model
            from accounts.models import User
            user2 = User.objects.get(pk=user2_id)
        except User.DoesNotExist:
            return Response(
                {'error': 'Utilisateur introuvable.'},
                status=status.HTTP_404_NOT_FOUND,
            )

        # Vérifie si la conversation existe déjà dans les deux sens
        conv = (
            Conversation.objects.filter(user1=request.user, user2=user2).first()
            or Conversation.objects.filter(user1=user2, user2=request.user).first()
        )

        if conv:
            return Response(
                {
                    'message': 'Conversation déjà existante.',
                    'conversation': ConversationSerializer(conv).data,
                },
                status=status.HTTP_200_OK,
            )

        # Créer la nouvelle conversation
        # user1 = celui qui initie (user_id le plus petit en premier
        # pour respecter la contrainte UNIQUE de la BDD)
        if request.user.id < user2.id:
            conv = Conversation.objects.create(
                user1=request.user, user2=user2
            )
        else:
            conv = Conversation.objects.create(
                user1=user2, user2=request.user
            )

        return Response(
            ConversationSerializer(conv).data,
            status=status.HTTP_201_CREATED,
        )


# ════════════════════════════════════════════════════════
# MESSAGES
# ════════════════════════════════════════════════════════

class MessageListCreateView(APIView):
    """
    GET  /api/matching/conversations/<id>/messages/
         → lire tous les messages d'une conversation
         → marque automatiquement les messages non lus comme lus

    POST /api/matching/conversations/<id>/messages/
         → envoyer un message
         Corps : { "contenu": "Bonjour !" }
    """
    permission_classes = [IsAuthenticated]

    def _get_conversation(self, pk, user):
        """Vérifie que l'utilisateur est bien membre de la conversation."""
        try:
            conv = Conversation.objects.get(pk=pk)
        except Conversation.DoesNotExist:
            return None
        if conv.user1 != user and conv.user2 != user:
            return None
        return conv

    def get(self, request, pk):
        conv = self._get_conversation(pk, request.user)
        if not conv:
            return Response(
                {'error': 'Conversation introuvable ou accès non autorisé.'},
                status=status.HTTP_404_NOT_FOUND,
            )

        messages = conv.messages.select_related('expediteur').order_by('envoye_le')

        # Marquer comme lus les messages que l'autre a envoyés
        messages.exclude(expediteur=request.user).filter(lu=False).update(lu=True)

        return Response(
            MessageSerializer(messages, many=True).data,
            status=status.HTTP_200_OK,
        )

    def post(self, request, pk):
        conv = self._get_conversation(pk, request.user)
        if not conv:
            return Response(
                {'error': 'Conversation introuvable ou accès non autorisé.'},
                status=status.HTTP_404_NOT_FOUND,
            )

        contenu = request.data.get('contenu', '').strip()
        if not contenu:
            return Response(
                {'error': 'Le contenu du message ne peut pas être vide.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        message = Message.objects.create(
            conversation=conv,
            expediteur=request.user,
            contenu=contenu,
        )

        return Response(
            MessageSerializer(message).data,
            status=status.HTTP_201_CREATED,
        )
