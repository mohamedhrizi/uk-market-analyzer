# UK Market Analyzer - Version 2.0

## 🎯 Description

Outil d'analyse de marché britannique pour la collecte et l'analyse d'emails d'entreprises UK. Version complète avec scraping réel et validation stricte des données.

## 🚀 Fonctionnalités

- **Collecte rapide d'URLs** : Google Custom Search API + listes prêtes (1000 URLs en 2-3 minutes)
- **Extraction d'emails** : Scraping réel multi-pages avec validation stricte
- **Validation qualité** : Rejet automatique des emails de test/exemple
- **Export complet** : CSV et Excel avec métadonnées détaillées
- **Statistiques avancées** : Taux de succès, répartition par TLD, etc.

## 📋 Prérequis

- Python 3.8+
- Clés API Google Custom Search
- Connexion Internet

## 🛠️ Installation

### 1. Cloner le projet
```bash
git clone <repository-url>
cd uk_market_analyzer
```

### 2. Installer les dépendances
```bash
pip install -r requirements.txt
```

### 3. Configuration des clés API
```bash
# Copier le fichier d'exemple
cp env_example.txt .env

# Éditer .env avec vos vraies clés
# GOOGLE_API_KEY=your_google_api_key_here
# GOOGLE_SEARCH_ENGINE_ID=your_search_engine_id_here
```

## 📖 Utilisation

### Test rapide
```bash
python cli_simple.py test
```

### Collecte d'URLs
```bash
# Collecter 1000 URLs
python cli_simple.py collect --limit 1000

# Collecter 500 URLs
python cli_simple.py collect --limit 500
```

### Analyse d'emails
```bash
# Analyser 100 sites
python cli_simple.py analyze --limit 100

# Analyser 500 sites
python cli_simple.py analyze --limit 500
```

### Statistiques
```bash
# Voir les statistiques
python cli_simple.py stats

# Statistiques d'un fichier spécifique
python cli_simple.py stats --input emails_found.csv
```

### Export Excel
```bash
# Export vers Excel
python cli_simple.py export

# Export avec nom personnalisé
python cli_simple.py export --input emails_found.csv --output results.xlsx
```

## 🔄 Workflow Complet

### 1. Test du système
```bash
python cli_simple.py test
```

### 2. Collecte massive d'URLs
```bash
python cli_simple.py collect --limit 1000
```

### 3. Analyse par batch
```bash
python cli_simple.py analyze --limit 500
```

### 4. Vérification des résultats
```bash
python cli_simple.py stats
```

### 5. Export final
```bash
python cli_simple.py export
```

## 📁 Structure du Projet

```
uk_market_analyzer/
├── README.md                    # Documentation principale
├── requirements.txt             # Dépendances Python
├── env_example.txt             # Exemple de configuration
├── .gitignore                 # Fichiers à ignorer
├── cli_simple.py              # Interface ligne de commande PRINCIPALE
├── main.py                    # Point d'entrée simple
│
├── config/
│   ├── __init__.py
│   ├── api_keys.py           # Gestion clés API (Google, Hunter.io)
│   └── settings.py           # Configuration générale du projet
│
├── src/
│   ├── __init__.py
│   ├── collectors/           # Phase 1 : Collecte d'URLs
│   │   ├── __init__.py
│   │   └── search_collector.py   # Collecteur Google API + listes prêtes
│   │
│   ├── analyzers/           # Phase 2 : Analyse des sites
│   │   ├── __init__.py
│   │   └── email_finder_real.py  # Extracteur d'emails par scraping réel
│   │
│   ├── storage/            # Phase 3 : Sauvegarde données
│   │   ├── __init__.py
│   │   └── csv_manager.py       # Gestion fichiers CSV
│   │
│   └── utils/              # Utilitaires
│       ├── __init__.py
│       ├── logger.py           # Système de logs
│       └── http_client.py      # Client HTTP avec retry
│
└── data/                   # Dossier de stockage
    ├── urls_simple.csv         # URLs collectées
    ├── emails_found.csv        # Résultats d'analyse
    └── cache/                  # Cache optionnel
```

