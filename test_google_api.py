import requests
import json
from config.api_keys import APIKeys

def test_google_api():
    api_key = APIKeys.GOOGLE_API_KEY
    cx = APIKeys.GOOGLE_SEARCH_ENGINE_ID
    
    query = "site:.co.uk business"
    url = "https://www.googleapis.com/customsearch/v1"
    
    params = {
        'key': api_key,
        'cx': cx,
        'q': query,
        'start': 1
    }
    
    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()
        
        if 'items' in data:
            print(f"✅ API working! Found {len(data['items'])} results")
            print("\nExample results:")
            for item in data['items'][:3]:
                print(f"- {item['link']}")
        else:
            print("❌ No results found in API response")
            print("\nAPI Response:")
            print(json.dumps(data, indent=2))
            
    except Exception as e:
        print(f"❌ API Error: {str(e)}")
        
if __name__ == '__main__':
    test_google_api()
