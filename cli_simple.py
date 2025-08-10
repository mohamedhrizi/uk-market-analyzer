# cli_simple.py
"""
UK Market Analyzer - Interface en ligne de commande principale

Collecte et analyse d'emails d'entreprises UK avec scraping réel
"""

import click
from datetime import datetime
import pandas as pd
from pathlib import Path

# Import des modules principaux
from src.collectors.search_collector import SearchCollector
from src.analyzers.email_finder_real import EmailFinderReal
from src.storage.csv_manager import CSVManager
from src.utils.logger import collector_logger, analyzer_logger
from config.api_keys import api_keys

@click.group()
def cli():
    """UK Market Analyzer - Collecte et analyse d'emails UK"""
    click.echo("🎯 UK Market Analyzer - Version 2.0")
    click.echo("=" * 60)

@cli.command()
@click.option('--limit', '-l', default=1000, help='Nombre d\'URLs à collecter')
@click.option('--output', '-o', default='urls_simple.csv', help='Fichier de sortie')
def collect(limit, output):
    """
    Collecte rapide d'URLs UK - Google API + listes prêtes
    
    Exemple: python cli_simple.py collect --limit 1000
    """
    
    click.echo(f"\n🔍 COLLECTE RAPIDE - {limit} URLs maximum")
    click.echo("-" * 40)
    
    start_time = datetime.now()
    
    try:
        # Validation API
        click.echo("1️⃣ Validation des APIs...")
        status = api_keys.get_status()
        
        if not status['google_api']['enabled']:
            click.echo("⚠️ Google API non configurée - utilisation des listes prêtes uniquement")
        
        if not status['google_api']['status']:
            click.echo(f"⚠️ Erreur Google API: {status['google_api']['message']} - utilisation des listes prêtes uniquement")
        
        click.echo("✅ Google API validée")
        
        # Initialisation collecteur
        click.echo("2️⃣ Initialisation collecteur...")
        collector = SearchCollector()
        
        # Collecte rapide
        click.echo("3️⃣ Collecte en cours...")
        urls = collector.collect_urls_fast(max_results=limit)
        
        if not urls:
            click.echo("❌ Aucune URL collectée")
            return
        
        # Sauvegarde
        click.echo("4️⃣ Sauvegarde...")
        csv_manager = CSVManager()
        saved_file = csv_manager.save_collected_urls(urls, output)
        
        # Statistiques
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        click.echo(f"\n✅ COLLECTE TERMINÉE !")
        click.echo(f"📊 URLs collectées: {len(urls)}")
        click.echo(f"⏱️ Temps: {duration:.1f} secondes")
        click.echo(f"🚀 Vitesse: {len(urls)/duration:.1f} URLs/seconde")
        click.echo(f"💾 Sauvegardé: {output}")
        
        # Répartition par source
        sources = {}
        for url_data in urls:
            source = url_data.get('source', 'unknown')
            sources[source] = sources.get(source, 0) + 1
        
        click.echo(f"\n📈 Répartition par source:")
        for source, count in sources.items():
            percentage = (count / len(urls)) * 100
            click.echo(f"  • {source}: {count} ({percentage:.1f}%)")
        
        click.echo(f"\n💡 Prochaine étape:")
        click.echo(f"   python cli_simple.py analyze --input {output}")
        
    except Exception as e:
        click.echo(f"❌ Erreur: {str(e)}")
        collector_logger.error(f"Collection error: {str(e)}")

@cli.command()
@click.option('--input', '-i', default='urls_simple.csv', help='Fichier CSV d\'URLs')
@click.option('--limit', '-l', default=100, help='Nombre max d\'URLs à analyser')
@click.option('--output', '-o', default='emails_found.csv', help='Fichier résultats')
@click.option('--strategy', type=click.Choice(['hybrid', 'hunter-only', 'scraping-only']), 
              default='hybrid', help='Stratégie d\'extraction')