## 📊 Résultats Attendus

### Performance Réaliste
- **Collecte** : 1000 URLs en 2-3 minutes
- **Analyse** : 500 sites en 1-2 heures
- **Taux de succès** : 20-40% (scraping seul)
- **Emails trouvés** : 400-800 emails totaux
- **Données finales** : ~5000 lignes exploitables

### Format CSV Final
```csv
domain,url,title,emails,email_count,confidence,source,pages_scraped,analyzed_date,status
tesco.com,https://www.tesco.com,Tesco,"careers@tesco.com;press@tesco.com",2,75,real_scraping,3,2025-08-10 23:30:15,analyzed
bbc.co.uk,https://www.bbc.co.uk,BBC,"",0,0,real_scraping,2,2025-08-10 23:31:22,no_emails
```

## 🔧 Configuration

### Variables d'environnement (.env)
```bash
# Google Custom Search API (OBLIGATOIRE)
GOOGLE_API_KEY=your_google_api_key_here
GOOGLE_SEARCH_ENGINE_ID=your_search_engine_id_here

# Configuration scraping
SCRAPING_DELAY_MIN=1
SCRAPING_DELAY_MAX=3
REQUEST_TIMEOUT=15
MAX_PAGES_PER_SITE=3

# Configuration batch
BATCH_SIZE=50
MAX_DAILY_REQUESTS=1000
```

### Paramètres de scraping
- **Délai entre requêtes** : 1-3 secondes
- **Timeout** : 15 secondes
- **Pages par site** : 3 maximum
- **User-Agents** : Rotation automatique

## 📈 Métriques de Qualité

### Indicateurs de Fonctionnement Correct
- **Taux de succès** : 20-40% (pas 100%)
- **Emails différents** par site
- **Domaines variés** dans les emails trouvés
- **Temps réaliste** : 8-15 secondes par site
- **Logs détaillés** montrant succès/échecs

### Indicateurs de Problème
- **Taux >80%** = Emails bidons
- **Emails identiques** = Validation défaillante
- **Temps <2s/site** = Pas de vrai scraping
- **Aucun log d'erreur** = Simulation

## 🚀 Déploiement

### Installation
```bash
pip install -r requirements.txt
cp env_example.txt .env
# Éditer .env avec vraies clés API
```

### Tests
```bash
python cli_simple.py test          # Test rapide 3 sites
python cli_simple.py collect --limit 100  # Test collecte
python cli_simple.py analyze --limit 10   # Test analyse
```

### Production
```bash
python cli_simple.py collect --limit 1000  # Collecte massive
python cli_simple.py analyze --limit 500   # Analyse batch
python cli_simple.py stats                 # Voir résultats
```

## 🎯 Objectif Final

Livrer un outil stable qui produit **10,000 lignes de données UK exploitables** avec :

- **1000+ domaines UK uniques**
- **400-800 emails business réels**
- **Métadonnées complètes** (confidence, source, dates)
- **Export CSV/Excel professionnel**
- **Documentation utilisateur claire**

## ⚠️ Important

**Priorité sur la QUALITÉ des données plutôt que la quantité.** Mieux vaut 500 emails réels que 5000 emails bidons.

## 📝 Notes

- Version 2.0 avec scraping réel et validation stricte
- Pas de dépendance aux APIs externes (sauf Google Search)
- Collecte et analyse authentiques avec délais anti-détection
- Structure extensible pour ajouter des fonctionnalités
- Logs détaillés pour debug et monitoring

## 🤝 Contribution

1. Fork le projet
2. Créer une branche feature (`git checkout -b feature/AmazingFeature`)
3. Commit les changements (`git commit -m 'Add some AmazingFeature'`)
4. Push vers la branche (`git push origin feature/AmazingFeature`)
5. Ouvrir une Pull Request

## 📄 Licence

Ce projet est sous licence MIT. Voir le fichier `LICENSE` pour plus de détails.

## 📞 Support

Pour toute question ou problème :
- Ouvrir une issue sur GitHub
- Consulter la documentation dans le code
- Vérifier les logs dans le dossier `logs/`
