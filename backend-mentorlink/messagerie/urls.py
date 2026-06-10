from django.urls import path
from . import views

# app_name = 'messagerie'

urlpatterns = [
    path('conversations/',
         views.ConversationListCreateView.as_view(),
         name='conversations'),
    path('conversations/<int:pk>/messages/',
         views.MessageListCreateView.as_view(),
         name='messages'),
]