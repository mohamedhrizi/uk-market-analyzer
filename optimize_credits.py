# optimize_credits.py
# Stratégie pour économiser les crédits Hunter.io

import pandas as pd
from pathlib import Path

class SmartCreditManager:
    """
    Gestionnaire intelligent des crédits Hunter.io
    Priorise les domaines importants et évite les doublons
    """
    
    def __init__(self):
        self.hunter_limit = 50  # Limite mensuelle gratuite
        self.hunter_used = 30   # Déjà utilisés (25 + 5)
        self.cache_file = 'data/hunter_cache.csv'
        self.load_cache()
    
    def load_cache(self):
        """Charge le cache des domaines déjà analysés"""
        try:
            self.cache = pd.read_csv(self.cache_file)
            print(f"✅ Cache loaded: {len(self.cache)} domains")
        except:
            self.cache = pd.DataFrame(columns=['domain', 'emails_found', 'date'])
            print("📝 New cache created")
    
    def should_use_hunter(self, domain):
        """
        Détermine si on doit utiliser Hunter.io pour ce domaine
        
        Critères:
        1. Pas déjà dans le cache
        2. Domaine prioritaire (grande entreprise)
        3. Crédits disponibles
        """
        
        # Vérifier le cache
        if domain in self.cache['domain'].values:
            print(f"📦 {domain} already in cache - skipping Hunter.io")
            return False
        
        # Vérifier les crédits
        if self.hunter_used >= self.hunter_limit:
            print(f"⚠️ Hunter.io credits exhausted ({self.hunter_used}/{self.hunter_limit})")
            return False
        
        # Domaines prioritaires (grandes entreprises UK)
        priority_domains = [
            'tesco', 'sainsburys', 'asda', 'morrisons',  # Retail
            'barclays', 'hsbc', 'lloyds', 'natwest',     # Banking
            'bt', 'vodafone', 'o2', 'ee',                # Telecom
            'bbc', 'sky', 'itv', 'channel4',             # Media
            'ba', 'virgin', 'easyjet', 'ryanair',        # Airlines
            'asos', 'boohoo', 'next', 'johnlewis',       # E-commerce
            'pwc', 'deloitte', 'ey', 'kpmg',             # Consulting
            'rolls-royce', 'bae', 'arm', 'dyson',        # Tech/Industry
        ]
        
        # Vérifier si c'est un domaine prioritaire
        is_priority = any(company in domain.lower() for company in priority_domains)
        
        if is_priority:
            print(f"⭐ {domain} is PRIORITY - using Hunter.io")
            return True
        
        # Pour les autres, utiliser Hunter seulement si on a beaucoup de crédits
        remaining = self.hunter_limit - self.hunter_used
        if remaining > 20:  # Si on a plus de 20 crédits
            print(f"✅ {domain} - using Hunter.io ({remaining} credits left)")
            return True
        else:
            print(f"💾 {domain} - saving credits, using scraping only")
            return False
    
    def update_cache(self, domain, emails_found):
        """Met à jour le cache après analyse"""
        new_entry = pd.DataFrame([{
            'domain': domain,
            'emails_found': emails_found,
            'date': pd.Timestamp.now()
        }])
        
        self.cache = pd.concat([self.cache, new_entry], ignore_index=True)
        self.cache.to_csv(self.cache_file, index=False)
        self.hunter_used += 1
    
    def get_strategy_recommendation(self):
        """Recommande une stratégie basée sur les crédits restants"""
        remaining = self.hunter_limit - self.hunter_used
        
        print("\n" + "=" * 60)
        print("📊 STRATÉGIE RECOMMANDÉE")
        print("=" * 60)
        print(f"• Crédits Hunter.io restants: {remaining}/{self.hunter_limit}")
        
        if remaining > 30:
            print("✅ STRATÉGIE: Utilisation libérale")
            print("   - Utilisez Hunter.io pour tous les sites")
            print("   - Maximisez la qualité des données")
            
        elif remaining > 15:
            print("⚠️ STRATÉGIE: Utilisation sélective")
            print("   - Hunter.io pour domaines prioritaires uniquement")
            print("   - Scraping pour les autres")
            
        elif remaining > 5:
            print("🔶 STRATÉGIE: Conservation stricte")
            print("   - Hunter.io SEULEMENT pour clients importants")
            print("   - Maximiser le scraping")
            
        else:
            print("🔴 STRATÉGIE: Mode économie")
            print("   - Garder les derniers crédits pour urgences")
            print("   - 100% scraping pour le reste du mois")
        
        print("\n💡 OPTIMISATIONS SUGGÉRÉES:")
        print("-" * 40)
        print("1. Analysez d'abord les sites .co.uk (meilleurs résultats)")
        print("2. Évitez les sites gouvernementaux (.gov.uk)")
        print("3. Priorisez les sites e-commerce et B2B")
        print("4. Utilisez le cache pour éviter les doublons")
        print("5. Groupez les analyses par secteur d'activité")

