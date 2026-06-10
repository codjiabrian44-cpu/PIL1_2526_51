import psycopg2 
from datetime import datetime
# connexion a la base de données
def get_db_connection():
    return psycopg2.connect(
        host="localhost",
        database="IFRI_MENTORLINK.DB",
        user="postgres",
        password=""

    )
def executer_mactching_global():
    conn=get_db_connection()
    cursor=conn.cursor()
#1.Recuperation des annonce copatibles(offre vs demandes sur une mm matiere)
#On cherche a associer un utilisateur A(offre) a un utilisateur B(demande pour un mm skill_id
query_annonces="""
SELECT o.user_id AS mentor_id,
d.user_id AS mentore_id,
o.skill_id,
U_mentor.filiere AS f_mentor,
U_mentore.filiere AS f_mentore,
U_mentor.niveau AS n_mentor
FROM annonces o 
JOIN annonces d ON o.skill_id=d.skill_id
JOIN users u_mentor ON o.user_id=u_mentor_id
JOIN users u_mentore ON d.user_id=u_mentore_id
WHERE o.type='offre' AND d.type='demande'
 AND o.active=TRUE
AND d.active=TRUE
AND o.user_id != d.user_id 
"""
cursor.execute(query_annonces)
paire_potentielle=cursor.fetchall()
#boucle de traitement
for in  paire_potentielles:
    mentor_id,mentore_id,skill_id,f_mentor,n_mentor,f_mentore,n_mentore=paire
    #initialisation du score 
    score_competence=40 #deja verifier dans les requetes a travers la l'auto jointure de la table annonce via les maitere(skill)
    score_horaire=0
    score_academique=0
    #calcul du score horaire 
query_dispos="""
SELECT COUNT(*)
FROM disponibilites dm 
JOIN diponibilites dme ON dm.jour = dme.jour AND dm.creneau=dme.creneau
WHERE dm.user_id= %s AND dme.user_id= %s
"""
cursor.execute(query_dispos,mentor_id,mentore_ids)
creaneu_commun=cursor.fetchone()[0]

if creneau_commun >=3:
         score_horaire=40
elif creneau_commun==2:
        score_horaire=30
elif creaneau_commun==1:
        score_horaire=15
    #calcul de la proximite academique
    #bonus si mm filiere
if f_mentor==f_mentore:
    score_academique+=10
        # bonus si le mentor est plus grade
niveaux_ordre|={'L1':1,'L2':2,'L3':3,'M1':4,'M2':5}
niv_mentor_num=niveaux_ordre.get(n_mentor,1)
niv_mentore_num=niveaux_ordre.get(n_mentore,1)
if niv_mentor_num>niv_mentore_num:
      score_academique +=10 # mentors experimente plus ideal
elif niv_mentor_num==niv_mentore_num:
      score_academique+=5 # mm niv (entraide)
      # score final(cumule)
score_total=score_competence+score_horaire+score_academique
# ISERTION OU MISE A JOUR DANS LA TABLE MACTCHES
# on verifie si le match exixte deja pour eviter les doublons
query_check=""" 
SELECT id from macthes 
WHERE mentor_id =%s AND mentore_id=%s AND skill_id=%s
cursor.execute(query check,mentor_id,mentore_id,skill_id)
"""
macth_existant=cursor.fecthone()
if macth_existant:
# Mise a jour du score si la situation a change
    query_update="UPDATE matches SET score=%s WHERE id=%s"
    cursor.execute(query_update,score_total,macthe_existant[0])
else:
      query_insert=""" INSERT INTO matches (mentor_id,mentore_id,skill_id,score,created_at)
      VALUES(%s,%s,%s,%s,now())"""
      cusor.execute(query_insert,mentor_id,mentore_id,skill,id,score_total)
#validation des transactions et fermeture
conn.commit()
cursor.close()
conn.close()
if_name_=="__main__":
executer_matching_global()
