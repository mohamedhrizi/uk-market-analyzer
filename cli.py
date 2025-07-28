import click
from datetime import datetime
from src.collectors.search_collector import GoogleSearchCollector
from src.collectors.directory_collector import DirectoryCollector
from src.storage.csv_manager import CSVManager
from src.utils.logger import collector_logger
from config.api_keys import APIKeys

@click.group()
def cli():
    """UK Market Analyzer - Focus Commercial avec Threading"""
    click.echo("UK Market Analyzer - Focus Commercial")
    click.echo("=" * 50)

@cli.command()
@click.option('--source', '-s', 
              type=click.Choice(['google', 'directories', 'all']), 
              default='all',
              help='Source de collecte: google, directories, ou all')
@click.option('--queries', '-q', multiple=True, 
              help='Requêtes de recherche personnalisées (Google uniquement)')
@click.option('--limit', '-l', default=500, 
              help='Nombre maximum d\'URLs à collecter')
@click.option('--output', '-o', default='urls_collected.csv',
              help='Fichier de sortie')
def collect(source, queries, limit, output):
    """
    Collecte d'URLs de sites commerciaux britanniques
    
    Sources disponibles:
    - google: Google Custom Search API
    - directories: Multiple annuaires B2B UK avec threading
    - all: Google + Annuaires (recommandé)
    
    Exemples:
        python cli.py collect --source google --limit 500
        python cli.py collect --source directories --limit 300
        python cli.py collect --source all --limit 1000
    """
    
    collector_logger.info("=" * 60)
    collector_logger.info(f"STARTING URL COLLECTION - SOURCE: {source.upper()}")
    collector_logger.info("=" * 60)
    
    all_urls = []
    start_time = datetime.now()
    
    try:
        if source in ['google', 'all']:
            click.echo("🔍 Collecting from Google Search...")
            
            google_collector = GoogleSearchCollector()
            
            if queries:
                search_queries = list(queries)
                click.echo(f"Using {len(search_queries)} custom queries")
            else:
                search_queries = [
                    "site:.co.uk business",
                    "site:.co.uk company", 
                    "site:.co.uk services",
                    "site:.co.uk shop",
                    "site:.org.uk business",
                    "inurl:.co.uk contact",
                    "inurl:.co.uk about"
                ]
                click.echo(f"Using {len(search_queries)} predefined commercial queries")
            
            google_limit = limit if source == 'google' else limit // 2
            google_urls = google_collector.collect_urls(search_queries, max_results=google_limit)
            
            if google_urls:
                all_urls.extend(google_urls)
                click.echo(f"✅ Google Search: {len(google_urls)} URLs collected")
            else:
                click.echo("⚠️ Google Search: No URLs collected")
        
        if source in ['directories', 'all']:
            click.echo("\n📁 Collecting from Multiple B2B Directories (Threading)...")
            
            directory_collector = DirectoryCollector()
            
            directory_limit = limit if source == 'directories' else limit // 2
            directory_urls = directory_collector.collect_from_directories(max_results=directory_limit)
            
            if directory_urls:
                all_urls.extend(directory_urls)
                click.echo(f"✅ B2B Directories: {len(directory_urls)} URLs collected")
                
                # Affichage stats threading
                stats = directory_collector.get_collection_stats()
                click.echo(f"   📊 Threading stats: {stats['unique_domains']} unique domains from {stats['sources_used']} sources")
            else:
                click.echo("⚠️ B2B Directories: No URLs collected")
        
        # Déduplication finale entre sources
        if len(all_urls) > 0:
            seen_domains = set()
            unique_urls = []
            
            for url_data in all_urls:
                domain = url_data['domain'].lower()
                if domain not in seen_domains:
                    seen_domains.add(domain)
                    unique_urls.append(url_data)
            
            duplicates_removed = len(all_urls) - len(unique_urls)
            if duplicates_removed > 0:
                click.echo(f"🔄 Removed {duplicates_removed} duplicate domains")
            
            all_urls = unique_urls
        
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        if not all_urls:
            click.echo("\n❌ [ERROR] No URLs collected from any source")
            return
        
        # Sauvegarde CSV
        csv_manager = CSVManager()
        saved_file = csv_manager.save_collected_urls(all_urls, output)
        
        if saved_file:
            click.echo(f"\n🎉 [SUCCESS] {len(all_urls)} URLs saved to {output}")
            click.echo(f"⏱️ Collection completed in {duration:.1f} seconds")
            click.echo(f"🚀 Rate: {len(all_urls)/duration:.1f} URLs/second")
            
            # Statistiques détaillées par source
            source_stats = {}
            tld_stats = {}
            
            for url_data in all_urls:
                source = url_data.get('source', 'unknown')
                source_stats[source] = source_stats.get(source, 0) + 1
                
                domain = url_data.get('domain', '')
                if '.co.uk' in domain:
                    tld = '.co.uk'
                elif '.org.uk' in domain:
                    tld = '.org.uk'
                else:
                    tld = 'other'
                
                tld_stats[tld] = tld_stats.get(tld, 0) + 1
            
            click.echo(f"\n📊 Statistics by source:")
            for source, count in source_stats.items():
                percentage = (count / len(all_urls)) * 100
                click.echo(f"  • {source}: {count} URLs ({percentage:.1f}%)")
            
            click.echo(f"\n🌐 Statistics by TLD:")
            for tld, count in tld_stats.items():
                percentage = (count / len(all_urls)) * 100
                click.echo(f"  • {tld}: {count} URLs ({percentage:.1f}%)")
                
        else:
            click.echo("\n❌ [ERROR] Failed to save collection data")
    
    except Exception as e:
        collector_logger.error(f"Collection error: {str(e)}")
        click.echo(f"\n❌ [ERROR] {str(e)}")

