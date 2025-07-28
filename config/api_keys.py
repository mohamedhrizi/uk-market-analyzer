# config/api_keys.py

import os
from dotenv import load_dotenv
from pathlib import Path

# Always load .env from the uk_market_analyzer directory
dotenv_path = Path(__file__).parent.parent / ".env"
load_dotenv(dotenv_path=dotenv_path)

class APIKeys:
    GOOGLE_API_KEY = os.getenv('GOOGLE_API_KEY')
    GOOGLE_SEARCH_ENGINE_ID = os.getenv('GOOGLE_SEARCH_ENGINE_ID')
    HUNTER_API_KEY = os.getenv('HUNTER_API_KEY')
    WAPPALYZER_API_KEY = os.getenv('WAPPALYZER_API_KEY')

    @classmethod
    def validate_required_keys(cls):
        required_keys = {
            'GOOGLE_API_KEY': cls.GOOGLE_API_KEY,
            'GOOGLE_SEARCH_ENGINE_ID': cls.GOOGLE_SEARCH_ENGINE_ID,
        }
        # Debug output for troubleshooting
        for key, value in required_keys.items():
            print(f"DEBUG: {key} = {value}")
        missing_keys = [key for key, value in required_keys.items() if not value]
        if missing_keys:
            raise ValueError(f"Clés API manquantes: {', '.join(missing_keys)}")
        return True
