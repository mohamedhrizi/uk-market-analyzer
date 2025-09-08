# config/api_keys.py

import os
from dotenv import load_dotenv
from pathlib import Path

# Load .env from the project root directory
dotenv_path = Path(__file__).parent.parent / ".env"
if not load_dotenv(dotenv_path=dotenv_path):
    raise FileNotFoundError(f".env file not found at {dotenv_path}")

class APIKeys:
    GOOGLE_API_KEY = os.getenv('GOOGLE_API_KEY')
    GOOGLE_SEARCH_ENGINE_ID = os.getenv('GOOGLE_SEARCH_ENGINE_ID')
    HUNTER_API_KEY = os.getenv('HUNTER_API_KEY')
    WAPPALYZER_API_KEY = os.getenv('WAPPALYZER_API_KEY')
    BUILTWITH_API_KEY = os.getenv('BUILTWITH_API_KEY')
    
    @staticmethod
    def _validate_key(key: str, value: str, required: bool = True) -> bool:
        if required and not value:
            raise ValueError(f"Missing required API key: {key}")
        if not value:
            print(f"Warning: Optional API key not set: {key}")
            return False
        return True

    @classmethod
    def validate_required_keys(cls):
        """Validate all API keys with appropriate logging"""
        all_valid = True
        
        # Required keys
        cls._validate_key('GOOGLE_API_KEY', cls.GOOGLE_API_KEY, required=True)
        cls._validate_key('GOOGLE_SEARCH_ENGINE_ID', cls.GOOGLE_SEARCH_ENGINE_ID, required=True)
        
        # Optional keys
        if cls._validate_key('HUNTER_API_KEY', cls.HUNTER_API_KEY, required=False):
            print("✓ Hunter API key configured")
        
        if cls._validate_key('WAPPALYZER_API_KEY', cls.WAPPALYZER_API_KEY, required=False):
            print("✓ Wappalyzer API key configured")
            
        if cls._validate_key('BUILTWITH_API_KEY', cls.BUILTWITH_API_KEY, required=False):
            print("✓ BuiltWith API key configured")
            
        return all_valid
