import pandas as pd
import csv
from pathlib import Path
from datetime import datetime
from config.settings import DATA_DIR, EXPORT_CONFIG
from src.utils.logger import collector_logger

class CSVManager:
    def __init__(self):
        self.data_dir = DATA_DIR
        collector_logger.info("CSVManager initialized")
        
    def _clean_dataframe(self, df):
        """Clean and standardize DataFrame content"""
        # Remove problematic characters
        text_columns = df.select_dtypes(include=['object']).columns
        for col in text_columns:
            df[col] = df[col].astype(str).apply(lambda x: x.strip().replace('\n', ' ').replace('\r', ' '))
        
        # Convert status to lowercase
        if 'status' in df.columns:
            df['status'] = df['status'].str.lower()
        
        # Ensure proper date format
        date_columns = ['collected_date', 'analyzed_date']
        for col in date_columns:
            if col in df.columns and df[col].notna().any():
                df[col] = pd.to_datetime(df[col]).dt.strftime('%Y-%m-%d %H:%M:%S')
        
        return df
    
    def save_collected_urls(self, urls_data, filename='urls_collected.csv'):
        """Save collected URLs with proper CSV handling"""
        
        if not urls_data:
            collector_logger.warning("No URLs data to save")
            return None
        
        filepath = self.data_dir / filename
        
        try:
            # Conversion en DataFrame
            df = pd.DataFrame(urls_data)
            
            # Ajout métadonnées
            df['collected_date'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            df['status'] = 'pending'  # Statut initial pour analyse
            df['analyzed_date'] = None  # Sera rempli lors de l'analyse
            
            # Nettoyage des données
            df = self._clean_dataframe(df)
            
            # Escape commas in text fields
            text_columns = ['title', 'snippet', 'source']
            for col in text_columns:
                if col in df.columns:
                    df[col] = df[col].astype(str).apply(lambda x: x.replace(',', ';'))
            
            # Réorganisation des colonnes
            columns_order = [
                'domain', 'url', 'title', 'source', 'status',
                'query', 'collected_date', 'status', 'analyzed_date',
                'cms_detected', 'frameworks_detected', 'ecommerce_platform',
                'analytics_tools', 'hosting_provider', 'tech_confidence_score'
            ]
            df = df.reindex(columns=[col for col in columns_order if col in df.columns])
            
            # Sauvegarde avec gestion mode append/create
            if filepath.exists():
                # Mode append si fichier existe
                df.to_csv(
                    filepath, 
                    mode='a', 
                    header=False, 
                    index=False, 
                    encoding='utf-8', 
                    sep=EXPORT_CONFIG['csv_delimiter']
                )
                collector_logger.info(f"Added {len(df)} URLs to {filename}")
            else:
                # Création nouveau fichier
                df.to_csv(
                    filepath, 
                    index=False, 
                    encoding='utf-8', 
                    sep=EXPORT_CONFIG['csv_delimiter']
                )
                collector_logger.info(f"Created {filename} with {len(df)} URLs")
            
            return filepath
            
        except Exception as e:
            collector_logger.error(f"Error saving {filename}: {str(e)}")
            return None
    
    def load_urls_to_analyze(self, filename='urls_collected.csv', status_filter='pending', limit=None):
        """
        Charge les URLs à analyser depuis CSV avec filtres
        
        Args:
            filename: Nom du fichier source
            status_filter: Filtre sur le statut ('pending', 'analyzed', etc.)
            limit: Nombre max d'URLs à charger (None = tout)
        
        Returns:
            Liste de dictionnaires avec les URLs
        """
        
        filepath = self.data_dir / filename
        
        if not filepath.exists():
            collector_logger.warning(f"File {filename} not found")
            return []
        
        try:
            # Chargement avec chunking pour gros fichiers
            df = pd.read_csv(
                filepath, 
                encoding='utf-8', 
                sep=EXPORT_CONFIG['csv_delimiter']
            )
            
            # Filtrage par statut si spécifié
            if status_filter:
                df = df[df['status'] == status_filter]
            
            # Limitation du nombre si spécifié
            if limit and len(df) > limit:
                df = df.head(limit)
            
            collector_logger.info(f"Loaded {len(df)} URLs from {filename}")
            
            # Conversion en liste de dicts
            return df.to_dict('records')
            
        except Exception as e:
            collector_logger.error(f"Error loading {filename}: {str(e)}")
            return []
    
    def update_url_status(self, domain, new_status, filename='urls_collected.csv', **kwargs):
        """
        Met à jour le statut d'une URL spécifique
        
        Args:
            domain: Domaine à mettre à jour
            new_status: Nouveau statut
            filename: Fichier à modifier
            **kwargs: Champs additionnels à mettre à jour
        """
        
        filepath = self.data_dir / filename
        
        if not filepath.exists():
            collector_logger.warning(f"File {filename} not found for status update")
            return False
        
        try:
            # Chargement
            df = pd.read_csv(filepath, encoding='utf-8', sep=EXPORT_CONFIG['csv_delimiter'])
            
            # Mise à jour du statut
            mask = df['domain'] == domain
            if mask.any():
                df.loc[mask, 'status'] = new_status
                df.loc[mask, 'analyzed_date'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                
                # Mise à jour champs additionnels
                for field, value in kwargs.items():
                    if field in df.columns:
                        df.loc[mask, field] = value
                
                # Sauvegarde
                df.to_csv(filepath, index=False, encoding='utf-8', sep=EXPORT_CONFIG['csv_delimiter'])
                
                collector_logger.info(f"Updated status for {domain}: {new_status}")
                return True
            else:
                collector_logger.warning(f"Domain {domain} not found in {filename}")
                return False
            
        except Exception as e:
            collector_logger.error(f"Error updating status for {domain}: {str(e)}")
            return False
    
    def get_statistics(self, filename='urls_collected.csv'):
        """
        Génère des statistiques sur les données collectées
        
        Returns:
            Dictionnaire avec les statistiques
        """
        
        filepath = self.data_dir / filename
        
        if not filepath.exists():
            return {}
        
        try:
            df = pd.read_csv(filepath, encoding='utf-8', sep=EXPORT_CONFIG['csv_delimiter'])
            
            stats = {
                'total_urls': len(df),
                'unique_domains': df['domain'].nunique(),
                'status_counts': df['status'].value_counts().to_dict(),
                'source_counts': df['source'].value_counts().to_dict(),
            }
            
            # Statistiques par TLD
            tld_counts = {}
            for domain in df['domain'].unique():
                if '.co.uk' in domain:
                    tld = '.co.uk'
                elif '.org.uk' in domain:
                    tld = '.org.uk'
                elif '.ltd.uk' in domain:
                    tld = '.ltd.uk'
                elif '.plc.uk' in domain:
                    tld = '.plc.uk'
                else:
                    tld = 'autres'
                
                tld_counts[tld] = tld_counts.get(tld, 0) + 1
            
            stats['tld_counts'] = tld_counts
            
            return stats
            
        except Exception as e:
            collector_logger.error(f"Error generating statistics: {str(e)}")
            return {}
    
    def _clean_dataframe(self, df):
        """
        Nettoie le DataFrame des données collectées
        
        Args:
            df: DataFrame à nettoyer
            
        Returns:
            DataFrame nettoyé
        """
        
        # Suppression des doublons exacts
        df = df.drop_duplicates()
        
        # Nettoyage des URLs (suppression espaces, etc.)
        if 'url' in df.columns:
            df['url'] = df['url'].str.strip()
        
        # Nettoyage des titres
        if 'title' in df.columns:
            df['title'] = df['title'].str.strip()
            # Limitation longueur titre
            df['title'] = df['title'].str[:200]
        
        # Nettoyage des snippets
        if 'snippet' in df.columns:
            df['snippet'] = df['snippet'].str.strip()
            # Limitation longueur snippet
            df['snippet'] = df['snippet'].str[:500]
        
        return df
    
    def export_to_excel(self, input_filename='urls_collected.csv', output_filename='uk_market_export.xlsx'):
        """
        Exporte les données CSV vers Excel avec formatting
        
        Args:
            input_filename: Fichier CSV source
            output_filename: Fichier Excel de sortie
        """
        
        try:
            # Chargement du CSV
            filepath = self.data_dir / input_filename
            
            if not filepath.exists():
                collector_logger.error(f"Input file {input_filename} not found")
                return None
            
            df = pd.read_csv(filepath, encoding='utf-8', sep=EXPORT_CONFIG['csv_delimiter'])
            
            # Export vers Excel
            output_path = self.data_dir / output_filename
            
            with pd.ExcelWriter(
                output_path, 
                engine=EXPORT_CONFIG['excel_engine']
            ) as writer:
                
                # Sheet principal avec toutes les données
                df.to_excel(writer, sheet_name='All_URLs', index=False)
                
                # Sheet filtré par statut analysé
                analyzed_df = df[df['status'] == 'analyzed']
                if not analyzed_df.empty:
                    analyzed_df.to_excel(writer, sheet_name='Analyzed', index=False)
                
                # Sheet des statistiques
                stats = self.get_statistics(input_filename)
                if stats:
                    stats_df = pd.DataFrame([stats])
                    stats_df.to_excel(writer, sheet_name='Statistics', index=False)
            
            collector_logger.info(f"Excel export completed: {output_filename}")
            return output_path
            
        except Exception as e:
            collector_logger.error(f"Error exporting to Excel: {str(e)}")
            return None
    
    def clean_and_deduplicate(self, filename='urls_collected.csv'):
        """
        Nettoie et déduplique un fichier CSV existant
        
        Args:
            filename: Fichier à nettoyer
        """
        
        filepath = self.data_dir / filename
        
        if not filepath.exists():
            collector_logger.warning(f"File {filename} not found for cleaning")
            return False
        
        try:
            # Chargement
            df = pd.read_csv(filepath, encoding='utf-8', sep=EXPORT_CONFIG['csv_delimiter'])
            
            original_count = len(df)
            
            # Nettoyage
            df = self._clean_dataframe(df)
            
            # Déduplication par domaine (garde le premier)
            df = df.drop_duplicates(subset=['domain'], keep='first')
            
            final_count = len(df)
            removed_count = original_count - final_count
            
            # Sauvegarde
            df.to_csv(filepath, index=False, encoding='utf-8', sep=EXPORT_CONFIG['csv_delimiter'])
            
            collector_logger.info(f"Cleaned {filename}: {removed_count} duplicates removed ({final_count} URLs remaining)")
            
            return True
            
        except Exception as e:
            collector_logger.error(f"Error cleaning {filename}: {str(e)}")
            return False