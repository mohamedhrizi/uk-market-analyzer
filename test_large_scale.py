#!/usr/bin/env python3
"""
Test grande échelle - 100 sites UK avec Hunter.io + scraping
"""

import time
from datetime import datetime
from src.collectors.search_collector import SearchCollector
from src.analyzers.email_finder_real import EmailFinderReal
from src.storage.csv_manager import CSVManager

def test_large_scale():
    """Test sur 100 sites UK réels"""
    
    print("🚀 TEST GRANDE ÉCHELLE - 100 SITES UK")
    print("=" * 50)
    
    start_time = datetime.now()
    
    # 1. Collecte 100 URLs
    print("1️⃣ Collecte 100 URLs...")
    collector = SearchCollector()
    urls = collector.collect_urls_fast(max_results=100)
    print(f"✅ {len(urls)} URLs collectées")
    
    # 2. Analyse avec Hunter.io + scraping
    print("\n2️⃣ Analyse hybride Hunter.io + Scraping...")
    finder = EmailFinderReal()
    
    # Test sur premiers 20 sites pour validation
    test_batch = urls[:20]
    results = finder.find_emails_batch(test_batch, strategy='hybrid')
    
    # Statistiques
    sites_with_emails = sum(1 for r in results if r['emails'])
    total_emails = sum(len(r['emails']) for r in results)
    hunter_used = sum(1 for r in results if r['source'] == 'hunter_api')
    scraping_used = sum(1 for r in results if r['source'] == 'real_scraping')
    
    end_time = datetime.now()
    duration = (end_time - start_time).total_seconds()
    
    print(f"\n📊 RÉSULTATS TEST GRANDE ÉCHELLE:")
    print(f"⏱️ Durée: {duration:.1f} secondes")
    print(f"🎯 Taux de succès: {sites_with_emails}/{len(test_batch)} ({sites_with_emails/len(test_batch)*100:.1f}%)")
    print(f"📧 Total emails: {total_emails}")
    print(f"🔥 Hunter.io utilisé: {hunter_used} sites")
    print(f"🕷️ Scraping utilisé: {scraping_used} sites")
    print(f"⚡ Vitesse: {len(test_batch)/duration:.1f} sites/seconde")
    
    # Projection
    if sites_with_emails > 0:
        projection_1000 = (sites_with_emails / len(test_batch)) * 1000
        projection_emails = (total_emails / len(test_batch)) * 1000
        
        print(f"\n🎯 PROJECTION 1000 SITES:")
        print(f"📈 Sites avec emails: ~{projection_1000:.0f}")
        print(f"📧 Total emails: ~{projection_emails:.0f}")
    
    # Sauvegarde résultats
    csv_manager = CSVManager()
    
    # Préparation données
    csv_data = []
    for result in results:
        emails_str = ';'.join(result['emails']) if result['emails'] else ''
        csv_data.append({
            'domain': result['domain'],
            'url': result['url'],
            'emails': emails_str,
            'email_count': result['email_count'],
            'source': result['source'],
            'confidence': result['confidence'],
            'analyzed_date': result['processed_at']
        })
    
    # Sauvegarde
    import pandas as pd
    df = pd.DataFrame(csv_data)
    output_file = f"data/large_scale_test_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    df.to_csv(output_file, index=False)
    
    print(f"\n💾 Résultats sauvegardés: {output_file}")
    
    return results

if __name__ == '__main__':
    test_large_scale()
