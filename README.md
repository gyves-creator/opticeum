# opticeum.com : Opticeum

Site d'actualité automatique sur **la santé de la vue et de l'audition**, pour le grand public (lu aussi par les professionnels),
sur le modèle de techmobile.fr et rtlconso.fr.

- **le robot** (`pipeline/`) publie environ 4 articles par jour et jusqu'à 15 brèves « Le fil » de 6 h à 21 h (démarrage prudent),
  dans 7 rubriques : Vue des enfants, Maladies des yeux, Audition, Acouphènes et bruit, Recherche et traitements, Prévention,
  Soins et remboursements (+ International en secours, seulement si l'actualité française manque) ;
- **partage des sujets avec optiquali.fr** : Opticeum = santé (maladies, recherche, prévention, soins) ; Optiquali = commerce,
  lunettes, profession, marché ;
- règles de santé : étude ≠ recommandation, essai ≠ traitement disponible, aucun conseil médical personnel, aucun sensationnalisme,
  chiffres attribués à leur source ; médecines non prouvées exclues ;
- chaque article s'appuie sur la lecture d'au moins un article source et cite ses sources ;
- photos : Wikimedia Commons uniquement (ni logo, ni graphique, ni schéma, ni image choquante ou déplacée), vignettes 500 px ;
- IA : 3 modèles Groq gratuits en cascade (limite gratuite propre à chaque modèle), avec la même clé.

Tout se règle dans `config.yaml` (le nom du site aussi : il est repris dans toutes les pages via `{{nom}}`).

## Secrets GitHub (Settings → Secrets and variables → Actions)

`FTP_SERVER`, `FTP_USERNAME`, `FTP_PASSWORD`, `FTP_DOSSIER` (dossier du site sur le FTP, suivi de `/`), `GROQ_API_KEY`.
Sans `FTP_DOSSIER`, rien n'est envoyé sur OVH (sécurité). Pas de newsletter pour le moment.

## Fichier du Bureau

`outils/INSTALLER.bat` (double-clic, une seule fois) crée la tâche qui écrit `opticeum_en_cours.txt` sur le Bureau toutes les 30 minutes.

**Ne jamais supprimer la base de données OVH** : elle est partagée avec d'autres sites.

## Réveil extérieur (cron-job.org)

cron-job.org appelle l'API GitHub (workflow_dispatch, corps `{"ref":"main"}`) sur `.github/workflows/publication.yml`,
à 26 et 56 de chaque heure de 6 h à 20 h (heure de Paris). L'horaire GitHub (16 et 46) reste en secours ;
la file « concurrency » évite les doublons.
