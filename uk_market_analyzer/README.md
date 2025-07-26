# UK Market Analyzer

Outil d'analyse automatisée du marché B2B UK via collecte, analyse et export de données web.


## ARCHITECHTURE

uk_market_analyzer/
│
├── README.md                     # ➤ Documentation principale du projet (objectif, usage, commandes)
├── requirements.txt              # ➤ Liste des bibliothèques nécessaires (requests, bs4, pandas, etc.)
├── .env                          # ➤ Fichier de configuration environnementale (clé API) – NON versionné
├── .env.example                  # ➤ Exemple de format pour .env à dupliquer
├── .gitignore                   # ➤ Fichiers/dossiers à ignorer dans Git (ex: .env, /cache, /logs)
│
├── project_config.yaml           # ➤ Paramètres du projet (API keys, limites, options batch) modifiables sans coder
│
├── config/                       # 📁 Configuration Python centralisée
│   ├── settings.py               # ➤ Chargement de YAML/.env et configuration globale (via dotenv ou pyyaml)
│   └── api_keys.py               # ➤ Gestion sécurisée des clés API utilisées dans le projet
│
├── src/                          # 📁 Code source principal (logique du projet)
│   ├── __init__.py
│
│   ├── collectors/               # 📁 Phase 1 : Collecte automatique d’URLs
│   │   ├── __init__.py
│   │   ├── search_collector.py      # ➤ Requêtes vers Google/Bing APIs (Google Custom Search API)
│   │   ├── directory_collector.py   # ➤ Scraping d’annuaires B2B UK (e.g. yelp.co.uk, hotfrog.uk…)
│   │   └── url_deduplicator.py      # ➤ Nettoyage & filtrage des doublons par domaine racine
│
│   ├── analyzers/               # 📁 Phase 2 : Analyse des URLs collectées
│   │   ├── __init__.py
│   │   ├── email_finder.py         # ➤ Récupération emails via Hunter.io ou scraping léger
│   │   ├── tech_detector.py        # ➤ Appels API vers Wappalyzer/BuiltWith pour détecter CMS/framework
│   │   ├── social_extractor.py     # ➤ Extraction des réseaux sociaux (Twitter, LinkedIn…) via regex/meta
│   │   └── site_info.py            # ➤ Langue, responsive, blog, status HTTP, etc.
│
│   ├── storage/                 # 📁 Phase 3 : Sauvegarde et export des données
│   │   ├── __init__.py
│   │   ├── csv_manager.py          # ➤ Lecture/écriture CSV des données brutes et nettoyées
│   │   ├── json_cache.py           # ➤ Système de cache local par domaine (évite requêtes inutiles)
│   │   ├── excel_exporter.py       # ➤ Exportation finale vers Excel avec mise en forme
│   │   └── batcher.py              # ➤ Découpe des URLs par lots (batch) pour traitements parallèles
│
│   └── utils/                   # 📁 Fonctions d’aide (génériques)
│       ├── __init__.py
│       ├── http_client.py          # ➤ Envoi de requêtes avec gestion d’erreurs/timeouts/headers
│       ├── rate_limiter.py         # ➤ Contrôle de débit (ex: 1 req/s) pour APIs ou scraping
│       ├── logger.py               # ➤ Gestion simple des logs pour debug
│       └── validators.py           # ➤ Vérifie la validité des URLs, emails, formats
│
├── cli.py                       # ➤ Interface de ligne de commande principale (`click`)
├── main.py                      # ➤ Entrée globale du script pour lancer tout automatiquement (optionnel)
│
├── data/                        # 📁 Dossier de stockage des résultats
│   ├── urls_collected.csv          # ➤ Fichier brut d’URLs collectées
│   ├── sites_analyzed.csv          # ➤ Résultats complets d’analyse par site
│   ├── final_export.xlsx           # ➤ Données filtrées/exportées pour livrables
│   └── cache/                      # ➤ JSON cache (1 par domaine)
│       ├── site1.co.uk.json
│       └── ...
│
├── logs/                        # 📁 Logs détaillés
│   ├── collector.log               # ➤ Log de la phase de collecte
│   ├── analyzer.log                # ➤ Log des erreurs ou succès de l’analyse
│   └── errors.log                  # ➤ Fichier central des erreurs (timeouts, erreurs API, etc.)
│
└── tests/                       # 📁 Tests unitaires simples (avec pytest)
    ├── test_collectors.py          # ➤ Tester recherche, déduplication
    ├── test_analyzers.py           # ➤ Tester email_finder, tech_detector
    └── test_export.py              # ➤ Tester export Excel/CSV


## Structure
- Collecte d'URLs (Google/Bing, annuaires)
- Analyse technique et sociale des sites
- Export CSV/Excel, cache JSON

## Usage
- Configurer `.env` et `project_config.yaml`
- Installer les dépendances :

  Sous Windows (sans activer le venv) :
  ```
  C:/Users/mhriz/internship_project/.venv/Scripts/python.exe -m pip install -r requirements.txt
  ```
  Sous Linux/Mac :
  ```
  pip install -r requirements.txt
  ```
- Lancer via `python main.py` ou `python cli.py`

## Commandes principales
- Collecte : `python cli.py collect`
- Analyse : `python cli.py analyze`
- Export : `python cli.py export`

## Dépendances
Voir `requirements.txt` pour la liste complète.