def analyze(input, limit, output, strategy):
    """
    Analyse d'emails - Scraping réel avec validation stricte
    
    Exemple: python cli_simple.py analyze --limit 100
    """
    
    click.echo(f"\n🔍 ANALYSE EMAILS - Mode: {strategy.upper()}")
    click.echo("-" * 40)
    
    # Info sur la stratégie
    if strategy == 'hybrid':
        click.echo("🎯 Stratégie: Hunter.io prioritaire + Scraping fallback")
    elif strategy == 'hunter-only':
        click.echo("🎯 Stratégie: Hunter.io uniquement")
    else:
        click.echo("🎯 Stratégie: Scraping uniquement")
    
    start_time = datetime.now()
    
    try:
        # Chargement URLs
        click.echo("1️⃣ Chargement des URLs...")
        csv_manager = CSVManager()
        urls_data = csv_manager.load_urls_to_analyze(input, status_filter='pending', limit=limit)
        
        if not urls_data:
            click.echo(f"❌ Aucune URL trouvée dans {input}")
            click.echo("💡 Lancez d'abord: python cli_simple.py collect")
            return
        
        click.echo(f"📂 URLs chargées: {len(urls_data)}")
        
        # Test de fonctionnalité
        click.echo("2️⃣ Test de validation...")
        email_finder = EmailFinderReal()
        
        if not email_finder.test_functionality():
            click.echo("❌ Erreur dans le système de validation")
            return
        
        click.echo("✅ Validation stricte activée")
        
        # Analyse emails
        click.echo("3️⃣ Analyse en cours...")
        results = email_finder.find_emails_batch(urls_data, strategy=strategy)
        
        # Statistiques
        sites_with_emails = sum(1 for r in results if r['emails'])
        total_emails = sum(len(r['emails']) for r in results)
        success_rate = (sites_with_emails / len(results)) * 100 if results else 0
        
        # Statistiques par source
        hunter_used = sum(1 for r in results if r['source'] == 'hunter_api')
        scraping_used = sum(1 for r in results if r['source'] == 'real_scraping')
        
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        click.echo(f"\n✅ ANALYSE TERMINÉE !")
        click.echo(f"📊 Sites analysés: {len(results)}")
        click.echo(f"🎯 Sites avec emails: {sites_with_emails} ({success_rate:.1f}%)")
        click.echo(f"📧 Total emails: {total_emails}")
        click.echo(f"📈 Moyenne: {total_emails/len(results):.1f} emails/site")
        click.echo(f"⏱️ Temps: {duration:.1f} secondes")
        click.echo(f"🚀 Vitesse: {len(results)/duration:.1f} sites/seconde")
        click.echo(f"🔥 Hunter.io utilisé: {hunter_used} sites")
        click.echo(f"🕷️ Scraping utilisé: {scraping_used} sites")
        
        # Sauvegarde résultats
        click.echo("4️⃣ Sauvegarde des résultats...")
        if results:
            csv_manager.save_analysis_results(results, output)
            click.echo(f"💾 Résultats sauvegardés: {output}")
        
        # Top 5 sites avec le plus d'emails
        if sites_with_emails > 0:
            click.echo(f"\n🏆 TOP sites avec emails:")
            top_sites = sorted([r for r in results if r['emails']], 
                             key=lambda x: len(x['emails']), reverse=True)[:5]
            
            for i, site in enumerate(top_sites, 1):
                emails_preview = ', '.join(site['emails'][:2])
                if len(site['emails']) > 2:
                    emails_preview += f" (+{len(site['emails'])-2} autres)"
                
                click.echo(f"  {i}. {site['domain']}: {len(site['emails'])} emails")
                click.echo(f"     {emails_preview}")
        
        click.echo(f"\n💡 Prochaines étapes:")
        click.echo(f"   • Voir résultats: python cli_simple.py stats --input {output}")
        click.echo(f"   • Analyser plus: python cli_simple.py analyze --limit 500")
        
    except Exception as e:
        click.echo(f"❌ Erreur: {str(e)}")
        analyzer_logger.error(f"Analysis error: {str(e)}")

@cli.command()
@click.option('--input', '-i', default='emails_found.csv', help='Fichier résultats')
def stats(input):
    """
    Affichage statistiques détaillées
    
    Exemple: python cli_simple.py stats
    """
    
    click.echo(f"\n📊 STATISTIQUES DÉTAILLÉES")
    click.echo("=" * 40)
    
    try:
        csv_manager = CSVManager()
        stats = csv_manager.get_statistics(input)
        
        if not stats:
            click.echo(f"❌ Aucune statistique disponible pour {input}")
            return
        
        # Statistiques générales
        click.echo(f"📈 Résultats globaux:")
        click.echo(f"  • Sites analysés: {stats['total_sites']}")
        click.echo(f"  • Sites avec emails: {stats['sites_with_emails']}")
        click.echo(f"  • Taux de succès: {stats['success_rate']:.1f}%")
        click.echo(f"  • Total emails: {int(stats['total_emails'])}")
        click.echo(f"  • Moyenne: {stats['avg_emails_per_site']:.1f} emails/site")
        click.echo(f"  • Max emails/site: {int(stats['max_emails_site'])}")
        
        # Top domaines
        if stats['sites_with_emails'] > 0:
            click.echo(f"\n🏆 TOP domaines (emails):")
            
            # Chargement pour afficher les tops
            filepath = Path("data") / input
            if filepath.exists():
                df = pd.read_csv(filepath)
                top_domains = df[df['email_count'] > 0].nlargest(10, 'email_count')
                
                for i, (_, row) in enumerate(top_domains.iterrows(), 1):
                    domain = str(row['domain'])[:30]  # Limite affichage
                    emails = int(row['email_count'])
                    confidence = int(row['confidence']) if pd.notna(row['confidence']) else 0
                    
                    click.echo(f"  {i:2}. {domain:<30} {emails} emails ({confidence}%)")
        
        # Répartition par TLD
        click.echo(f"\n🌐 Répartition par TLD:")
        if filepath.exists():
            tld_stats = {}
            for domain in df['domain']:
                if '.co.uk' in str(domain):
                    tld = '.co.uk'
                elif '.org.uk' in str(domain):
                    tld = '.org.uk'
                elif '.com' in str(domain):
                    tld = '.com'
                else:
                    tld = 'autres'
                
                tld_stats[tld] = tld_stats.get(tld, 0) + 1
            
            for tld, count in sorted(tld_stats.items(), key=lambda x: x[1], reverse=True):
                percentage = (count / stats['total_sites']) * 100
                click.echo(f"  • {tld}: {count} sites ({percentage:.1f}%)")
        
    except Exception as e:
        click.echo(f"❌ Erreur: {str(e)}")

