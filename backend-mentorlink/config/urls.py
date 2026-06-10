from django.contrib import admin
from django.urls import path, include
from django.views.generic import TemplateView

urlpatterns = [
    path('admin/', admin.site.urls),

    # Pages HTML
    path('', TemplateView.as_view(template_name='index.html'), name='home'),
    path('login-1.html', TemplateView.as_view(template_name='login-1.html')),
    path('register-1.html', TemplateView.as_view(template_name='register-1.html')),
    path('dashboard-1.html', TemplateView.as_view(template_name='dashboard-1.html')),
    path('matching.html', TemplateView.as_view(template_name='matching.html')),
    path('messages.html', TemplateView.as_view(template_name='messages.html')),
    path('session.html', TemplateView.as_view(template_name='session.html')),
    path('profile-1.html', TemplateView.as_view(template_name='profile-1.html')),
    path('recover.html', TemplateView.as_view(template_name='recover.html')),
    path('index.html', TemplateView.as_view(template_name='index.html')),
    # APIs
    path('api/', include('accounts.urls')),
    path('api/', include('matching.urls')),
    path('api/', include('seances.urls')),
    path('api/', include('messagerie.urls')),
]