# src/storage/csv_manager.py
"""
Gestionnaire CSV pour UK Market Analyzer

Sauvegarde, chargement et gestion des données CSV avec déduplication
"""

import pandas as pd
import os
from datetime import datetime
from pathlib import Path
from ..utils.logger import collector_logger
from config.settings import CSV_CONFIG, DATA_DIR

class CSVManager:
    """Gestionnaire de fichiers CSV avec fonctionnalités avancées"""
    
    def __init__(self):
        self.data_dir = DATA_DIR
        self.data_dir.mkdir(exist_ok=True)
        collector_logger.info("CSVManager initialized")
    
    def save_collected_urls(self, urls_data, filename='urls_simple.csv'):
        """
        Sauvegarde des URLs collectées avec métadonnées
        
        Args:
            urls_data: Liste de dictionnaires avec URLs
            filename: Nom du fichier CSV
            
        Returns:
            str: Chemin du fichier sauvegardé
        """
        
        if not urls_data:
            collector_logger.warning("No URLs to save")
            return None
        
        # Préparation des données
        csv_data = []
        for url_data in urls_data:
            csv_data.append({
                'url': url_data.get('url', ''),
                'title': url_data.get('title', ''),
                'domain': url_data.get('domain', ''),
                'snippet': url_data.get('snippet', ''),
                'source': url_data.get('source', 'unknown'),
                'collected_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'status': 'pending'
            })
        
        # Création DataFrame
        df = pd.DataFrame(csv_data)
        
        # Sauvegarde
        filepath = self.data_dir / filename
        df.to_csv(filepath, index=False, encoding=CSV_CONFIG['encoding'])
        
        collector_logger.info(f"Created {filename} with {len(df)} URLs")
        return str(filepath)
    
    def load_urls_to_analyze(self, filename='urls_simple.csv', status_filter='pending', limit=None):
        """
        Chargement des URLs à analyser
        
        Args:
            filename: Nom du fichier CSV
            status_filter: Filtre par statut ('pending', 'analyzed', etc.)
            limit: Limite du nombre d'URLs à charger
            
        Returns:
            List: URLs à analyser
        """
        
        filepath = self.data_dir / filename
        
        if not filepath.exists():
            collector_logger.error(f"File not found: {filename}")
            return []
        
        try:
            df = pd.read_csv(filepath, encoding=CSV_CONFIG['encoding'])
            
            # Filtrage par statut
            if status_filter:
                df = df[df['status'] == status_filter]
            
            # Limite
            if limit:
                df = df.head(limit)
            
            # Conversion en liste de dictionnaires
            urls_data = df.to_dict('records')
            
            collector_logger.info(f"Loaded {len(urls_data)} URLs from {filename}")
            return urls_data
            
        except Exception as e:
            collector_logger.error(f"Error loading {filename}: {str(e)}")
            return []
    
    def save_analysis_results(self, results, filename='emails_found.csv'):
        """
        Sauvegarde des résultats d'analyse
        
        Args:
            results: Liste de résultats d'analyse
            filename: Nom du fichier CSV
            
        Returns:
            str: Chemin du fichier sauvegardé
        """
        
        if not results:
            collector_logger.warning("No results to save")
            return None
        
        # Préparation des données
        csv_data = []
        for result in results:
            emails_str = ';'.join(result['emails']) if result['emails'] else ''
            
            csv_data.append({
                'domain': result.get('domain', ''),
                'url': result.get('url', ''),
                'title': result.get('title', ''),
                'emails': emails_str,
                'email_count': result.get('email_count', 0),
                'confidence': result.get('confidence', 0),
                'source': result.get('source', ''),
                'pages_checked': result.get('pages_checked', 0),
                'analyzed_date': result.get('processed_at', ''),
                'status': 'analyzed' if result.get('emails') else 'no_emails'
            })
        
        # Création DataFrame
        df = pd.DataFrame(csv_data)
        
        # Sauvegarde
        filepath = self.data_dir / filename
        df.to_csv(filepath, index=False, encoding=CSV_CONFIG['encoding'])
        
        collector_logger.info(f"Saved {len(df)} analysis results to {filename}")
        return str(filepath)
    
    def update_url_status(self, domain, new_status, filename='urls_simple.csv'):
        """
        Mise à jour du statut d'une URL
        
        Args:
            domain: Domaine à mettre à jour
            new_status: Nouveau statut
            filename: Nom du fichier CSV
        """
        
        filepath = self.data_dir / filename
        
        if not filepath.exists():
            return
        
        try:
            df = pd.read_csv(filepath, encoding=CSV_CONFIG['encoding'])
            
            # Mise à jour du statut
            df.loc[df['domain'] == domain, 'status'] = new_status
            
            # Sauvegarde
            df.to_csv(filepath, index=False, encoding=CSV_CONFIG['encoding'])
            
            collector_logger.debug(f"Updated status for {domain} to {new_status}")
            
        except Exception as e:
            collector_logger.error(f"Error updating status for {domain}: {str(e)}")
    
    def get_statistics(self, filename='emails_found.csv'):
        """
        Calcul des statistiques sur un fichier CSV
        
        Args:
            filename: Nom du fichier CSV
            
        Returns:
            dict: Statistiques calculées
        """
        
        filepath = self.data_dir / filename
        
        if not filepath.exists():
            return {}
        
        try:
            df = pd.read_csv(filepath, encoding=CSV_CONFIG['encoding'])
            
            stats = {
                'total_sites': len(df),
                'sites_with_emails': len(df[df['email_count'] > 0]),
                'total_emails': df['email_count'].sum(),
                'success_rate': (len(df[df['email_count'] > 0]) / len(df) * 100) if len(df) > 0 else 0,
                'avg_emails_per_site': df['email_count'].mean() if len(df) > 0 else 0,
                'max_emails_site': df['email_count'].max() if len(df) > 0 else 0
            }
            
            return stats
            
        except Exception as e:
            collector_logger.error(f"Error calculating statistics: {str(e)}")
            return {}
    
    def export_to_excel(self, csv_filename='emails_found.csv', excel_filename=None):
        """
        Export CSV vers Excel
        
        Args:
            csv_filename: Nom du fichier CSV source
            excel_filename: Nom du fichier Excel de destination
            
        Returns:
            str: Chemin du fichier Excel créé
        """
        
        if not excel_filename:
            excel_filename = csv_filename.replace('.csv', '.xlsx')
        
        csv_filepath = self.data_dir / csv_filename
        excel_filepath = self.data_dir / excel_filename
        
        if not csv_filepath.exists():
            collector_logger.error(f"CSV file not found: {csv_filename}")
            return None
        
        try:
            df = pd.read_csv(csv_filepath, encoding=CSV_CONFIG['encoding'])
            
            # Export Excel
            with pd.ExcelWriter(excel_filepath, engine='openpyxl') as writer:
                df.to_excel(writer, sheet_name='Emails Data', index=False)
                
                # Ajout d'un onglet statistiques
                stats = self.get_statistics(csv_filename)
                if stats:
                    stats_df = pd.DataFrame([stats])
                    stats_df.to_excel(writer, sheet_name='Statistics', index=False)
            
            collector_logger.info(f"Exported {excel_filename} with {len(df)} rows")
            return str(excel_filepath)
            
        except Exception as e:
            collector_logger.error(f"Error exporting to Excel: {str(e)}")
            return None
    
    def deduplicate_csv(self, filename='urls_simple.csv'):
        """
        Déduplication d'un fichier CSV par domaine
        
        Args:
            filename: Nom du fichier CSV
            
        Returns:
            int: Nombre de doublons supprimés
        """
        
        filepath = self.data_dir / filename
        
        if not filepath.exists():
            return 0
        
        try:
            df = pd.read_csv(filepath, encoding=CSV_CONFIG['encoding'])
            original_count = len(df)
            
            # Déduplication par domaine
            df_dedup = df.drop_duplicates(subset=['domain'], keep='first')
            
            # Sauvegarde
            df_dedup.to_csv(filepath, index=False, encoding=CSV_CONFIG['encoding'])
            
            duplicates_removed = original_count - len(df_dedup)
            collector_logger.info(f"Removed {duplicates_removed} duplicates from {filename}")
            
            return duplicates_removed
            
        except Exception as e:
            collector_logger.error(f"Error deduplicating {filename}: {str(e)}")
            return 0
    
    def backup_file(self, filename):
        """
        Création d'une sauvegarde d'un fichier
        
        Args:
            filename: Nom du fichier à sauvegarder
            
        Returns:
            str: Chemin du fichier de sauvegarde
        """
        
        filepath = self.data_dir / filename
        
        if not filepath.exists():
            return None
        
        try:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            backup_filename = f"{filename.replace('.csv', '')}_backup_{timestamp}.csv"
            backup_filepath = self.data_dir / backup_filename
            
            # Copie du fichier
            import shutil
            shutil.copy2(filepath, backup_filepath)
            
            collector_logger.info(f"Created backup: {backup_filename}")
            return str(backup_filepath)
            
        except Exception as e:
            collector_logger.error(f"Error creating backup: {str(e)}")
            return None