@cli.command()
@click.option('--limit', '-l', default=20,
              help='Nombre d\'URLs de test')
def test_approved(limit):
    """
    Test de l'approche threading multi-annuaires
    
    Teste la collecte depuis plusieurs annuaires B2B en parallèle
    
    Exemples:
        python cli.py test-approved --limit 10
        python cli.py test-approved -l 30
    """
    
    click.echo(f"🧪 Testing Threading Multi-Directories Collection")
    click.echo("-" * 50)
    
    try:
        directory_collector = DirectoryCollector()
        
        # Test de performance avec timing
        click.echo("🚀 Starting threading performance test...")
        performance_results = directory_collector.test_threading_performance(max_results=limit)
        
        if performance_results['urls']:
            click.echo(f"\n✅ Threading test successful!")
            click.echo(f"📊 Performance metrics:")
            click.echo(f"  • URLs collected: {performance_results['urls_count']}")
            click.echo(f"  • Duration: {performance_results['duration']:.1f} seconds")
            click.echo(f"  • Rate: {performance_results['rate']:.1f} URLs/second")
            
            click.echo(f"\n📋 Sample results from threading:")
            for i, url_data in enumerate(performance_results['urls'][:5], 1):
                domain = url_data.get('domain', 'Unknown')
                title = url_data.get('title', 'No title')[:50]
                
                click.echo(f"\n  {i}. {domain}")
                click.echo(f"     📝 {title}...")
                click.echo(f"     🔗 {url_data.get('url', '')}")
            
            if len(performance_results['urls']) > 5:
                click.echo(f"\n     ... and {len(performance_results['urls']) - 5} more URLs")
            
            click.echo(f"\n🎉 Threading approach is working correctly!")
            click.echo(f"💡 You can now use: python cli.py collect --source directories")
            
        else:
            click.echo(f"❌ Threading test failed: No URLs collected")
    
    except Exception as e:
        click.echo(f"❌ Test error: {str(e)}")
        collector_logger.error(f"Threading test error: {str(e)}")

@cli.command()
@click.option('--input', '-i', default='urls_collected.csv',
              help='Fichier CSV d\'entrée')
@click.option('--detailed', is_flag=True,
              help='Affichage détaillé avec exemples')
