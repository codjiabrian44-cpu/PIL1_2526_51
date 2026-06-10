from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
         ('skills', '0001_initial'),
    ]

    operations = [
        migrations.CreateModel(
            name='Session',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('format', models.CharField(choices=[('presentiel', 'En présentiel'), ('en_ligne', 'En ligne')], help_text='Format: en présentiel ou en ligne', max_length=15)),
                ('date_heure', models.DateTimeField(help_text='Date et heure de début de la session')),
                ('duree', models.IntegerField(help_text='Durée en minutes (ex: 60, 90, 120)')),
                ('statut', models.CharField(choices=[('en_attente', 'En attente de confirmation'), ('confirmee', 'Confirmée par le mentor'), ('annulee', 'Annulée'), ('terminee', 'Terminée')], default='en_attente', help_text='État actuel de la session', max_length=15)),
                ('sujet', models.CharField(blank=True, help_text='Sujet ou titre de la session (ex: \'Algorithmique - Tri\')', max_length=200, null=True)),
                ('lien_reunion', models.CharField(blank=True, help_text='Lien de réunion (Zoom, Google Meet, etc.) si en_ligne', max_length=300, null=True)),
                ('lieu', models.CharField(blank=True, help_text='Adresse ou salle si présentiel', max_length=200, null=True)),
                ('created_at', models.DateTimeField(auto_now_add=True, help_text='Quand la session a été créée')),
                ('mentor', models.ForeignKey(help_text="L'utilisateur qui offre le mentorat", on_delete=django.db.models.deletion.CASCADE, related_name='sessions_as_mentor', to=settings.AUTH_USER_MODEL)),
                ('mentore', models.ForeignKey(help_text="L'utilisateur qui reçoit le mentorat", on_delete=django.db.models.deletion.CASCADE, related_name='sessions_as_mentee', to=settings.AUTH_USER_MODEL)),
                ('skill', models.ForeignKey(blank=True, help_text='La compétence/matière concernée', null=True, on_delete=django.db.models.deletion.CASCADE, related_name='sessions', to='skills.skill')),
            ],
            options={
                'db_table': 'sessions',
                'ordering': ['date_heure'],
            },
        ),
        migrations.AddIndex(
            model_name='session',
            index=models.Index(fields=['mentor'], name='sessions_mentor_idx'),
        ),
        migrations.AddIndex(
            model_name='session',
            index=models.Index(fields=['mentore'], name='sessions_mentore_idx'),
        ),
        migrations.AddIndex(
            model_name='session',
            index=models.Index(fields=['statut'], name='sessions_statut_idx'),
        ),
        migrations.AddIndex(
            model_name='session',
            index=models.Index(fields=['date_heure'], name='sessions_date_idx'),
        ),
    ]
