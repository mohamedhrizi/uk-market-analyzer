# config/settings.py
"""
Configuration générale du projet UK Market Analyzer
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Chargement des variables d'environnement
load_dotenv()

# ===== CHEMINS DU PROJET =====
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
LOGS_DIR = PROJECT_ROOT / "logs"
CACHE_DIR = DATA_DIR / "cache"

# Création des dossiers nécessaires
DATA_DIR.mkdir(exist_ok=True)
LOGS_DIR.mkdir(exist_ok=True)
CACHE_DIR.mkdir(exist_ok=True)

# ===== CONFIGURATION SCRAPING =====
SCRAPING_CONFIG = {
    'delay_min': int(os.getenv('SCRAPING_DELAY_MIN', 1)),
    'delay_max': int(os.getenv('SCRAPING_DELAY_MAX', 3)),
    'timeout': int(os.getenv('REQUEST_TIMEOUT', 15)),
    'max_pages_per_site': int(os.getenv('MAX_PAGES_PER_SITE', 3)),
    'batch_size': int(os.getenv('BATCH_SIZE', 50)),
    'max_daily_requests': int(os.getenv('MAX_DAILY_REQUESTS', 1000))
}

# ===== USER AGENTS =====
USER_AGENTS = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/121.0',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:109.0) Gecko/20100101 Firefox/121.0'
]

# ===== PATTERNS TLD UK COMMERCIAUX =====
UK_COMMERCIAL_TLD_PATTERNS = [
    r'\.co\.uk$',
    r'\.org\.uk$',
    r'\.net\.uk$',
    r'\.ltd\.uk$',
    r'\.plc\.uk$',
    r'\.me\.uk$',
    r'\.sch\.uk$',
    r'\.ac\.uk$',
    r'\.gov\.uk$',
    r'\.nhs\.uk$',
    r'\.police\.uk$',
    r'\.mod\.uk$',
    r'\.mil\.uk$',
    r'\.parliament\.uk$'
]

# ===== DOMAINES EXCLUS =====
EXCLUDED_DOMAINS = [
    'gov.uk', 'ac.uk', 'nhs.uk', 'police.uk', 'sch.uk',
    'mod.uk', 'mil.uk', 'parliament.uk', 'judiciary.uk',
    'royal.uk', 'princeofwales.gov.uk', 'duchyofcornwall.org',
    'example.com', 'example.co.uk', 'test.com', 'localhost',
    '127.0.0.1', '0.0.0.0', 'invalid.com', 'placeholder.com'
]

# ===== MOTS-CLÉS EXCLUS =====
EXCLUDED_KEYWORDS = [
    'government', 'parliament', 'council', 'borough', 'county',
    'university', 'college', 'school', 'education', 'academic',
    'hospital', 'clinic', 'medical', 'health', 'nhs',
    'police', 'fire', 'emergency', 'security', 'military',
    'charity', 'non-profit', 'foundation', 'trust'
]

# ===== PAGES PRIORITAIRES POUR EMAILS =====
EMAIL_PRIORITY_PAGES = [
    '/',
    '/contact',
    '/contact-us',
    '/about',
    '/about-us',
    '/team',
    '/staff',
    '/people',
    '/careers',
    '/jobs',
    '/careers/contact',
    '/support',
    '/help',
    '/enquiry',
    '/enquiries'
]

# ===== PATTERNS EMAILS EXCLUS =====
EXCLUDED_EMAIL_PATTERNS = [
    'noreply', 'no-reply', 'donotreply', 'mailer-daemon',
    'postmaster', 'webmaster', 'admin@example', 'test@',
    'example@', 'sample@', 'demo@', 'placeholder@',
    'your-email', 'email@domain', 'name@company',
    'info@example', 'contact@example', 'username@',
    'user@', 'admin@', 'root@', 'system@',
    'feedback@', 'support@example', 'help@example'
]

# ===== DOMAINES EMAILS GÉNÉRIQUES =====
GENERIC_EMAIL_DOMAINS = [
    'example.com', 'example.co.uk', 'test.com', 'test.co.uk',
    'localhost', 'domain.com', 'company.com', 'business.com',
    'sample.com', 'demo.com', 'placeholder.com', 'invalid.com',
    'yourdomain.com', 'yourcompany.com', 'yourbusiness.com'
]

# ===== CONFIGURATION LOGGING =====
LOGGING_CONFIG = {
    'collector_log': LOGS_DIR / 'collector.log',
    'analyzer_log': LOGS_DIR / 'analyzer.log',
    'error_log': LOGS_DIR / 'errors.log',
    'level': 'INFO'
}

# ===== CONFIGURATION FICHIERS CSV =====
CSV_CONFIG = {
    'urls_file': DATA_DIR / 'urls_simple.csv',
    'emails_file': DATA_DIR / 'emails_found.csv',
    'encoding': 'utf-8',
    'delimiter': ','
}

# ===== CONFIGURATION GOOGLE API =====
GOOGLE_API_CONFIG = {
    'base_url': 'https://www.googleapis.com/customsearch/v1',
    'max_results_per_query': 10,
    'max_pages_per_query': 5,
    'rate_limit_delay': 0.1
}

# ===== REQUÊTES DE RECHERCHE UK =====
UK_SEARCH_QUERIES = [
    "site:.co.uk business",
    "site:.co.uk company", 
    "site:.co.uk services",
    "site:.co.uk shop",
    "site:.org.uk",
    "site:.co.uk restaurant",
    "site:.co.uk hotel",
    "site:.co.uk consulting",
    "site:.co.uk technology",
    "site:.co.uk retail",
    "site:.co.uk manufacturing",
    "site:.co.uk finance",
    "site:.co.uk insurance",
    "site:.co.uk legal",
    "site:.co.uk marketing"
] 