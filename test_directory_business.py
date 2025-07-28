# test_directory_business.py
from src.collectors.directory_collector import DirectoryCollector

def test_business_collection():
    """Test collecte d'entreprises UK"""
    
    collector = DirectoryCollector()
    
    # Test avec mots-clés business
    business_keywords = [
        "software company",
        "marketing agency", 
        "consulting firm",
        "tech startup"
    ]
    
    all_results = []
    
    for keyword in business_keywords:
        print(f"\n=== Testing: {keyword} ===")
        
        urls = collector.collect_from_freeindex(
            keyword=keyword, 
            location="london", 
            max_results=5  # Petit test d'abord
        )
        
        print(f"Found {len(urls)} business URLs for '{keyword}'")
        
        for url_data in urls:
            print(f"  - {url_data['title']}: {url_data['url']}")
        
        all_results.extend(urls)
    
    print(f"\n=== TOTAL RESULTS ===")
    print(f"Total business URLs collected: {len(all_results)}")
    
    return all_results

if __name__ == '__main__':
    test_business_collection()