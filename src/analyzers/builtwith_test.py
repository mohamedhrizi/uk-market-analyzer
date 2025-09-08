import requests
import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from config.api_keys import APIKeys
from src.utils.logger import collector_logger

def test_builtwith_connection():
    """Test the BuiltWith API connection with a sample request"""
    try:
        # Initialize API key
        APIKeys.validate_required_keys()
        api_key = APIKeys.BUILTWITH_API_KEY
        
        # Test URL
        test_url = "bbc.co.uk"
        
        # Make API request
        response = requests.get(
            f"https://api.builtwith.com/v1/api.json",
            params={
                "KEY": api_key,
                "LOOKUP": test_url
            }
        )
        
        if response.status_code == 200:
            data = response.json()
            collector_logger.info("BuiltWith API connection successful!")
            collector_logger.info(f"Sample data received for {test_url}")
            return True
        else:
            collector_logger.error(f"BuiltWith API error: {response.status_code}")
            collector_logger.error(f"Response: {response.text}")
            return False
            
    except Exception as e:
        collector_logger.error(f"Error testing BuiltWith API: {str(e)}")
        return False

if __name__ == "__main__":
    test_builtwith_connection()
