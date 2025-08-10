#!/usr/bin/env python3
"""
Script pour créer le fichier .env avec l'encodage correct
"""

env_content = """# UK Market Analyzer - Configuration API Keys
GOOGLE_API_KEY=your_google_api_key_here
GOOGLE_SEARCH_ENGINE_ID=your_search_engine_id_here
HUNTER_API_KEY=24d28f3672d960f2802d0ad019b284ec8f85e39e
SCRAPING_DELAY_MIN=1
SCRAPING_DELAY_MAX=3
REQUEST_TIMEOUT=15
MAX_PAGES_PER_SITE=3
BATCH_SIZE=50
MAX_DAILY_REQUESTS=1000
"""

with open('.env', 'w', encoding='utf-8') as f:
    f.write(env_content)

print("✅ Fichier .env créé avec succès !")
print("📋 Contenu :")
print(env_content)
