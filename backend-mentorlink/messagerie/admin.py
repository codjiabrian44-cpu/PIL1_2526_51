from django.contrib import admin
from .models import Conversation, Message


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display  = ('id', 'user1', 'user2', 'created_at')
    search_fields = ('user1__email', 'user2__email')
    ordering      = ('-created_at',)


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display  = ('id', 'conversation', 'expediteur', 'contenu', 'lu', 'envoye_le')
    list_filter   = ('lu',)
    search_fields = ('expediteur__email', 'contenu')
    ordering      = ('-envoye_le',)