import datetime
from typing import List, Dict, Any
from accounts.models import User, Skill
from .models import Match

def get_niveau_value(niveau_str: str) -> int:
    """Convertit un niveau d'études en valeur numérique pour permettre les comparaisons."""
    niveaux_map = {
        'L1': 1, 'L2': 2, 'L3': 3,
        'M1': 4, 'M2': 5, 'Alumni': 6
    }
    return niveaux_map.get(niveau_str, 0)

def check_time_overlap(dispos_a, dispos_b) -> float:
    """
    Calcule le temps total en commun (en heures) entre deux listes de disponibilités.
    """
    heures_en_commun = 0.0
    for da in dispos_a:
        for db in dispos_b:
            if da.jour == db.jour:
                debut_max = max(da.heure_debut, db.heure_debut)
                fin_min = min(da.heure_fin, db.heure_fin)
                if debut_max < fin_min:
                    delta = datetime.datetime.combine(datetime.date.today(), fin_min) - \
                            datetime.datetime.combine(datetime.date.today(), debut_max)
                    heures_en_commun += delta.total_seconds() / 3600.0
    return heures_en_commun

def calculate_match_score(user_a: User, user_b: User) -> Dict[str, Any]:
    """
    Calcule le score de compatibilité pondéré (max 100) entre user_a (mentoré) et user_b (mentor).
    """
    score = 0.0
    details = {
        "matched_competences": [],
        "filiere_match": False,
        "niveau_bonus": False,
        "heures_communes": 0.0
    }
    
    # 1. Compatibilité des compétences (50 points)
    a_lacunes = set(user_a.skills.filter(type='lacune').values_list('skill__id', flat=True))
    b_maitrises = set(user_b.skills.filter(type='maitrise').values_list('skill__id', flat=True))
    
    common_skill_ids = a_lacunes.intersection(b_maitrises)
    
    if common_skill_ids:
        score += 50.0
        details["matched_competences"] = list(common_skill_ids)
    else:
        return {"score": 0.0, "details": details}

    # 2. Proximité des filières (15 points)
    if user_a.filiere and user_b.filiere and user_a.filiere == user_b.filiere:
        score += 15.0
        details["filiere_match"] = True
        
    # 3. Logique de Niveau (10 points)
    niveau_a = get_niveau_value(user_a.niveau)
    niveau_b = get_niveau_value(user_b.niveau)
    
    if niveau_b >= niveau_a:
        score += 10.0
        details["niveau_bonus"] = True

    # 4. Compatibilité Horaire (25 points)
    heures_communes = check_time_overlap(user_a.disponibilites.all(), user_b.disponibilites.all())
    details["heures_communes"] = round(heures_communes, 2)
    
    ratio_horaire = min(heures_communes / 2.0, 1.0)
    score += ratio_horaire * 25.0

    return {"score": round(score, 2), "details": details}

def lancer_matching(mentore: User) -> list:
    """
    Lance l'algorithme complet pour un mentoré donné, sauvegarde les matchs en BDD
    et retourne la liste formatée pour les vues.
    """
    resultats = []
    
    # On cherche les mentors potentiels (tous les autres utilisateurs)
    other_users = User.objects.filter(is_active=True).exclude(id=mentore.id)
    
    for mentor in other_users:
        match_data = calculate_match_score(mentore, mentor)
        score = match_data["score"]
        
        if score > 0:
            for skill_id in match_data["details"]["matched_competences"]:
                skill = Skill.objects.get(id=skill_id)
                
                # Sauvegarde en base de données pour que l'API et le frontend puissent l'utiliser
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
                
    # Trier par score décroissant pour le frontend
    resultats = sorted(resultats, key=lambda x: x["score"], reverse=True)
    return resultats
