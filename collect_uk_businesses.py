# collect_uk_businesses.py
# Script amélioré pour collecter massivement des URLs UK

import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import random
from urllib.parse import urljoin, urlparse

class UKBusinessCollector:
    """
    Collecteur amélioré pour trouver BEAUCOUP plus d'URLs UK
    """
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        self.collected_urls = []
    
    def collect_from_startups_uk(self):
        """
        Collecte depuis Startups.co.uk (fonctionne bien d'après vos logs)
        """
        print("\n🔍 Collecting from Startups.co.uk...")
        
        base_url = "https://www.startups.co.uk"
        
        # Pages qui listent des entreprises
        sections = [
            '/business-directory',
            '/top-100-startups',
            '/young-guns',
            '/business-ideas',
            '/franchise-directory'
        ]
        
        urls_found = []
        
        for section in sections:
            try:
                url = base_url + section
                print(f"  Checking {section}...")
                
                response = self.session.get(url, timeout=10)
                if response.status_code == 200:
                    soup = BeautifulSoup(response.content, 'html.parser')
                    
                    # Chercher tous les liens externes
                    for link in soup.find_all('a', href=True):
                        href = link['href']
                        
                        # Filtrer les URLs UK externes
                        if 'http' in href and '.uk' in href:
                            parsed = urlparse(href)
                            if 'startups.co.uk' not in parsed.netloc:
                                urls_found.append({
                                    'url': href,
                                    'domain': parsed.netloc,
                                    'source': 'startups.co.uk'
                                })
                
                time.sleep(1)
                
            except Exception as e:
                print(f"  Error: {e}")
                continue
        
        print(f"  ✅ Found {len(urls_found)} URLs")
        return urls_found
    
    def collect_from_companies_house(self):
        """
        Collecte des entreprises récemment enregistrées
        """
        print("\n🔍 Collecting from Companies House data...")
        
        # API Companies House (données publiques)
        # Note: Nécessite une clé API gratuite de Companies House
        
        # Alternative: Scraper des sites qui listent les nouvelles entreprises
        urls = [
            'https://www.ukstartups.org/uk-startups-database',
            'https://www.beauhurst.com/research/uk-startups',
            'https://find-and-update.company-information.service.gov.uk'
        ]
        
        found_urls = []
        
        print("  ℹ️ Pour plus de résultats, inscrivez-vous à:")
        print("  • Companies House API (gratuit)")
        print("  • UK StartUps Database")
        
        return found_urls
    
    def collect_from_business_lists(self):
        """
        Collecte depuis des listes d'entreprises publiques
        """
        print("\n🔍 Collecting from business lists...")
        
        # Sites avec listes d'entreprises UK
        list_sites = [
            {
                'url': 'https://www.ukbusinessforums.co.uk/forums/uk-business-directory.68/',
                'name': 'UK Business Forums'
            },
            {
                'url': 'https://www.bizdb.co.uk',
                'name': 'BizDB UK'
            },
            {
                'url': 'https://www.touchlocal.com',
                'name': 'Touch Local'
            }
        ]
        
        all_urls = []
        
        for site in list_sites:
            try:
                print(f"  Checking {site['name']}...")
                response = self.session.get(site['url'], timeout=10)
                
                if response.status_code == 200:
                    soup = BeautifulSoup(response.content, 'html.parser')
                    
                    # Extraire les URLs UK
                    for link in soup.find_all('a', href=True):
                        href = link['href']
                        if '.co.uk' in href or '.org.uk' in href:
                            if 'http' in href:
                                parsed = urlparse(href)
                                all_urls.append({
                                    'url': href,
                                    'domain': parsed.netloc,
                                    'source': site['name']
                                })
                
            except:
                continue
        
        print(f"  ✅ Found {len(all_urls)} URLs")
        return all_urls
    
    def collect_from_sector_directories(self):
        """
        Collecte par secteur d'activité
        """
        print("\n🔍 Collecting by business sector...")
        
        # Recherches par secteur
        sectors = {
            'retail': [
                'https://www.retail-week.com/top-30-retailers',
                'https://www.theretailbulletin.com/top-uk-retailers'
            ],
            'tech': [
                'https://www.uktech.news/companies',
                'https://technation.io/companies'
            ],
            'finance': [
                'https://www.thefintechtimes.com/uk-fintech-companies'
            ]
        }
        
        sector_urls = []
        
        for sector, urls in sectors.items():
            print(f"  Sector: {sector}")
            for url in urls:
                try:
                    # Simuler la collecte
                    # En production, scraper vraiment ces pages
                    pass
                except:
                    pass
        
        return sector_urls
    
    def collect_all(self, target=1000):
        """
        Collecte massive d'URLs UK
        """
        print("=" * 60)
        print("🚀 MASSIVE UK URL COLLECTION")
        print("=" * 60)
        print(f"Target: {target} URLs")
        
        all_urls = []
        
        # 1. Startups UK (fonctionne bien)
        all_urls.extend(self.collect_from_startups_uk())
        
        # 2. Business Lists
        all_urls.extend(self.collect_from_business_lists())
        
        # 3. Secteurs
        all_urls.extend(self.collect_from_sector_directories())
        
        # 4. Companies House
        all_urls.extend(self.collect_from_companies_house())
        
        # Déduplication
        seen_domains = set()
        unique_urls = []
        
        for url_data in all_urls:
            domain = url_data.get('domain', '')
            if domain and domain not in seen_domains:
                seen_domains.add(domain)
                unique_urls.append(url_data)
        
        print("\n" + "=" * 60)
        print(f"✅ TOTAL COLLECTED: {len(unique_urls)} unique UK URLs")
        print("=" * 60)
        
        # Sauvegarder
        if unique_urls:
            df = pd.DataFrame(unique_urls)
            df.to_csv('uk_urls_collected.csv', index=False)
            print(f"💾 Saved to: uk_urls_collected.csv")
        
        return unique_urls

