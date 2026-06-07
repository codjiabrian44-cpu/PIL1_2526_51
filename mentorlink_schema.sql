-- ============================================================
--  IFRI MentorLink — Schéma de base de données
--  SGBD : PostgreSQL / Supabase
--  Version : FINALE v2 (colonnes sessions complétées)
-- ============================================================


-- ------------------------------------------------------------
-- 1. UTILISATEURS
--    Chaque personne inscrite sur la plateforme
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS users (
    id            SERIAL PRIMARY KEY,
    nom           VARCHAR(100)  NOT NULL,
    prenom        VARCHAR(100)  NOT NULL,
    email         VARCHAR(150)  NOT NULL UNIQUE,
    telephone     VARCHAR(20)   NOT NULL UNIQUE,
    mot_de_passe  VARCHAR(255)  NOT NULL,           -- sera hashé par le backend
    photo_profil  VARCHAR(300),                     -- chemin ou URL de la photo
    filiere       VARCHAR(50)   NOT NULL,           -- IA / IM / GL / SE&IoT / SI
    niveau        VARCHAR(10)   NOT NULL,           -- L1 / L2 / L3 / M1 / M2 / Alumni
    bio           TEXT,
    created_at    TIMESTAMP     DEFAULT NOW()
);


-- ------------------------------------------------------------
-- 2. COMPÉTENCES / MATIÈRES
--    Liste des matières enseignées à l'IFRI
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS skills (
    id   SERIAL PRIMARY KEY,
    nom  VARCHAR(150) NOT NULL UNIQUE
);

-- Données initiales : matières des deux semestres de L1
INSERT INTO skills (nom) VALUES
    ('Logique, arithmétique et ses applications'),
    ('Algèbre linéaire et applications'),
    ('Analyse et applications'),
    ('Analyse combinatoire, calcul des probabilités et applications'),
    ('Statistiques inférentielles et applications'),
    ('Architecture et topologie des réseaux informatiques'),
    ('Utilisation et administration sous Windows/Linux'),
    ('Outils de base en informatique'),
    ('Algorithmique'),
    ('Langage C'),
    ('Déontologie et droit liés aux TIC'),
    ('Techniques d''expression écrite et orale'),
    ('Administration des réseaux sous Windows/Linux'),
    ('Suites et séries numériques'),
    ('Équations différentielles et calcul intégral'),
    ('Théorie des graphes et applications'),
    ('Recherche opérationnelle et applications'),
    ('Développement web'),
    ('Infographie'),
    ('Théorie des bases de données et algèbre relationnelle'),
    ('SGBD et langage SQL'),
    ('Programmation Python'),
    ('Anglais technique')
ON CONFLICT (nom) DO NOTHING;


-- ------------------------------------------------------------
-- 3. COMPÉTENCES PAR UTILISATEUR
--    Ce que chaque utilisateur maîtrise ou souhaite apprendre
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS user_skills (
    id       SERIAL PRIMARY KEY,
    user_id  INT  NOT NULL REFERENCES users(id)  ON DELETE CASCADE,
    skill_id INT  NOT NULL REFERENCES skills(id) ON DELETE CASCADE,
    type     VARCHAR(10) NOT NULL CHECK (type IN ('maitrise', 'lacune')),
    UNIQUE (user_id, skill_id, type)
);


-- ------------------------------------------------------------
-- 4. DISPONIBILITÉS
--    Les créneaux horaires habituels de chaque utilisateur
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS disponibilites (
    id          SERIAL PRIMARY KEY,
    user_id     INT   NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    jour        VARCHAR(15) NOT NULL CHECK (jour IN ('lundi', 'mardi', 'mercredi', 'jeudi', 'vendredi', 'samedi', 'dimanche')),
    heure_debut TIME  NOT NULL,
    heure_fin   TIME  NOT NULL,
    CONSTRAINT horaire_valide CHECK (heure_fin > heure_debut)
);


-- ------------------------------------------------------------
-- 5. ANNONCES (offres et demandes de mentorat)
--    Un utilisateur peut proposer ou demander de l'aide
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS annonces (
    id          SERIAL PRIMARY KEY,
    user_id     INT         NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    type        VARCHAR(10) NOT NULL CHECK (type IN ('offre', 'demande')),
    skill_id    INT         NOT NULL REFERENCES skills(id),
    format      VARCHAR(15) NOT NULL CHECK (format IN ('presentiel', 'en_ligne', 'les_deux')),
    description TEXT,
    active      BOOLEAN     DEFAULT TRUE,
    created_at  TIMESTAMP   DEFAULT NOW()
);


-- ------------------------------------------------------------
-- 6. MATCHING
--    Résultats de l'algorithme : qui peut aider qui et sur quoi
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS matches (
    id          SERIAL PRIMARY KEY,
    mentor_id   INT          NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    mentore_id  INT          NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    skill_id    INT          NOT NULL REFERENCES skills(id),
    score       NUMERIC(5,2) NOT NULL,   -- score de compatibilité (ex: 87.50)
    created_at  TIMESTAMP    DEFAULT NOW(),
    CONSTRAINT match_different_users CHECK (mentor_id <> mentore_id),
    UNIQUE (mentor_id, mentore_id, skill_id)
);


