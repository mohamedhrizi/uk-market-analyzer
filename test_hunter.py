# test_hunter.py
# Script de test pour vérifier Hunter.io API

import requests
import json

def test_hunter_api():
    """
    Test complet de l'API Hunter.io
    """
    
    # Votre clé API Hunter.io
    HUNTER_API_KEY = "24d28f3672d960f2802d0ad019b284ec8f85e39e"
    
    print("=" * 60)
    print("🧪 TEST HUNTER.IO API")
    print("=" * 60)
    
    # 1. Test Account Info
    print("\n1️⃣ Testing Account Info...")
    
    url = "https://api.hunter.io/v2/account"
    params = {'api_key': HUNTER_API_KEY}
    
    try:
        response = requests.get(url, params=params, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            account = data.get('data', {})
            
            print("✅ CONNECTION SUCCESSFUL!")
            print(f"📧 Account email: {account.get('email', 'N/A')}")
            print(f"🏢 Plan type: {account.get('plan_name', 'Free')}")
            
            # Quota info
            requests_info = account.get('requests', {})
            searches = requests_info.get('searches', {})
            verifications = requests_info.get('verifications', {})
            
            print(f"\n📊 QUOTA STATUS:")
            print(f"• Domain searches: {searches.get('used', 0)}/{searches.get('used', 0) + searches.get('available', 0)}")
            print(f"• Email verifications: {verifications.get('used', 0)}/{verifications.get('used', 0) + verifications.get('available', 0)}")
            
        else:
            print(f"❌ ERROR: Status {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Connection error: {str(e)}")
        return False
    
    # 2. Test Domain Search (exemple réel)
    print("\n2️⃣ Testing Domain Search...")
    
    test_domains = [
        "tesla.com",      # Devrait trouver des emails
        "apple.com",      # Grande entreprise
        "bbc.co.uk",      # Site UK
    ]
    
    for domain in test_domains:
        print(f"\n🔍 Searching emails for: {domain}")
        
        url = "https://api.hunter.io/v2/domain-search"
        params = {
            'domain': domain,
            'api_key': HUNTER_API_KEY,
            'limit': 3  # Limite pour économiser les crédits
        }
        
        try:
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                domain_data = data.get('data', {})
                
                # Infos sur le domaine
                print(f"• Organization: {domain_data.get('organization', 'Unknown')}")
                print(f"• Pattern: {domain_data.get('pattern', 'N/A')}")
                print(f"• Emails found: {domain_data.get('emails_count', 0)}")
                
                # Affichage des emails trouvés
                emails = domain_data.get('emails', [])
                if emails:
                    print(f"• Sample emails:")
                    for email_data in emails[:3]:
                        email = email_data.get('value')
                        confidence = email_data.get('confidence', 0)
                        first_name = email_data.get('first_name', '')
                        last_name = email_data.get('last_name', '')
                        position = email_data.get('position', '')
                        
                        print(f"  📧 {email} (confidence: {confidence}%)")
                        if first_name or last_name:
                            print(f"     Name: {first_name} {last_name}")
                        if position:
                            print(f"     Position: {position}")
                else:
                    print("  • No emails found for this domain")
                    
            elif response.status_code == 429:
                print(f"⚠️ Rate limit reached for {domain}")
                break
            else:
                print(f"❌ Error for {domain}: Status {response.status_code}")
                
        except Exception as e:
            print(f"❌ Error searching {domain}: {str(e)}")
    
    # 3. Test Email Finder (trouve email d'une personne)
    print("\n3️⃣ Testing Email Finder...")
    
    # Exemple: Trouver l'email d'une personne spécifique
    test_person = {
        'domain': 'stripe.com',
        'first_name': 'John',
        'last_name': 'Collison'
    }
    
    print(f"🔍 Finding email for: {test_person['first_name']} {test_person['last_name']} @ {test_person['domain']}")
    
    url = "https://api.hunter.io/v2/email-finder"
    params = {
        'domain': test_person['domain'],
        'first_name': test_person['first_name'],
        'last_name': test_person['last_name'],
        'api_key': HUNTER_API_KEY
    }
    
    try:
        response = requests.get(url, params=params, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            email_data = data.get('data', {})
            
            if email_data.get('email'):
                print(f"✅ Email found: {email_data.get('email')}")
                print(f"• Confidence: {email_data.get('score', 0)}%")
                print(f"• Position: {email_data.get('position', 'N/A')}")
                
                # Sources de vérification
                sources = email_data.get('sources', [])
                if sources:
                    print(f"• Verified on {len(sources)} sources")
            else:
                print("❌ No email found for this person")
                
        else:
            print(f"❌ Error: Status {response.status_code}")
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")
    
    # 4. Test sur domaines UK spécifiques
    print("\n4️⃣ Testing UK domains...")
    
    uk_test_domains = [
        "tesco.com",        # Grande entreprise UK
        "barclays.co.uk",   # Banque UK
        "asos.com",         # E-commerce UK
    ]
    
    for domain in uk_test_domains[:1]:  # Test juste 1 pour économiser les crédits
        print(f"\n🇬🇧 Testing UK domain: {domain}")
        
        url = "https://api.hunter.io/v2/domain-search"
        params = {
            'domain': domain,
            'api_key': HUNTER_API_KEY,
            'limit': 2
        }
        
        try:
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                domain_data = data.get('data', {})
                
                emails_count = domain_data.get('emails_count', 0)
                print(f"✅ Found {emails_count} emails for {domain}")
                
                if domain_data.get('pattern'):
                    print(f"• Email pattern: {domain_data.get('pattern')}")
                    
            else:
                print(f"Status: {response.status_code}")
                
        except Exception as e:
            print(f"Error: {str(e)}")
    
    print("\n" + "=" * 60)
    print("✅ TEST COMPLETED")
    print("=" * 60)
    
    return True

if __name__ == '__main__':
    test_hunter_api()