def analyze_cost_efficiency():
    """
    Analyse le ROI de Hunter.io vs Scraping
    """
    
    print("\n" + "=" * 60)
    print("💰 ANALYSE COÛT-EFFICACITÉ")
    print("=" * 60)
    
    try:
        df = pd.read_csv('data/sites_analyzed.csv')
        
        # Séparer par source
        hunter_sites = df[df['email_source'].str.contains('hunter', na=False)]
        scraping_sites = df[df['email_source'] == 'scraping']
        
        # Calculer les métriques
        hunter_success_rate = (len(hunter_sites[hunter_sites['email_count'] > 0]) / len(hunter_sites) * 100) if len(hunter_sites) > 0 else 0
        scraping_success_rate = (len(scraping_sites[scraping_sites['email_count'] > 0]) / len(scraping_sites) * 100) if len(scraping_sites) > 0 else 0
        
        hunter_avg_emails = hunter_sites['email_count'].mean() if len(hunter_sites) > 0 else 0
        scraping_avg_emails = scraping_sites['email_count'].mean() if len(scraping_sites) > 0 else 0
        
        print(f"\n📊 COMPARAISON HUNTER.IO vs SCRAPING:")
        print("-" * 40)
        print(f"                    Hunter.io   | Scraping")
        print(f"Taux de succès:     {hunter_success_rate:.1f}%      | {scraping_success_rate:.1f}%")
        print(f"Emails/site:        {hunter_avg_emails:.1f}        | {scraping_avg_emails:.1f}")
        print(f"Sites analysés:     {len(hunter_sites)}          | {len(scraping_sites)}")
        
        # ROI calculation
        if len(hunter_sites) > 0:
            emails_per_credit = hunter_sites['email_count'].sum() / len(hunter_sites)
            print(f"\n💎 ROI Hunter.io: {emails_per_credit:.1f} emails/crédit")
            
            # Valeur estimée
            if emails_per_credit > 5:
                print("   ✅ EXCELLENT ROI - Continuez avec Hunter.io")
            elif emails_per_credit > 2:
                print("   ⚠️ ROI MOYEN - Soyez sélectif")
            else:
                print("   🔴 ROI FAIBLE - Privilégiez le scraping")
        
        # Recommandations par type de site
        print("\n🎯 RECOMMANDATIONS PAR TYPE:")
        print("-" * 40)
        
        # Analyser par TLD
        for tld in ['.co.uk', '.com', '.org.uk']:
            tld_sites = df[df['domain'].str.endswith(tld, na=False)]
            if len(tld_sites) > 0:
                avg = tld_sites['email_count'].mean()
                print(f"• {tld}: {avg:.1f} emails en moyenne")
        
    except Exception as e:
        print(f"Erreur: {e}")

def create_priority_list():
    """
    Crée une liste de domaines prioritaires pour Hunter.io
    """
    
    print("\n" + "=" * 60)
    print("📋 LISTE DE PRIORITÉ POUR HUNTER.IO")
    print("=" * 60)
    
    # Charger les URLs non analysées
    try:
        all_urls = pd.read_csv('data/urls_collected.csv')
        analyzed = pd.read_csv('data/sites_analyzed.csv')
        
        # Trouver les URLs non analysées
        pending = all_urls[~all_urls['domain'].isin(analyzed['domain'])]
        
        print(f"\n📊 Status:")
        print(f"• Total URLs: {len(all_urls)}")
        print(f"• Déjà analysées: {len(analyzed)}")
        print(f"• En attente: {len(pending)}")
        
        # Créer un score de priorité
        priority_keywords = {
            'high': ['bank', 'finance', 'insurance', 'legal', 'consulting', 'technology'],
            'medium': ['retail', 'shop', 'store', 'service', 'marketing', 'agency'],
            'low': ['blog', 'news', 'info', 'portal', 'directory']
        }
        
        def calculate_priority(row):
            domain = row['domain'].lower()
            title = str(row.get('title', '')).lower()
            
            # Check high priority
            for keyword in priority_keywords['high']:
                if keyword in domain or keyword in title:
                    return 3
            
            # Check medium priority
            for keyword in priority_keywords['medium']:
                if keyword in domain or keyword in title:
                    return 2
            
            # Default low priority
            return 1
        
        pending['priority'] = pending.apply(calculate_priority, axis=1)
        pending_sorted = pending.sort_values('priority', ascending=False)
        
        print("\n🎯 TOP 20 DOMAINES PRIORITAIRES:")
        print("-" * 40)
        
        for i, row in enumerate(pending_sorted.head(20).iterrows(), 1):
            domain = row[1]['domain']
            title = row[1].get('title', 'N/A')[:50]
            priority = row[1]['priority']
            
            priority_label = {3: '⭐⭐⭐', 2: '⭐⭐', 1: '⭐'}[priority]
            print(f"{i:2}. {priority_label} {domain[:30]:<30} - {title}")
        
        # Sauvegarder la liste
        priority_file = 'data/priority_domains.csv'
        pending_sorted.to_csv(priority_file, index=False)
        print(f"\n✅ Liste complète sauvegardée: {priority_file}")
        
    except Exception as e:
        print(f"Erreur: {e}")

if __name__ == '__main__':
    # Créer le gestionnaire de crédits
    manager = SmartCreditManager()
    
    # Afficher la stratégie recommandée
    manager.get_strategy_recommendation()
    
    # Analyser l'efficacité
    analyze_cost_efficiency()
    
    # Créer la liste de priorité
    create_priority_list()