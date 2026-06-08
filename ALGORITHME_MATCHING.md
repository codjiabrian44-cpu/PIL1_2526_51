# Documentation de l'Algorithme de Matching

Ce document explique simplement comment fonctionne l'algorithme de mise en relation entre mentors et mentorés (`matching_hach.py`). 

## Comment est calculé le score ?
L'algorithme donne une note sur **100 points** pour chaque paire d'étudiants. Ce score est la somme de 4 critères :

1. **Les Compétences (50 points)** : C'est le critère obligatoire. On regarde si ce que l'Étudiant A veut apprendre (ses lacunes) correspond à ce que l'Étudiant B maîtrise (ses forces). S'il y a au moins une matière en commun, on donne 50 points. S'il n'y en a aucune, le score est de 0 et le matching s'arrête là.
2. **Les Horaires (25 points)** : On calcule l'intersection exacte de leurs plages horaires (en croisant `jour`, `heure_debut` et `heure_fin`). S'ils ont 2 heures ou plus en commun, ils obtiennent 25 points. S'ils ont moins, c'est calculé au prorata (ex: 1h en commun = 12.5 points).
3. **La Filière (15 points)** : S'ils sont dans la même filière (ex: tous les deux en IA), ils gagnent 15 points, car les profs et la méthode de travail seront similaires.
4. **Le Niveau (10 points)** : Si le mentor a un niveau d'études supérieur ou égal à l'étudiant qu'il aide (ex: M1 aide un L2), il obtient un bonus de 10 points.

---

## Guide d'intégration pour le Backend

Salut ! Si tu t'occupes du backend (vues, API), voici comment tu peux utiliser cet algorithme dans ton code.

L'algorithme te fournit une fonction principale : `find_best_matches(user, limit=10)`.

**Comment l'appeler dans ton `views.py` :**

```python
from accounts.models import User
from .matching_hach import find_best_matches

# Imaginons que request.user est l'étudiant connecté qui cherche un mentor
def get_mentors(request):
    current_user = request.user
    
    # Récupère le Top 5 des meilleurs profils compatibles
    best_matches = find_best_matches(current_user, limit=5)
    
    # `best_matches` est une liste de dictionnaires.
    # Pour chaque match, tu as accès à :
    # - match["user"] -> L'objet User correspondant
    # - match["score"] -> Le pourcentage de compatibilité (ex: 87.5)
    # - match["details"] -> Un dict avec les infos ('heures_communes', 'matched_competences'...)
    
    # Tu peux ensuite renvoyer ça à ton template HTML ou en JSON
    return render(request, "matches.html", {"matches": best_matches})
```

**Notes importantes :**
- L'algo s'appuie sur le schéma SQL final de la base de données (notamment la table séparée pour les `disponibilites` avec `heure_debut` et `heure_fin`). Assure-toi que les modèles Django (`models.py`) soient bien à jour par rapport au SQL.
- Le tri se fait automatiquement : le meilleur match sera toujours en première position de la liste.
