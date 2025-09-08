import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.analyzers.tech_detector import TechDetector

def main():
    """Test technology detection on known websites"""
    
    # Initialize detector
    detector = TechDetector()
    
    # Test domains
    test_cases = [
        {
            'domain': 'wordpress.com',
            'expect': ['WordPress', 'PHP']
        },
        {
            'domain': 'shopify.com',
            'expect': ['Shopify']
        },
        {
            'domain': 'github.com',
            'expect': ['React', 'GitHub']
        },
        {
            'domain': 'wix.com',
            'expect': ['Wix']
        },
        {
            'domain': 'squarespace.com',
            'expect': ['Squarespace']
        }
    ]
    
    results = {'passed': 0, 'failed': 0}
    
    print("\n🔧 TESTING TECHNOLOGY DETECTION")
    print("=" * 50)
    
    for test in test_cases:
        domain = test['domain']
        expected = test['expect']
        print(f"\n📊 Testing {domain}...")
        
        try:
            result = detector.analyze_domain(domain)
            if result:
                # Extract all technology names
                found_techs = set()
                for tech_list in result['technologies'].values():
                    found_techs.update(t['name'] for t in tech_list)
                
                # Check for expected technologies
                found_expected = [tech for tech in expected if tech in found_techs]
                
                if found_expected:
                    print(f"✅ Found expected technologies: {', '.join(found_expected)}")
                    if len(found_expected) == len(expected):
                        results['passed'] += 1
                    else:
                        results['failed'] += 1
                        missing = set(expected) - set(found_expected)
                        print(f"❌ Missing technologies: {', '.join(missing)}")
                else:
                    results['failed'] += 1
                    print(f"❌ No expected technologies found")
                
                # Show all detected technologies
                print("\nAll detected technologies:")
                for category, techs in result['technologies'].items():
                    if techs:
                        print(f"  {category}:")
                        for tech in techs:
                            print(f"    - {tech['name']} {tech.get('version', '')}")
            
            else:
                results['failed'] += 1
                print("❌ No technology data received")
                
        except Exception as e:
            results['failed'] += 1
            print(f"❌ Error: {str(e)}")
    
    # Print summary
    print("\n📈 TEST SUMMARY")
    print("=" * 50)
    print(f"Total tests: {len(test_cases)}")
    print(f"Passed: {results['passed']}")
    print(f"Failed: {results['failed']}")
    
    if results['passed'] == len(test_cases):
        print("\n✨ All tests passed!")
    else:
        print(f"\n⚠️ Some tests failed ({results['failed']} failures)")
    
    # Suggestions
    print("\n💡 Try these commands:")
    print("  python cli.py analyze --mode tech-only --limit 10")
    print("  python cli.py analyze --mode all --limit 10")
    print("  python cli.py tech-test --urls your-site.com")
    
if __name__ == "__main__":
    main()