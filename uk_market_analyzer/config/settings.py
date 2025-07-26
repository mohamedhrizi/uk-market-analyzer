
import os
from pathlib import Path
import yaml

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
LOGS_DIR = BASE_DIR / "logs"
CACHE_DIR = DATA_DIR / "cache"

for directory in [DATA_DIR, LOGS_DIR, CACHE_DIR]:
    directory.mkdir(exist_ok=True)

SCRAPING_CONFIG = {
    'request_timeout': 10,
    'delay_between_requests': 1.0,
    'max_retries': 3,
    'batch_size': 50,
    'max_workers': 3,
}

USER_AGENTS = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
]

EXPORT_CONFIG = {
    'csv_delimiter': ',',
    'excel_engine': 'openpyxl',
    'max_rows_per_file': 100000,
}

UK_TLD_PATTERNS = [
    '.co.uk', '.org.uk', '.gov.uk', '.ac.uk',
    '.nhs.uk', '.police.uk', '.sch.uk'
]

# Robust project_config.yaml loader
def get_project_config():
    config_path = BASE_DIR / "uk_market_analyzer" / "project_config.yaml"
    if not config_path.exists():
        raise FileNotFoundError(f"project_config.yaml not found at {config_path}")
    with open(config_path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)
    