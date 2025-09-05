import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class APIKeys:
    """Manage API keys and credentials"""

    # Google Search API
    GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
    GOOGLE_SEARCH_ENGINE_ID = os.getenv("GOOGLE_SEARCH_ENGINE_ID")
    
    # Email & Tech Detection APIs
    HUNTER_API_KEY = os.getenv("HUNTER_API_KEY")
    BUILTWITH_API_KEY = os.getenv("BUILTWITH_API_KEY")
    WAPPALYZER_API_KEY = os.getenv("WAPPALYZER_API_KEY")

    @classmethod
    def validate_required_keys(cls):
        """Validate that all required API keys are set"""
        missing_keys = []
        
        # Required keys
        if not cls.HUNTER_API_KEY:
            missing_keys.append("HUNTER_API_KEY")
        if not cls.BUILTWITH_API_KEY:
            missing_keys.append("BUILTWITH_API_KEY")
            
        # Optional keys (for search only)
        if not cls.GOOGLE_API_KEY:
            print("⚠️ [WARNING] GOOGLE_API_KEY not set - Google Search will be unavailable")
        if not cls.GOOGLE_SEARCH_ENGINE_ID:
            print("⚠️ [WARNING] GOOGLE_SEARCH_ENGINE_ID not set - Google Search will be unavailable")
            
        if missing_keys:
            raise ValueError(f"Missing required API keys: {', '.join(missing_keys)}")
        
        return True

    @classmethod
    def get_key(cls, key_name):
        """Get a specific API key by name"""
        return getattr(cls, key_name, None)
