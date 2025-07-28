# test_directory.py
from src.collectors.directory_collector import DirectoryCollector

def test_simple():
    print("Testing DirectoryCollector...")
    
    try:
        collector = DirectoryCollector()
        print("✅ DirectoryCollector created")
        
        # Fix: utiliser collect_from_freeindex (pas collect_from_yell)
        urls = collector.collect_from_freeindex("software company", "london", max_results=3)
        
        print(f"✅ Found {len(urls)} URLs")
        
        for i, url_data in enumerate(urls):
            print(f"  {i+1}. {url_data['title']} - {url_data['url']}")
        
        return len(urls) > 0
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == '__main__':
    success = test_simple()
    print("🎉 SUCCESS!" if success else "💥 FAILED!")