def use_existing_uk_lists():
    """
    Utilise des listes UK existantes disponibles publiquement
    """
    print("\n" + "=" * 60)
    print("📋 LISTES UK PRÊTES À L'EMPLOI")
    print("=" * 60)
    
    print("\n✅ SOURCES GRATUITES D'URLs UK:")
    print("-" * 40)
    
    sources = [
        {
            'name': 'FTSE 100 Companies',
            'url': 'https://en.wikipedia.org/wiki/FTSE_100_Index',
            'count': '100 grandes entreprises UK'
        },
        {
            'name': 'Times Top 100 UK Companies',
            'url': 'https://www.thetimes.co.uk/top100companies',
            'count': '100 entreprises'
        },
        {
            'name': 'UK Tech Companies Database',
            'url': 'https://github.com/topics/uk-companies',
            'count': '500+ entreprises tech'
        },
        {
            'name': 'UK Business Directory CSV',
            'url': 'https://www.data.gov.uk/dataset/',
            'count': 'Données gouvernementales gratuites'
        },
        {
            'name': 'Crunchbase UK (export)',
            'url': 'https://www.crunchbase.com/discover/organizations/location/united-kingdom',
            'count': '10,000+ startups'
        }
    ]
    
    for source in sources:
        print(f"\n📌 {source['name']}")
        print(f"   URL: {source['url']}")
        print(f"   Volume: {source['count']}")
    
    print("\n💡 ASTUCE: Téléchargez ces listes et importez-les directement!")
    
    # Créer un exemple de CSV avec des entreprises UK connues
    print("\n📝 Création d'un fichier exemple...")
    
    uk_companies = [
        {'domain': 'tesco.com', 'url': 'https://www.tesco.com', 'company': 'Tesco', 'sector': 'Retail'},
        {'domain': 'sainsburys.co.uk', 'url': 'https://www.sainsburys.co.uk', 'company': 'Sainsburys', 'sector': 'Retail'},
        {'domain': 'asda.com', 'url': 'https://www.asda.com', 'company': 'ASDA', 'sector': 'Retail'},
        {'domain': 'morrisons.com', 'url': 'https://www.morrisons.com', 'company': 'Morrisons', 'sector': 'Retail'},
        {'domain': 'barclays.co.uk', 'url': 'https://www.barclays.co.uk', 'company': 'Barclays', 'sector': 'Banking'},
        {'domain': 'hsbc.co.uk', 'url': 'https://www.hsbc.co.uk', 'company': 'HSBC UK', 'sector': 'Banking'},
        {'domain': 'lloydsbank.com', 'url': 'https://www.lloydsbank.com', 'company': 'Lloyds', 'sector': 'Banking'},
        {'domain': 'natwest.com', 'url': 'https://www.natwest.com', 'company': 'NatWest', 'sector': 'Banking'},
        {'domain': 'bt.com', 'url': 'https://www.bt.com', 'company': 'BT', 'sector': 'Telecom'},
        {'domain': 'vodafone.co.uk', 'url': 'https://www.vodafone.co.uk', 'company': 'Vodafone', 'sector': 'Telecom'},
        {'domain': 'o2.co.uk', 'url': 'https://www.o2.co.uk', 'company': 'O2', 'sector': 'Telecom'},
        {'domain': 'ee.co.uk', 'url': 'https://www.ee.co.uk', 'company': 'EE', 'sector': 'Telecom'},
        {'domain': 'britishairways.com', 'url': 'https://www.britishairways.com', 'company': 'British Airways', 'sector': 'Aviation'},
        {'domain': 'virgin-atlantic.com', 'url': 'https://www.virgin-atlantic.com', 'company': 'Virgin Atlantic', 'sector': 'Aviation'},
        {'domain': 'easyjet.com', 'url': 'https://www.easyjet.com', 'company': 'EasyJet', 'sector': 'Aviation'},
        {'domain': 'asos.com', 'url': 'https://www.asos.com', 'company': 'ASOS', 'sector': 'E-commerce'},
        {'domain': 'boohoo.com', 'url': 'https://www.boohoo.com', 'company': 'Boohoo', 'sector': 'E-commerce'},
        {'domain': 'next.co.uk', 'url': 'https://www.next.co.uk', 'company': 'Next', 'sector': 'Retail'},
        {'domain': 'johnlewis.com', 'url': 'https://www.johnlewis.com', 'company': 'John Lewis', 'sector': 'Retail'},
        {'domain': 'marksandspencer.com', 'url': 'https://www.marksandspencer.com', 'company': 'M&S', 'sector': 'Retail'},
    ]
    
    df = pd.DataFrame(uk_companies)
    df.to_csv('uk_top_companies.csv', index=False)
    
    print("✅ Créé: uk_top_companies.csv (20 entreprises UK majeures)")
    print("\nUtilisez cette commande pour les analyser:")
    print("python cli.py analyze --input uk_top_companies.csv --limit 20")

if __name__ == '__main__':
    # Option 1: Collecter automatiquement
    collector = UKBusinessCollector()
    # urls = collector.collect_all(target=500)
    
    # Option 2: Utiliser des listes existantes
    use_existing_uk_lists()