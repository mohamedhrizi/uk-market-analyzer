# dashboard.py
# Tableau de bord pour suivre vos progrès et optimiser Hunter.io

import pandas as pd
from datetime import datetime
import json

def display_dashboard():
    """
    Affiche un tableau de bord complet de vos résultats
    """
    
    print("\n" + "=" * 70)
    print("📊 UK MARKET ANALYZER - TABLEAU DE BORD")
    print("=" * 70)
    print(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    
    # 1. STATISTIQUES HUNTER.IO
    print("\n🎯 HUNTER.IO STATUS")
    print("-" * 40)
    
    # Calcul des crédits
    initial_credits = 50  # Limite gratuite mensuelle
    used_before = 25      # Utilisés dans les premiers tests
    used_today = 8        # 2 (test 2) + 6 (test 3)
    total_used = used_before + used_today
    remaining = initial_credits - total_used
    
    print(f"📊 Crédits ce mois:")
    print(f"  • Total disponible: {initial_credits}")
    print(f"  • Déjà utilisés: {total_used}")
    print(f"  • Restants: {remaining}")
    print(f"  • Taux utilisation: {(total_used/initial_credits)*100:.1f}%")
    
    # Efficacité
    total_emails_hunter = 109  # Total des emails trouvés via Hunter
    if total_used > 0:
        efficiency = total_emails_hunter / total_used
        print(f"\n💎 Efficacité Hunter.io:")
        print(f"  • {efficiency:.1f} emails/crédit")
        
        if efficiency > 3:
            print(f"  • ✅ EXCELLENT ROI")
        else:
            print(f"  • ⚠️ ROI moyen")
    
    # 2. RÉSULTATS GLOBAUX
    print("\n\n📈 RÉSULTATS D'ANALYSE")
    print("-" * 40)
    
    try:
        df = pd.read_csv('data/sites_analyzed.csv')
        
        total_sites = len(df)
        sites_with_emails = len(df[df['email_count'] > 0])
        total_emails = df['email_count'].sum()
        success_rate = (sites_with_emails / total_sites * 100) if total_sites > 0 else 0
        
        print(f"Sites analysés: {total_sites}")
        print(f"Sites avec emails: {sites_with_emails} ({success_rate:.1f}%)")
        print(f"Total emails collectés: {int(total_emails)}")
        print(f"Moyenne emails/site: {total_emails/total_sites:.1f}")
        
        # Top performers
        print("\n🏆 TOP 5 SITES:")
        top_sites = df.nlargest(5, 'email_count')[['domain', 'email_count', 'email_source']]
        for i, (_, site) in enumerate(top_sites.iterrows(), 1):
            print(f"  {i}. {site['domain']}: {int(site['email_count'])} emails ({site['email_source']})")
        
    except FileNotFoundError:
        print("⚠️ Fichier sites_analyzed.csv non trouvé")
    
    # 3. STRATÉGIE POUR LES CRÉDITS RESTANTS
    print("\n\n💡 STRATÉGIE OPTIMALE")
    print("-" * 40)
    
    if remaining >= 30:
        strategy = "LIBÉRALE"
        print(f"✅ Stratégie {strategy}: Utilisez Hunter.io pour tous les sites")
        print("  • Analysez jusqu'à 30 sites supplémentaires")
        print("  • Priorisez les grandes entreprises")
        
    elif remaining >= 15:
        strategy = "SÉLECTIVE"
        print(f"⚠️ Stratégie {strategy}: Hunter.io pour sites prioritaires uniquement")
        print("  • Grandes entreprises UK (FTSE 100)")
        print("  • Sites e-commerce majeurs")
        print("  • Clients potentiels importants")
        
    elif remaining >= 5:
        strategy = "CONSERVATION"
        print(f"🔶 Stratégie {strategy}: Garder pour urgences")
        print("  • Seulement pour clients confirmés")
        print("  • Privilégier le scraping")
        
    else:
        strategy = "ÉCONOMIE"
        print(f"🔴 Stratégie {strategy}: Mode scraping uniquement")
        print("  • Utiliser seulement le scraping")
        print("  • Attendre le mois prochain pour Hunter.io")
    
    # 4. PROJECTION
    print("\n\n📊 PROJECTION VERS L'OBJECTIF")
    print("-" * 40)
    
    objective = 100000  # Objectif final
    current_total = total_emails if 'total_emails' in locals() else 0
    
    # Calcul projection
    if remaining > 0:
        projected_with_hunter = remaining * efficiency if 'efficiency' in locals() else remaining * 3
        projected_scraping = (objective - current_total - projected_with_hunter) * 0.4  # 40% success scraping
        
        print(f"Objectif: {objective:,} emails")
        print(f"Actuellement: {int(current_total):,} emails")
        print(f"Manquant: {int(objective - current_total):,} emails")
        
        print(f"\nAvec {remaining} crédits Hunter restants:")
        print(f"  • Emails via Hunter: ~{int(projected_with_hunter):,}")
        print(f"  • Sites à analyser en scraping: ~{int((objective - current_total - projected_with_hunter) / 2):,}")
        
        days_needed = ((objective - current_total) / (total_emails / 1)) if total_emails > 0 else 30
        print(f"\nTemps estimé: {int(days_needed)} jours au rythme actuel")
    
    # 5. PROCHAINES ACTIONS
    print("\n\n🚀 ACTIONS RECOMMANDÉES")
    print("-" * 40)
    
    print("1. CORRIGER GOOGLE API:")
    print("   python test_google_fix.py")
    
    print("\n2. COLLECTER PLUS D'URLs:")
    print("   python collect_uk_businesses.py")
    
    print("\n3. ANALYSER LES TOP ENTREPRISES UK:")
    print("   python cli.py analyze --input uk_top_companies.csv")
    
    print(f"\n4. UTILISER STRATÉGIE {strategy}:")
    if remaining >= 15:
        print("   python cli.py analyze --limit 15  # Avec Hunter.io")
    else:
        print("   python cli.py analyze --limit 50  # Scraping seul")
    
    print("\n" + "=" * 70)
    print("💪 CONTINUEZ ! Vous êtes sur la bonne voie !")
    print("=" * 70)

def analyze_performance_metrics():
    """
    Analyse détaillée des performances
    """
    
    print("\n" + "=" * 70)
    print("📈 ANALYSE DE PERFORMANCE DÉTAILLÉE")
    print("=" * 70)
    
    try:
        df = pd.read_csv('data/sites_analyzed.csv')
        
        # Analyse par source
        print("\n📊 PERFORMANCE PAR SOURCE:")
        print("-" * 40)
        
        for source in df['email_source'].unique():
            source_df = df[df['email_source'] == source]
            count = len(source_df)
            emails = source_df['email_count'].sum()
            avg = source_df['email_count'].mean()
            
            print(f"\n{source}:")
            print(f"  • Sites: {count}")
            print(f"  • Emails total: {int(emails)}")
            print(f"  • Moyenne: {avg:.1f} emails/site")
        
        # Analyse par domaine TLD
        print("\n\n🌐 PERFORMANCE PAR TLD:")
        print("-" * 40)
        
        df['tld'] = df['domain'].apply(lambda x: '.co.uk' if '.co.uk' in str(x) 
                                        else '.org.uk' if '.org.uk' in str(x)
                                        else '.com' if '.com' in str(x) 
                                        else 'other')
        
        for tld in df['tld'].unique():
            tld_df = df[df['tld'] == tld]
            success = len(tld_df[tld_df['email_count'] > 0]) / len(tld_df) * 100
            
            print(f"\n{tld}:")
            print(f"  • Sites: {len(tld_df)}")
            print(f"  • Taux succès: {success:.1f}%")
            print(f"  • Emails moyens: {tld_df['email_count'].mean():.1f}")
        
        # Temps d'analyse
        print("\n\n⏱️ TEMPS D'ANALYSE:")
        print("-" * 40)
        
        # Estimation basée sur vos logs
        time_per_site_hunter = 1.5  # secondes
        time_per_site_scraping = 8.9  # secondes
        
        print(f"Hunter.io: ~{time_per_site_hunter}s par site")
        print(f"Scraping: ~{time_per_site_scraping}s par site")
        print(f"Ratio vitesse: Hunter est {time_per_site_scraping/time_per_site_hunter:.1f}x plus rapide")
        
    except Exception as e:
        print(f"Erreur: {e}")

if __name__ == '__main__':
    # Afficher le tableau de bord
    display_dashboard()
    
    # Afficher les métriques de performance
    analyze_performance_metrics()