-- ------------------------------------------------------------
-- 7. SESSIONS DE MENTORAT
--    Les séances planifiées entre mentor et mentoré
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS sessions (
    id            SERIAL PRIMARY KEY,
    mentor_id     INT         NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    mentore_id    INT         NOT NULL REFERENCES users(id),
    skill_id      INT         NOT NULL REFERENCES skills(id),
    format        VARCHAR(15) NOT NULL CHECK (format IN ('presentiel', 'en_ligne')),
    date_heure    TIMESTAMP   NOT NULL,
    duree         INT         NOT NULL,                  -- durée en minutes
    statut        VARCHAR(15) NOT NULL CHECK (statut IN ('en_attente', 'confirmee', 'annulee', 'terminee')),

    -- Informations pratiques de la session
    sujet         VARCHAR(200),                          -- ex: "Revue Architecture de Soutenance"
    lien_reunion  VARCHAR(300),                          -- lien Google Meet / Discord / Zoom (si en_ligne)
    lieu          VARCHAR(200),                          -- ex: "Labo Informatique - IFRI" (si présentiel)

    created_at    TIMESTAMP   DEFAULT NOW(),
    CONSTRAINT session_different_users CHECK (mentor_id <> mentore_id)
);


-- ------------------------------------------------------------
-- 8. CONVERSATIONS
--    Une conversation privée entre deux utilisateurs
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS conversations (
    id         SERIAL PRIMARY KEY,
    user1_id   INT  NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    user2_id   INT  NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    created_at TIMESTAMP DEFAULT NOW(),
    CONSTRAINT conversation_different_users CHECK (user1_id <> user2_id),
    UNIQUE (user1_id, user2_id)
);


-- ------------------------------------------------------------
-- 9. MESSAGES
--    Les messages échangés dans une conversation
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS messages (
    id               SERIAL PRIMARY KEY,
    conversation_id  INT   NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
    expediteur_id    INT   NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    contenu          TEXT  NOT NULL,
    lu               BOOLEAN   DEFAULT FALSE,
    envoye_le        TIMESTAMP DEFAULT NOW()
);


-- ------------------------------------------------------------
-- 10. AVIS / ÉVALUATIONS DES MENTORS
--     Un mentoré peut laisser un avis sur un mentor
--     après une session terminée
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS reviews (
    id           SERIAL PRIMARY KEY,
    reviewer_id  INT  NOT NULL REFERENCES users(id) ON DELETE CASCADE,  -- celui qui donne l'avis
    mentor_id    INT  NOT NULL REFERENCES users(id) ON DELETE CASCADE,  -- celui qui reçoit l'avis
    session_id   INT  REFERENCES sessions(id) ON DELETE SET NULL,       -- session concernée (optionnel)
    rating       INT  NOT NULL CHECK (rating >= 1 AND rating <= 5),     -- note de 1 à 5
    comment      TEXT,
    created_at   TIMESTAMP DEFAULT NOW(),
    CONSTRAINT avis_different_users CHECK (reviewer_id <> mentor_id),
    UNIQUE (reviewer_id, mentor_id)   -- un seul avis par paire reviewer/mentor
);

-- Index pour accélérer les requêtes fréquentes sur les avis
CREATE INDEX IF NOT EXISTS idx_reviews_mentor_id   ON reviews(mentor_id);
CREATE INDEX IF NOT EXISTS idx_reviews_rating      ON reviews(rating);
CREATE INDEX IF NOT EXISTS idx_reviews_created_at  ON reviews(created_at DESC);


-- ------------------------------------------------------------
-- 11. VUE : STATISTIQUES DES AVIS PAR MENTOR
--     Utilisée pour afficher la note moyenne sur le profil
--     et dans la section témoignages de index.html
-- ------------------------------------------------------------
CREATE OR REPLACE VIEW mentor_review_stats AS
SELECT
    u.id                             AS mentor_id,
    u.nom,
    u.prenom,
    u.photo_profil,
    u.filiere,
    u.niveau,
    COUNT(r.id)                      AS total_avis,
    ROUND(AVG(r.rating)::NUMERIC, 1) AS note_moyenne,
    MAX(r.created_at)                AS dernier_avis
FROM users u
LEFT JOIN reviews r ON r.mentor_id = u.id
GROUP BY u.id, u.nom, u.prenom, u.photo_profil, u.filiere, u.niveau;


-- ------------------------------------------------------------
-- 12. VUE : AVIS RÉCENTS AVEC INFOS COMPLÈTES
--     Utilisée par le backend pour alimenter index.html
--     (section "Ce que disent nos utilisateurs")
--
--     Exemple d'appel backend :
--     SELECT * FROM recent_reviews ORDER BY created_at DESC LIMIT 3;
-- ------------------------------------------------------------
CREATE OR REPLACE VIEW recent_reviews AS
SELECT
    r.id,
    r.rating,
    r.comment,
    r.created_at,
    -- Infos sur le mentor évalué
    mentor.id           AS mentor_id,
    mentor.nom          AS mentor_nom,
    mentor.prenom       AS mentor_prenom,
    mentor.photo_profil AS mentor_photo,
    mentor.filiere      AS mentor_filiere,
    mentor.niveau       AS mentor_niveau,
    -- Infos sur l'auteur de l'avis
    reviewer.nom        AS reviewer_nom,
    reviewer.prenom     AS reviewer_prenom
FROM reviews r
JOIN users mentor   ON mentor.id   = r.mentor_id
JOIN users reviewer ON reviewer.id = r.reviewer_id;


-- ============================================================
--  FIN DU SCHÉMA
-- ============================================================
