# config/api_keys.py
"""
Gestion des clés API pour UK Market Analyzer
"""

import os
from dotenv import load_dotenv

# Chargement des variables d'environnement
load_dotenv()

class APIKeys:
    """Gestionnaire des clés API avec validation"""
    
    def __init__(self):
        self.google_api_key = os.getenv('GOOGLE_API_KEY')
        self.google_search_engine_id = os.getenv('GOOGLE_SEARCH_ENGINE_ID')
        self.hunter_api_key = os.getenv('HUNTER_API_KEY')
        
        # Validation des clés requises
        self._validate_required_keys()
    
    def _validate_required_keys(self):
        """Validation des clés API obligatoires"""
        missing_keys = []
        
        if not self.google_api_key or self.google_api_key == 'your_google_api_key_here':
            missing_keys.append('GOOGLE_API_KEY')
        
        if not self.google_search_engine_id or self.google_search_engine_id == 'your_search_engine_id_here':
            missing_keys.append('GOOGLE_SEARCH_ENGINE_ID')
        
        # Pour les tests Hunter.io, on peut continuer sans Google API
        if missing_keys and not self.is_hunter_ready:
            raise ValueError(
                f"Clés API manquantes ou invalides: {', '.join(missing_keys)}\n"
                "Veuillez configurer vos clés API dans le fichier .env\n"
                "Copiez env_example.txt vers .env et remplissez avec vos vraies clés."
            )
    
    @property
    def is_google_ready(self):
        """Vérifie si Google API est configurée"""
        return bool(self.google_api_key and self.google_search_engine_id)
    
    @property
    def is_hunter_ready(self):
        """Vérifie si Hunter.io API est configurée"""
        return bool(self.hunter_api_key and self.hunter_api_key != 'disabled_temporarily')
    
    def get_google_config(self):
        """Retourne la configuration Google API"""
        return {
            'api_key': self.google_api_key,
            'search_engine_id': self.google_search_engine_id
        }
    
    def get_hunter_config(self):
        """Retourne la configuration Hunter.io API"""
        return {
            'api_key': self.hunter_api_key,
            'enabled': self.is_hunter_ready
        }
    
    def validate_google_api(self):
        """Test de validation de l'API Google"""
        if not self.is_google_ready:
            return False, "Google API non configurée"
        
        # Test simple de l'API
        try:
            import requests
            
            params = {
                'key': self.google_api_key,
                'cx': self.google_search_engine_id,
                'q': 'test',
                'num': 1
            }
            
            response = requests.get(
                'https://www.googleapis.com/customsearch/v1',
                params=params,
                timeout=10
            )
            
            if response.status_code == 200:
                return True, "Google API fonctionnelle"
            elif response.status_code == 403:
                return False, "Clé API Google invalide ou quota dépassé"
            else:
                return False, f"Erreur Google API: {response.status_code}"
                
        except Exception as e:
            return False, f"Erreur de connexion: {str(e)}"
    
    def validate_hunter_api(self):
        """Test de validation de l'API Hunter.io"""
        if not self.is_hunter_ready:
            return False, "Hunter.io API non configurée"
        
        # Test simple de l'API
        try:
            import requests
            
            params = {
                'domain': 'example.com',
                'api_key': self.hunter_api_key,
                'limit': 1
            }
            
            response = requests.get(
                'https://api.hunter.io/v2/domain-search',
                params=params,
                timeout=10
            )
            
            if response.status_code == 200:
                return True, "Hunter.io API fonctionnelle"
            elif response.status_code == 401:
                return False, "Clé API Hunter.io invalide"
            elif response.status_code == 429:
                return False, "Quota Hunter.io dépassé"
            else:
                return False, f"Erreur Hunter.io API: {response.status_code}"
                
        except Exception as e:
            return False, f"Erreur de connexion Hunter.io: {str(e)}"
    
    def get_status(self):
        """Retourne le statut de toutes les APIs"""
        google_status, google_message = self.validate_google_api()
        hunter_status, hunter_message = self.validate_hunter_api()
        
        return {
            'google_api': {
                'enabled': self.is_google_ready,
                'status': google_status,
                'message': google_message
            },
            'hunter_api': {
                'enabled': self.is_hunter_ready,
                'status': hunter_status,
                'message': hunter_message
            }
        }

# Instance globale
api_keys = APIKeys()
