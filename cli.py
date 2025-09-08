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
              help='Collection source: google, directories, or all')
@click.option('--mode', '-m',
              type=click.Choice(['emails', 'tech-only', 'all']),
              default='emails',
              help='Analysis mode: emails, tech-only, or all')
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
@click.option('--input', '-i', default='urls_collected.csv', help='Fichier CSV d\'entrée')
@click.option('--output', '-o', default='sites_analyzed.csv', help='Fichier CSV de sortie')
@click.option('--mode', type=click.Choice(['all', 'emails-only', 'tech-only', 'info-only']), 
              default='emails-only', help='Mode d\'analyse')
@click.option('--limit', '-l', default=100, help='Nombre max d\'URLs à analyser')
@click.option('--batch-size', '-b', default=10, help='Taille des batches')
@click.option('--resume', is_flag=True, help='Reprendre l\'analyse interrompue')
@click.option('--status-filter', default='pending', help='Filtre statut URLs')
def analyze(input, output, mode, limit, batch_size, resume, status_filter):
    """
    Analyse des URLs collectées - Phase 2
    
    Modes disponibles:
    - emails-only: Extraction emails uniquement (Email Finder)
    - tech-only: Détection technologies (Tech Detector) 
    - info-only: Informations site (Site Info)
    - all: Analyse complète (tous modules)
    
    Exemples:
        python cli.py analyze --mode emails-only --limit 50
        python cli.py analyze --mode all --batch-size 20
        python cli.py analyze --resume --status-filter pending
    """
    
    from src.analyzers.email_finder import EmailFinder
    import time
    
    collector_logger.info("=" * 60)
    collector_logger.info(f"STARTING ANALYSIS - MODE: {mode.upper()}")
    collector_logger.info("=" * 60)
    
    start_time = datetime.now()
    
    try:
        # 1. Chargement des URLs à analyser
        csv_manager = CSVManager()
        
        click.echo(f"📂 Loading URLs from {input}...")
        urls_data = csv_manager.load_urls_to_analyze(
            filename=input,
            status_filter=status_filter if not resume else None,
            limit=limit
        )
        
        if not urls_data:
            click.echo(f"❌ No URLs found in {input} with status '{status_filter}'")
            click.echo("💡 Try running: python cli.py collect --source all --limit 100")
            return
        
        click.echo(f"✅ Loaded {len(urls_data)} URLs for analysis")
        
        # 2. Initialisation des analyzers selon le mode
        analyzers_results = []
        
        if mode == 'tech-only':
            click.echo(f"\n🔍 Starting Technology Analysis...")
            from src.analyzers.tech_detector import TechDetector
            tech_detector = TechDetector()
            
            total_processed = 0
            total_tech_found = 0
            analyzers_results = []
            
            for i in range(0, len(urls_data), batch_size):
                batch = urls_data[i:i + batch_size]
                batch_num = (i // batch_size) + 1
                total_batches = (len(urls_data) + batch_size - 1) // batch_size
                
                click.echo(f"\n⚡ Processing batch {batch_num}/{total_batches} ({len(batch)} URLs)")
                
                for url_data in batch:
                    domain = url_data.get('domain', '')
                    try:
                        click.echo(f"\nAnalyzing {domain}...")
                        
                        result = tech_detector.analyze_domain(domain)
                        if result and result.get('technologies'):
                            result['url'] = url_data.get('url', '')
                            result['domain'] = domain
                            result['status'] = 'analyzed'
                            total_tech_found += 1
                            
                            # Display found technologies
                            techs = result['technologies']
                            for category, tech_list in techs.items():
                                if tech_list:
                                    click.echo(f"  {category.upper()}: {', '.join(t['name'] for t in tech_list)}")
                        else:
                            result = {
                                'url': url_data.get('url', ''),
                                'domain': domain,
                                'status': 'error',
                                'technologies': {},
                                'tech_confidence_score': 0
                            }
                            click.echo("  No technologies detected")
                            
                        analyzers_results.append(result)
                        total_processed += 1
                        
                        # Update CSV status
                        csv_manager.update_url_status(
                            domain=domain,
                            new_status='analyzed',
                            filename=input,
                            tech_found=bool(result.get('technologies'))
                        )
                        
                    except Exception as e:
                        collector_logger.error(f"Error analyzing {domain}: {str(e)}")
                        analyzers_results.append({
                            'url': url_data.get('url', ''),
                            'domain': domain,
                            'status': 'error',
                            'error': str(e),
                            'technologies': {},
                            'tech_confidence_score': 0
                        })
                
                if i + batch_size < len(urls_data):
                    click.echo(f"   ⏱️ Waiting 2s before next batch...")
                    time.sleep(2)
            
            tech_success_rate = (total_tech_found / total_processed * 100) if total_processed else 0
            click.echo(f"\n🔧 TECHNOLOGY ANALYSIS COMPLETE:")
            click.echo(f"   • URLs processed: {total_processed}")
            click.echo(f"   • Sites with tech data: {total_tech_found}")
            click.echo(f"   • Success rate: {tech_success_rate:.1f}%")
        
        if mode in ['emails', 'all']:
            click.echo(f"\n� Starting Email Analysis...")
            
            email_finder = EmailFinder()
            
            # Initialize email finder based on mode
            email_finder = EmailFinder(include_tech_analysis=(mode == 'all'))
            
            click.echo(f"🔄 Analysis mode: {mode}")
            
            # Process in batches
            total_processed = 0
            total_emails_found = 0
            total_tech_analyzed = 0
            
            for i in range(0, len(urls_data), batch_size):
                batch = urls_data[i:i + batch_size]
                batch_num = (i // batch_size) + 1
                total_batches = (len(urls_data) + batch_size - 1) // batch_size
                
                click.echo(f"\n⚡ Processing batch {batch_num}/{total_batches} ({len(batch)} URLs)")
                
                batch_results = email_finder.batch_find_emails(batch)
                
                # Statistiques batch
                batch_emails = sum(len(r['emails']) for r in batch_results)
                batch_with_emails = sum(1 for r in batch_results if r['emails'])
                
                total_processed += len(batch_results)
                total_emails_found += batch_emails
                
                click.echo(f"   📊 Batch results: {batch_with_emails}/{len(batch)} sites with emails")
                click.echo(f"   📧 {batch_emails} emails found")
                
                analyzers_results.extend(batch_results)
                
                # Mise à jour statuts dans CSV
                for result in batch_results:
                    domain = result['domain']
                    new_status = 'analyzed' if result['emails'] else 'analyzed_no_emails'
                    csv_manager.update_url_status(
                        domain=domain,
                        new_status=new_status,
                        filename=input,
                        emails_found=len(result['emails']),
                        email_source=result['source']
                    )
                
                # Délai entre batches
                if i + batch_size < len(urls_data):
                    click.echo(f"   ⏱️ Waiting 2s before next batch...")
                    time.sleep(2)
            
            # Final statistics
            sites_with_emails = sum(1 for r in analyzers_results if r.get('emails'))
            sites_with_tech = sum(1 for r in analyzers_results if r.get('tech_confidence_score', 0) > 0)
            
            if mode in ['emails', 'all']:
                email_success_rate = (sites_with_emails / len(analyzers_results)) * 100 if analyzers_results else 0
                click.echo(f"\n� EMAIL ANALYSIS COMPLETE:")
                click.echo(f"   • URLs processed: {total_processed}")
                click.echo(f"   • Sites with emails: {sites_with_emails}")
                click.echo(f"   • Total emails found: {total_emails_found}")
                click.echo(f"   • Success rate: {email_success_rate:.1f}%")
            
            if mode in ['tech-only', 'all']:
                tech_success_rate = (sites_with_tech / len(analyzers_results)) * 100 if analyzers_results else 0
                click.echo(f"\n🔧 TECHNOLOGY ANALYSIS COMPLETE:")
                click.echo(f"   • URLs processed: {total_processed}")
                click.echo(f"   • Sites with tech data: {sites_with_tech}")
                click.echo(f"   • Success rate: {tech_success_rate:.1f}%")
        
        # 3. Sauvegarde des résultats
        if analyzers_results:
            click.echo(f"\n💾 Saving results to {output}...")
            
            # Process results into CSV
            csv_data = []
            for result in analyzers_results:
                # Base data
                row = {
                    'domain': result.get('domain', ''),
                    'url': result.get('url', ''),
                    'status': result.get('status', 'analyzed'),
                    'analyzed_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                }
                
                # Handle email data
                if mode in ['emails', 'all']:
                    emails = result.get('emails', [])
                    if emails and isinstance(emails[0], dict):
                        emails_str = ';'.join(e['email'] for e in emails)
                    else:
                        emails_str = ';'.join(str(e) for e in emails)
                    
                    row.update({
                        'emails': emails_str,
                        'email_source': result.get('source', ''),
                        'email_confidence': result.get('confidence', 0),
                        'email_count': len(emails)
                    })
                
                # Handle technology data
                if mode in ['tech-only', 'all']:
                    techs = result.get('technologies', {})
                    row.update({
                        'cms_detected': ';'.join(t.get('name', '') for t in techs.get('cms', [])),
                        'frameworks_detected': ';'.join(t.get('name', '') for t in techs.get('framework', [])),
                        'ecommerce_platform': ';'.join(t.get('name', '') for t in techs.get('ecommerce', [])),
                        'analytics_tools': ';'.join(t.get('name', '') for t in techs.get('analytics', [])),
                        'hosting_provider': ';'.join(t.get('name', '') for t in techs.get('hosting', [])),
                        'tech_confidence_score': result.get('tech_confidence_score', 0),
                        'tech_error': result.get('error', '')
                    })
                
                csv_data.append(row)
            
            # Sauvegarde
            if csv_data:
                import pandas as pd
                df = pd.DataFrame(csv_data)
                
                output_path = csv_manager.data_dir / output
                df.to_csv(output_path, index=False, encoding='utf-8')
                
                click.echo(f"✅ Results saved to {output}")
                
                # Export Excel bonus
                excel_output = output.replace('.csv', '.xlsx')
                excel_path = csv_manager.data_dir / excel_output
                df.to_excel(excel_path, index=False)
                click.echo(f"📊 Excel export: {excel_output}")
        
        # 4. Statistiques finales
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        click.echo(f"\n🎉 ANALYSIS COMPLETED!")
        click.echo(f"⏱️ Duration: {duration:.1f} seconds")
        click.echo(f"🚀 Rate: {len(urls_data)/duration:.1f} URLs/second")
        
        if mode == 'emails-only':
            click.echo(f"\n💡 Next steps:")
            click.echo(f"   • View results: python cli.py stats --input {output} --emails")
            click.echo(f"   • Run tech analysis: python cli.py analyze --mode tech-only")
            click.echo(f"   • Full analysis: python cli.py analyze --mode all")
        
    except Exception as e:
        click.echo(f"\n❌ Analysis error: {str(e)}")
        collector_logger.error(f"Analysis error: {str(e)}")
        return 1

@cli.command()
@click.option('--input', '-i', default='urls_collected.csv',
              help='Fichier à analyser')
@click.option('--detailed', is_flag=True,
              help='Affichage détaillé avec exemples')
@click.option('--emails', is_flag=True,
              help='Statistiques spécifiques aux emails')
def stats(input, detailed, emails):
    """
    Affiche les statistiques des données collectées et analysées
    
    Exemples:
        python cli.py stats --input urls_collected.csv
        python cli.py stats --input sites_analyzed.csv --emails
        python cli.py stats --detailed
    """
    
    try:
        from src.storage.csv_manager import CSVManager
        import pandas as pd
        
        csv_manager = CSVManager()
        filepath = csv_manager.data_dir / input
        
        if not filepath.exists():
            click.echo(f"❌ File not found: {input}")
            return
        
        df = pd.read_csv(filepath, encoding='utf-8')
        
        click.echo(f"\n📊 STATISTICS REPORT - {input}")
        click.echo("=" * 50)
        click.echo(f"📈 Total records: {len(df)}")
        
        # Statistiques générales
        if 'domain' in df.columns:
            unique_domains = df['domain'].nunique()
            click.echo(f"🏢 Unique domains: {unique_domains}")
        
        if 'status' in df.columns:
            click.echo(f"\n📋 By status:")
            status_counts = df['status'].value_counts()
            for status, count in status_counts.items():
                percentage = (count / len(df)) * 100
                click.echo(f"  • {status}: {count} ({percentage:.1f}%)")
        
        if 'source' in df.columns:
            click.echo(f"\n🔍 By source:")
            source_counts = df['source'].value_counts()
            for source, count in source_counts.items():
                percentage = (count / len(df)) * 100
                click.echo(f"  • {source}: {count} ({percentage:.1f}%)")
        
        # Statistiques spécifiques emails
        if emails and 'emails' in df.columns:
            click.echo(f"\n📧 EMAIL STATISTICS:")
            
            # Sites avec emails
            sites_with_emails = df[df['emails'].notna() & (df['emails'] != '')].shape[0]
            email_rate = (sites_with_emails / len(df)) * 100
            
            click.echo(f"  • Sites with emails: {sites_with_emails}/{len(df)} ({email_rate:.1f}%)")
            
            if 'email_count' in df.columns:
                total_emails = df['email_count'].sum()
                avg_emails = df[df['email_count'] > 0]['email_count'].mean()
                click.echo(f"  • Total emails found: {total_emails}")
                click.echo(f"  • Average per site: {avg_emails:.1f}")
            
            if 'email_source' in df.columns:
                click.echo(f"  • By source:")
                email_source_counts = df[df['emails'].notna() & (df['emails'] != '')]['email_source'].value_counts()
                for source, count in email_source_counts.items():
                    click.echo(f"    - {source}: {count}")
        
        # Affichage détaillé
        if detailed:
            click.echo(f"\n🔍 SAMPLE DATA:")
            
            if emails and 'emails' in df.columns:
                # Échantillon sites avec emails
                sample_with_emails = df[df['emails'].notna() & (df['emails'] != '')].head(3)
                if not sample_with_emails.empty:
                    click.echo(f"Sites with emails:")
                    for _, row in sample_with_emails.iterrows():
                        domain = row.get('domain', 'Unknown')
                        emails = row.get('emails', '')[:50]
                        source = row.get('email_source', 'unknown')
                        click.echo(f"  • {domain} ({source}): {emails}...")
            else:
                # Échantillon général
                sample = df.head(5)
                for _, row in sample.iterrows():
                    domain = row.get('domain', 'Unknown')
                    status = row.get('status', 'unknown')
                    source = row.get('source', 'unknown')
                    click.echo(f"  • {domain} ({status}, {source})")
    
    except Exception as e:
        click.echo(f"❌ Stats error: {str(e)}")

@cli.command()
def test():
    """Test des composants système"""
    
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
        
        test_urls = [
            "https://example.com",  # Primary test URL
            "https://google.com",   # Backup test URL
            "https://microsoft.com" # Second backup
        ]
        
        http_success = False
        for test_url in test_urls:
            try:
                click.echo(f"   🌐 Testing connection to {test_url}...")
                response = http_client.get(test_url)
                if response and response.status_code == 200:
                    click.echo(f"   ✅ [OK] HTTP client working ({test_url} responded successfully)")
                    http_success = True
                    break
            except Exception as e:
                click.echo(f"   ⚠️ Could not connect to {test_url}: {str(e)}")
                continue
        
        if not http_success:
            click.echo("   ❌ [ERROR] HTTP client issue - all test URLs failed")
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
        # Test 4: Email Finder
        click.echo("4️⃣ Testing Email Finder...")
        from src.analyzers.email_finder import EmailFinder
        email_finder = EmailFinder()
        click.echo("   ✅ [OK] Email Finder initialized")
        
    except Exception as e:
        click.echo(f"   ❌ [ERROR] Email Finder error: {str(e)}")
        all_tests_passed = False
    
    # Résultat final
    click.echo("-" * 40)
    if all_tests_passed:
        click.echo("🎉 [SUCCESS] All system tests passed!")
        click.echo("\n💡 You can now run:")
        click.echo("  • python cli.py collect --source directories --limit 100")
        click.echo("  • python cli.py analyze --mode emails-only --limit 10")
        click.echo("  • python cli.py stats --input sites_analyzed.csv --emails")
    else:
        click.echo("❌ [ERROR] Some tests failed. Check configuration.")

@cli.command()
@click.option('--urls', '-u', multiple=True, help='Specific URLs to test')
@click.option('--debug', is_flag=True, help='Enable debug output')
def tech_test(urls, debug):
    """Test technology detection on known websites"""
    from src.analyzers.tech_detector import TechDetector
    import logging
    
    if debug:
        collector_logger.setLevel(logging.DEBUG)
    
    # Test URLs if none provided
    test_urls = list(urls) if urls else [
        "wordpress.com",
        "shopify.com",
        "github.com"
    ]
    
    click.echo("\n🔍 TECHNOLOGY DETECTION TEST")
    click.echo("=" * 50)
    
    # Initialize detector
    detector = TechDetector()
    success_count = 0
    
    # Process each URL
    for url in test_urls:
        click.echo(f"\nAnalyzing {url}...")
        collector_logger.debug(f"Starting analysis of {url}")
        
        try:
            print(f"Calling analyze_domain for {url}...")  # Debug print
            result = detector.analyze_domain(url)
            print(f"Got result: {result}")  # Debug print
            
            if result and result.get('technologies'):
                success_count += 1
                techs = result['technologies']
                print(f"Technologies found: {techs}")  # Debug print
                
                # Display technologies by category
                for category, tech_list in techs.items():
                    if tech_list:  # Only show non-empty categories
                        cat_name = category.replace('-', ' ').title()
                        tech_names = [t['name'] for t in tech_list]
                        click.echo(f"   • {cat_name}: {', '.join(tech_names)}")
            else:
                click.echo("   ⚠️ No technologies detected")
                
        except Exception as e:
            click.echo(f"   ❌ Error: {str(e)}")
        
        click.echo("-" * 40)
    
    # Show summary
    click.echo("\n� SUMMARY")
    click.echo(f"URLs tested: {len(test_urls)}")
    click.echo(f"Successful: {success_count}")
    click.echo(f"Failed: {len(test_urls) - success_count}")
    
    if success_count > 0:
        click.echo("\n💡 Try these commands next:")
        click.echo("  • python cli.py analyze --mode tech-only --limit 5")
        click.echo("  • python cli.py analyze --mode all --limit 5")
    
    detector = TechDetector()
    
    for url in test_urls:
        click.echo(f"\nAnalyzing {url}...")
        
        try:
            result = detector.analyze_domain(url)
            if result:
                techs = result['technologies']
                
                # Display found technologies by category
                for category, tech_list in techs.items():
                    if tech_list:  # Only show categories with detected tech
                        click.echo(f"\n{category.upper()}:")
                        for tech in tech_list:
                            click.echo(f"  • {tech['name']}")
                            
            else:
                click.echo("❌ No technologies detected")
                
        except Exception as e:
            click.echo(f"❌ Error: {str(e)}")
        
        click.echo("-" * 30)
    
    click.echo("\n💡 To analyze your collected URLs:")
    click.echo("  python cli.py analyze --mode tech-only --limit 5")
    click.echo("  python cli.py analyze --mode all --limit 5")

@cli.command()
@click.argument('url')
def tech_test(url):
    """
    Test technology detection on a single URL
    
    Example:
        python cli.py tech-test example.com
    """
    from src.analyzers.tech_detector import TechDetector
    
    detector = TechDetector()
    detector._analyze_site(url)