# test_directory.py
from uk_market_analyzer.src.collectors.directory_collector import DirectoryCollector

def test_basic():
    collector = DirectoryCollector()
    print("DirectoryCollector créé avec succès!")
    
    # Test basic
    urls = collector.collect_from_yell("restaurant", "london", max_pages=1)
    print(f"URLs collectées: {len(urls)}")

if __name__ == '__main__':
    test_basic()