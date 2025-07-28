import requests
from uk_market_analyzer.config.api_keys import APIKeys

def test_google_api():
    APIKeys.validate_required_keys()
    
    api_key = APIKeys.GOOGLE_API_KEY
    search_engine_id = APIKeys.GOOGLE_SEARCH_ENGINE_ID
    
    # Test avec requête simple
    url = "https://www.googleapis.com/customsearch/v1"
    params = {
        'key': api_key,
        'cx': search_engine_id,
        'q': 'site:.co.uk restaurant',  # Test simple
        'num': 5
    }
    
    print("Testing Google Custom Search API...")
    print(f"Query: {params['q']}")
    
    try:
        response = requests.get(url, params=params, timeout=10)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Response keys: {list(data.keys())}")
            
            if 'items' in data:
                print(f"SUCCESS: Found {len(data['items'])} results")
                for i, item in enumerate(data['items'][:3]):
                    print(f"  {i+1}. {item['title']} - {item['link']}")
            else:
                print("NO ITEMS found - This means your CSE config needs 'Search entire web'")
                if 'searchInformation' in data:
                    print(f"Search info: {data['searchInformation']}")
        else:
            print(f"ERROR {response.status_code}: {response.text}")
            
    except Exception as e:
        print(f"Exception: {e}")

if __name__ == '__main__':
    test_google_api()