# mentorlink/urls.py
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),

    # Module 1 — Authentification & Profils
    path('api/', include('accounts.urls')),

    # Module 2 — Matching & Messagerie
    path('api/matching/', include('matching.urls')),
]
