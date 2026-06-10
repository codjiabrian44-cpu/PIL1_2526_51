# matching/algorithm.py
"""
Algorithme de matching IFRI_MentorLink
=======================================
Principe :
  Un mentore cherche de l'aide sur une compétence (lacune).
  Un mentor propose de l'aide sur cette même compétence (maitrise).
  L'algorithme calcule un score de compatibilité entre 0 et 100.

Critères de scoring :
  1. Compétence commune          → 60 points (obligatoire)
  2. Disponibilité commune       → 25 points
  3. Même filière                → 10 points
  4. Même format d'annonce       → 5 points
"""

from decimal import Decimal
from .models import Annonce, Match
from accounts.models import User, UserSkill


def calculer_score(mentor: User, mentore: User, skill_id: int) -> Decimal:
    """
    Calcule le score de compatibilité entre un mentor et un mentoré
    pour une compétence donnée.
    Retourne un Decimal entre 0 et 100.
    """
    score = Decimal('0')

    # ── Critère 1 : Compétence commune (60 pts) ──────────────
    # Le mentor doit maîtriser la compétence
    mentor_maitrise = UserSkill.objects.filter(
        user=mentor, skill_id=skill_id, type='maitrise'
    ).exists()

    # Le mentoré doit avoir cette compétence en lacune
    mentore_lacune = UserSkill.objects.filter(
        user=mentore, skill_id=skill_id, type='lacune'
    ).exists()

    if not (mentor_maitrise and mentore_lacune):
        # Incompatibilité fondamentale — score nul
        return Decimal('0')

    score += Decimal('60')

    # ── Critère 2 : Disponibilités communes (25 pts) ─────────
    jours_mentor  = set(
        mentor.disponibilites.values_list('jour', flat=True)
    )
    jours_mentore = set(
        mentore.disponibilites.values_list('jour', flat=True)
    )
    jours_communs = jours_mentor & jours_mentore

    if jours_communs:
        # Points proportionnels au nombre de jours communs (max 3)
        points = min(len(jours_communs), 3) / 3 * 25
        score += Decimal(str(round(points, 2)))

    # ── Critère 3 : Même filière (10 pts) ────────────────────
    if mentor.filiere and mentore.filiere:
        if mentor.filiere.strip().lower() == mentore.filiere.strip().lower():
            score += Decimal('10')

    # ── Critère 4 : Format d'annonce compatible (5 pts) ──────
    annonce_mentor  = Annonce.objects.filter(
        user=mentor, skill_id=skill_id, type='offre', active=True
    ).first()
    annonce_mentore = Annonce.objects.filter(
        user=mentore, skill_id=skill_id, type='demande', active=True
    ).first()

    if annonce_mentor and annonce_mentore:
        f1 = annonce_mentor.format
        f2 = annonce_mentore.format
        # Compatible si l'un des deux accepte "les_deux" ou formats identiques
        if f1 == f2 or f1 == 'les_deux' or f2 == 'les_deux':
            score += Decimal('5')

    return min(score, Decimal('100'))


def lancer_matching(mentore: User) -> list:
    """
    Lance l'algorithme complet pour un mentoré donné.

    1. Récupère toutes les lacunes du mentoré
    2. Pour chaque lacune, cherche les mentors qui maîtrisent cette compétence
    3. Calcule le score pour chaque paire (mentor, mentoré, skill)
    4. Sauvegarde les matches avec score >= 60 dans la table matches
    5. Retourne la liste des matches créés ou mis à jour

    Retourne : liste de dicts {mentor, mentore, skill, score}
    """
    resultats = []

    # Lacunes du mentoré
    lacunes = UserSkill.objects.filter(
        user=mentore, type='lacune'
    ).select_related('skill')

    if not lacunes.exists():
        return []

    for lacune in lacunes:
        skill = lacune.skill

        # Mentors qui maîtrisent cette compétence
        mentors_potentiels = UserSkill.objects.filter(
            type='maitrise', skill=skill
        ).exclude(
            user=mentore
        ).select_related('user')

        for us in mentors_potentiels:
            mentor = us.user

            score = calculer_score(mentor, mentore, skill.id)

            if score < Decimal('60'):
                continue  # Score trop bas — on ignore

            # Sauvegarde ou mise à jour du match
            match, created = Match.objects.update_or_create(
                mentor=mentor,
                mentore=mentore,
                skill=skill,
                defaults={'score': score}
            )

            resultats.append({
                'match_id':   match.id,
                'mentor_id':  mentor.id,
                'mentor':     f"{mentor.prenom} {mentor.nom}",
                'mentore_id': mentore.id,
                'skill':      skill.nom,
                'score':      float(score),
                'created':    created,
            })

    # Trier par score décroissant
    resultats.sort(key=lambda x: x['score'], reverse=True)
    return resultats
