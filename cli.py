import click
from datetime import datetime
from src.collectors.search_collector import GoogleSearchCollector
from src.storage.csv_manager import CSVManager
from src.utils.logger import collector_logger

# Requêtes prédéfinies pour sites UK
UK_SEARCH_QUERIES = [
    "site:.co.uk business",
    "site:.co.uk company", 
    "site:.co.uk shop",
    "site:.co.uk services",
    "site:.org.uk",
    "inurl:.co.uk contact",
    "inurl:.co.uk about",
]

@click.group()
def cli():
    """UK Market Analyzer - Outil d'analyse de marché britannique"""
    click.echo("UK Market Analyzer - Jour 1")

@cli.command()
@click.option('--queries', '-q', multiple=True, 
              help='Requêtes de recherche personnalisées')
@click.option('--limit', '-l', default=500, 
              help='Nombre maximum d\'URLs à collecter')
@click.option('--output', '-o', default='urls_collected.csv',
              help='Fichier de sortie')
def collect(queries, limit, output):
    """Collecte d'URLs de sites britanniques via Google Search"""
    
    collector_logger.info("=" * 50)
    collector_logger.info("STARTING URL COLLECTION")
    collector_logger.info("=" * 50)
    
    try:
        search_queries = list(queries) if queries else UK_SEARCH_QUERIES
        
        click.echo(f"Collection with {len(search_queries)} queries (limit: {limit})")
        
        collector = GoogleSearchCollector()
        
        click.echo("Starting collection...")
        urls_data = collector.collect_urls(search_queries, max_results=limit)
        
        if not urls_data:
            click.echo("[ERROR] No URLs collected")
            return
        
        csv_manager = CSVManager()
        saved_file = csv_manager.save_collected_urls(urls_data, output)
        
        if saved_file:
            click.echo(f"[SUCCESS] {len(urls_data)} URLs saved to {output}")
            
            sources_stats = {}
            for url_data in urls_data:
                source = url_data.get('source', 'unknown')
                sources_stats[source] = sources_stats.get(source, 0) + 1
            
            click.echo("\nStatistics by source:")
            for source, count in sources_stats.items():
                click.echo(f"  - {source}: {count} URLs")
        else:
            click.echo("[ERROR] Failed to save data")
    
    except Exception as e:
        collector_logger.error(f"Collection error: {str(e)}")
        click.echo(f"[ERROR] {str(e)}")

@cli.command('collect-directory')
@click.option('--keyword', '-k', default='software company',
              help='Business keyword to search')
@click.option('--location', '-l', default='london',
              help='UK location to search in')
@click.option('--limit', default=20,
              help='Maximum results per keyword')
@click.option('--output', '-o', default='business_urls_collected.csv',
              help='Output CSV file')
def collect_directory(keyword, location, limit, output):
    """Collecte d'entreprises UK depuis annuaires (FreeIndex)"""
    
    collector_logger.info("=" * 50)
    collector_logger.info("STARTING DIRECTORY COLLECTION")
    collector_logger.info("=" * 50)
    
    try:
        from src.collectors.directory_collector import DirectoryCollector
        
        click.echo(f"Collecting '{keyword}' businesses in {location} (limit: {limit})")
        
        collector = DirectoryCollector()
        
        click.echo("Starting directory collection...")
        urls_data = collector.collect_from_freeindex(keyword, location, max_results=limit)
        
        if not urls_data:
            click.echo("[ERROR] No business URLs collected")
            return
        
        csv_manager = CSVManager()
        saved_file = csv_manager.save_collected_urls(urls_data, output)
        
        if saved_file:
            click.echo(f"[SUCCESS] {len(urls_data)} business URLs saved to {output}")
            
            click.echo(f"\nSample businesses found:")
            for i, url_data in enumerate(urls_data[:5]):
                click.echo(f"  {i+1}. {url_data['title']} - {url_data['url']}")
            
            if len(urls_data) > 5:
                click.echo(f"  ... and {len(urls_data) - 5} more")
        else:
            click.echo("[ERROR] Failed to save data")
    
    except Exception as e:
        collector_logger.error(f"Directory collection error: {str(e)}")
        click.echo(f"[ERROR] {str(e)}")

@cli.command()
@click.option('--input', '-i', default='urls_collected.csv',
              help='Fichier CSV d\'entrée')
def stats(input):
    """Affiche les statistiques des URLs collectées"""
    
    try:
        csv_manager = CSVManager()
        urls_data = csv_manager.load_urls_to_analyze(input, status_filter=None)
        
        if not urls_data:
            click.echo("[ERROR] No data found")
            return
        
        total_urls = len(urls_data)
        click.echo(f"\nSTATISTICS - {input}")
        click.echo("=" * 40)
        click.echo(f"Total URLs: {total_urls}")
        
        status_counts = {}
        for url_data in urls_data:
            status = url_data.get('status', 'unknown')
            status_counts[status] = status_counts.get(status, 0) + 1
        
        click.echo(f"\nBy status:")
        for status, count in status_counts.items():
            click.echo(f"  - {status}: {count} ({count/total_urls*100:.1f}%)")
        
        tld_counts = {}
        for url_data in urls_data:
            domain = url_data.get('domain', '')
            if '.co.uk' in domain:
                tld = '.co.uk'
            elif '.org.uk' in domain:
                tld = '.org.uk'
            elif '.gov.uk' in domain:
                tld = '.gov.uk'
            else:
                tld = 'autres'
            
            tld_counts[tld] = tld_counts.get(tld, 0) + 1
        
        click.echo(f"\nBy TLD:")
        for tld, count in tld_counts.items():
            click.echo(f"  - {tld}: {count} ({count/total_urls*100:.1f}%)")
    
    except Exception as e:
        click.echo(f"[ERROR] {str(e)}")

@cli.command()
def test():
    """Test des composants système"""
    
    click.echo("Testing components...")
    
    try:
        click.echo("1. Testing API keys...")
        from config.api_keys import APIKeys
        APIKeys.validate_required_keys()
        click.echo("   [OK] API keys configured")
        
        click.echo("2. Testing HTTP client...")
        from src.utils.http_client import http_client
        response = http_client.get("https://httpbin.org/get")
        if response and response.status_code == 200:
            click.echo("   [OK] HTTP client working")
        else:
            click.echo("   [ERROR] HTTP client issue")
        
        click.echo("3. Testing CSV Manager...")
        from src.storage.csv_manager import CSVManager
        csv_manager = CSVManager()
        click.echo("   [OK] CSV Manager initialized")
        
        click.echo("\n[SUCCESS] All tests passed!")
    
    except Exception as e:
        click.echo(f"[ERROR] Test failed: {str(e)}")

if __name__ == '__main__':
    cli()