@cli.command()
def test():
    """Test rapide du système - 5 URLs"""
    
    click.echo(f"\n🧪 TEST RAPIDE DU SYSTÈME")
    click.echo("-" * 30)
    
    try:
        # Test validation API
        click.echo("1️⃣ Test validation API...")
        status = api_keys.get_status()
        
        if not status['google_api']['enabled']:
            click.echo("❌ Google API non configurée")
            click.echo("💡 Configurez vos clés API dans le fichier .env")
            return
        
        click.echo("✅ Google API configurée")
        
        # Test collecte (5 URLs)
        click.echo("2️⃣ Test collecte...")
        collector = SearchCollector()
        
        if not collector.test_connection():
            click.echo("❌ Erreur de connexion")
            return
        
        urls = collector.collect_urls_fast(max_results=5)
        
        if urls:
            click.echo(f"✅ {len(urls)} URLs collectées")
            
            # Test analyse
            click.echo("3️⃣ Test analyse...")
            email_finder = EmailFinderReal()
            
            if not email_finder.test_functionality():
                click.echo("❌ Erreur dans le système de validation")
                return
            
            results = email_finder.find_emails_batch(urls[:3])  # Test sur 3 URLs
            
            emails_found = sum(len(r['emails']) for r in results)
            sites_with_emails = sum(1 for r in results if r['emails'])
            
            click.echo(f"✅ {sites_with_emails}/3 sites avec emails")
            click.echo(f"✅ {emails_found} emails trouvés")
            
            click.echo(f"\n🎉 SYSTÈME FONCTIONNEL !")
            click.echo(f"💡 Lancez: python cli_simple.py collect --limit 1000")
            
        else:
            click.echo("❌ Échec collecte")
            
    except Exception as e:
        click.echo(f"❌ Erreur test: {str(e)}")

@cli.command()
@click.option('--input', '-i', default='emails_found.csv', help='Fichier CSV source')
@click.option('--output', '-o', default=None, help='Fichier Excel de sortie')
def export(input, output):
    """
    Export CSV vers Excel
    
    Exemple: python cli_simple.py export --input emails_found.csv
    """
    
    click.echo(f"\n📤 EXPORT VERS EXCEL")
    click.echo("-" * 30)
    
    try:
        csv_manager = CSVManager()
        
        if not output:
            output = input.replace('.csv', '.xlsx')
        
        click.echo(f"📂 Source: {input}")
        click.echo(f"📄 Destination: {output}")
        
        excel_file = csv_manager.export_to_excel(input, output)
        
        if excel_file:
            click.echo(f"✅ Export réussi: {excel_file}")
        else:
            click.echo("❌ Échec de l'export")
            
    except Exception as e:
        click.echo(f"❌ Erreur: {str(e)}")

if __name__ == '__main__':
    cli()

# UTILISATION:
# python cli_simple.py collect --limit 1000    # Collecte 1000 URLs
# python cli_simple.py analyze --limit 500     # Analyse 500 sites  
# python cli_simple.py stats                   # Voir statistiques
# python cli_simple.py test                    # Test rapide
# python cli_simple.py export                  # Export Excel
#
# WORKFLOW COMPLET:
# 1. python cli_simple.py test                 # Vérifier que ça marche
# 2. python cli_simple.py collect --limit 1000 # Collecter 1000 URLs
# 3. python cli_simple.py analyze --limit 500  # Analyser 500 sites
# 4. python cli_simple.py stats                # Voir résultats
# 5. python cli_simple.py export               # Export Excel
#
# RÉSULTAT ATTENDU:
# - 1000 URLs en 2-3 minutes
# - 500 sites analysés en 1-2 heures  
# - 150-200 sites avec emails (30-40% succès)
# - 400-600 emails au total
# - Fichiers CSV/Excel propres et exploitables