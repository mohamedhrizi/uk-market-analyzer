import click
from src.collectors.search_collector import GoogleSearchCollector
from src.storage.csv_manager import CSVManager

@click.group()
def cli():
    click.echo("🇬🇧 UK Market Analyzer - Jour 1")

@cli.command()
def test():
    """Test configuration minimale"""
    try:
        from config.api_keys import APIKeys
        APIKeys.validate_required_keys()
        click.echo("✅ Clés API valides")

        from src.utils.http_client import http_client
        r = http_client.get("https://httpbin.org/get")
        assert r is not None and r.status_code == 200
        click.echo("✅ Client HTTP fonctionne")

        from src.storage.csv_manager import CSVManager
        csv = CSVManager()
        click.echo("✅ CSV Manager prêt")
    except Exception as e:
        click.echo(f"❌ Test échoué: {e}")

if __name__ == '__main__':
    cli()
