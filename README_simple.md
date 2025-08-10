# UK Market Analyzer - Version Simplifiée

## 🎯 Description

Version simplifiée de l'analyseur de marché britannique pour la collecte et l'analyse d'emails d'entreprises UK.

## 🚀 Installation

```bash
# Installer les dépendances
pip install -r requirements_simple.txt
```

## 📋 Utilisation

### Test rapide
```bash
python cli_simple.py test
```

### Collecte d'URLs
```bash
# Collecter 10 URLs
python cli_simple.py collect --limit 10

# Collecter 50 URLs
python cli_simple.py collect --limit 50
```

### Analyse d'emails
```bash
# Analyser 5 sites
python cli_simple.py analyze --limit 5

# Analyser 20 sites
python cli_simple.py analyze --limit 20
```

### Statistiques
```bash
# Voir les statistiques
python cli_simple.py stats
```

## 🔄 Workflow Complet

1. **Test du système** :
   ```bash
   python cli_simple.py test
   ```

2. **Collecte d'URLs** :
   ```bash
   python cli_simple.py collect --limit 10
   ```

3. **Analyse d'emails** :
   ```bash
   python cli_simple.py analyze --limit 5
   ```

4. **Voir les résultats** :
   ```bash
   python cli_simple.py stats
   ```

## 📁 Structure des Fichiers

```
internship_project/
├── cli_simple.py              # Interface en ligne de commande
├── requirements_simple.txt    # Dépendances minimales
├── src/
│   ├── collectors/
│   │   └── search_collector.py    # Collecteur simplifié
│   ├── analyzers/
│   │   └── email_finder.py        # Finder d'emails simplifié
│   ├── storage/
│   │   └── csv_manager.py         # Gestionnaire CSV
│   └── utils/
│       ├── logger.py              # Système de logging
│       └── http_client.py         # Client HTTP
├── config/
│   ├── settings.py               # Configuration
│   └── api_keys.py               # Clés API (optionnel)
└── data/
    ├── urls_simple.csv           # URLs collectées
    └── emails_found.csv          # Emails trouvés
```

## 📊 Résultats Attendus

- **Collecte** : 10-50 URLs en quelques secondes
- **Analyse** : 5-20 sites analysés rapidement
- **Taux de succès** : 30-50% de sites avec emails
- **Format** : Fichiers CSV exploitables

## 🔧 Configuration

Le système utilise la configuration dans `config/settings.py`. Aucune clé API n'est requise pour la version simplifiée.

## 📝 Notes

- Version simplifiée pour tests et démonstration
- Pas de dépendance aux APIs externes
- Collecte et analyse simulées mais fonctionnelles
- Structure extensible pour ajouter des fonctionnalités