def stats(input, detailed):
    """
    Affiche les statistiques des URLs collectées
    """
    
    try:
        csv_manager = CSVManager()
        urls_data = csv_manager.load_urls_to_analyze(input, status_filter=None)
        
        if not urls_data:
            click.echo("❌ [ERROR] No data found or file doesn't exist")
            return
        
        total_urls = len(urls_data)
        
        # Statistiques générales
        click.echo(f"\n📊 STATISTICS REPORT - {input}")
        click.echo("=" * 50)
        click.echo(f"📈 Total URLs: {total_urls}")
        
        # Calcul domaines uniques
        unique_domains = len(set(url_data.get('domain', '') for url_data in urls_data))
        click.echo(f"🏢 Unique domains: {unique_domains}")
        
        # Statistiques par statut
        status_counts = {}
        for url_data in urls_data:
            status = url_data.get('status', 'unknown')
            status_counts[status] = status_counts.get(status, 0) + 1
        
        if status_counts:
            click.echo(f"\n📋 By status:")
            for status, count in status_counts.items():
                percentage = (count / total_urls) * 100
                click.echo(f"  • {status}: {count} ({percentage:.1f}%)")
        
        # Statistiques par TLD
        tld_counts = {}
        for url_data in urls_data:
            domain = url_data.get('domain', '')
            if '.co.uk' in domain:
                tld = '.co.uk'
            elif '.org.uk' in domain:
                tld = '.org.uk'
            else:
                tld = 'autres'
            
            tld_counts[tld] = tld_counts.get(tld, 0) + 1
        
        if tld_counts:
            click.echo(f"\n🌐 By TLD:")
            for tld, count in tld_counts.items():
                percentage = (count / total_urls) * 100
                click.echo(f"  • {tld}: {count} ({percentage:.1f}%)")
        
        # Statistiques par source
        source_counts = {}
        for url_data in urls_data:
            source = url_data.get('source', 'unknown')
            source_counts[source] = source_counts.get(source, 0) + 1
        
        if source_counts:
            click.echo(f"\n🔍 By source:")
            for source, count in source_counts.items():
                percentage = (count / total_urls) * 100
                click.echo(f"  • {source}: {count} ({percentage:.1f}%)")
        
        # Détails supplémentaires si demandés
        if detailed:
            click.echo(f"\n🔍 DETAILED INFO:")
            
            click.echo(f"\n📝 Sample URLs by source:")
            source_samples = {}
            
            for url_data in urls_data[:20]:
                source = url_data.get('source', 'unknown')
                domain = url_data.get('domain', '')
                title = url_data.get('title', '')[:40] + '...' if len(url_data.get('title', '')) > 40 else url_data.get('title', '')
                
                if source not in source_samples:
                    source_samples[source] = f"{domain} - {title}"
            
            for source, sample in source_samples.items():
                click.echo(f"  • {source}: {sample}")
    
    except Exception as e:
        click.echo(f"❌ [ERROR] {str(e)}")

@cli.command()
def test():
    """
    Test des composants système
    """
    
    click.echo("🧪 Testing system components...")
    click.echo("-" * 40)
    
    all_tests_passed = True
    
    try:
        # Test 1: Configuration API Keys
        click.echo("1️⃣ Testing API keys configuration...")
        APIKeys.validate_required_keys()
        click.echo("   ✅ [OK] API keys configured")
        
    except Exception as e:
        click.echo(f"   ❌ [ERROR] API keys issue: {str(e)}")
        all_tests_passed = False
    
    try:
        # Test 2: Client HTTP
        click.echo("2️⃣ Testing HTTP client...")
        from src.utils.http_client import http_client
        response = http_client.get("https://httpbin.org/get")
        if response and response.status_code == 200:
            click.echo("   ✅ [OK] HTTP client working")
        else:
            click.echo("   ❌ [ERROR] HTTP client issue")
            all_tests_passed = False
    except Exception as e:
        click.echo(f"   ❌ [ERROR] HTTP client error: {str(e)}")
        all_tests_passed = False
    
    try:
        # Test 3: CSV Manager
        click.echo("3️⃣ Testing CSV Manager...")
        csv_manager = CSVManager()
        click.echo("   ✅ [OK] CSV Manager initialized")
        
    except Exception as e:
        click.echo(f"   ❌ [ERROR] CSV Manager error: {str(e)}")
        all_tests_passed = False
    
    try:
        # Test 4: Google Search Collector
        click.echo("4️⃣ Testing Google Search Collector...")
        google_collector = GoogleSearchCollector()
        click.echo("   ✅ [OK] Google Search Collector initialized")
        
    except Exception as e:
        click.echo(f"   ❌ [ERROR] Google Search Collector error: {str(e)}")
        all_tests_passed = False
    
    try:
        # Test 5: Threading Directory Collector
        click.echo("5️⃣ Testing Threading Directory Collector...")
        directory_collector = DirectoryCollector()
        click.echo("   ✅ [OK] Threading Directory Collector initialized")
        
    except Exception as e:
        click.echo(f"   ❌ [ERROR] Directory Collector error: {str(e)}")
        all_tests_passed = False
    
    # Résultat final
    click.echo("-" * 40)
    if all_tests_passed:
        click.echo("🎉 [SUCCESS] All system tests passed!")
        click.echo("\n💡 You can now run:")
        click.echo("  • python cli.py test-approved --limit 20")
        click.echo("  • python cli.py collect --source directories --limit 100")
        click.echo("  • python cli.py collect --source all --limit 200")
    else:
        click.echo("❌ [ERROR] Some tests failed. Check configuration.")

if __name__ == '__main__':
    cli()