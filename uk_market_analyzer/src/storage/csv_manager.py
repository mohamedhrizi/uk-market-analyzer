__all__ = ["CSVManager"]
# src/storage/csv_manager.py
import pandas as pd
from pathlib import Path
from datetime import datetime
from config.settings import DATA_DIR, EXPORT_CONFIG
from src.utils.logger import collector_logger

class CSVManager:
    def __init__(self):
        self.data_dir = DATA_DIR

    def save_collected_urls(self, urls_data, filename='urls_collected.csv'):
        filepath = self.data_dir / filename
        try:
            df = pd.DataFrame(urls_data)
            df['collected_date'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            df['status'] = 'pending'
            columns_order = ['domain', 'url', 'title', 'source', 'query', 'collected_date', 'status']
            df = df.reindex(columns=[col for col in columns_order if col in df.columns])
            if filepath.exists():
                df.to_csv(filepath, mode='a', header=False, index=False,
                          encoding='utf-8', sep=EXPORT_CONFIG['csv_delimiter'])
            else:
                df.to_csv(filepath, index=False, encoding='utf-8',
                          sep=EXPORT_CONFIG['csv_delimiter'])
            return filepath
        except Exception as e:
            collector_logger.error(f"❌ Erreur sauvegarde {filename}: {str(e)}")
            return None

    def load_urls_to_analyze(self, filename='urls_collected.csv', status_filter='pending'):
        filepath = self.data_dir / filename
        if not filepath.exists():
            return []
        try:
            df = pd.read_csv(filepath, encoding='utf-8', sep=EXPORT_CONFIG['csv_delimiter'])
            if status_filter:
                df = df[df['status'] == status_filter]
            return df.to_dict('records')
        except Exception as e:
            collector_logger.error(f"❌ Erreur chargement {filename}: {str(e)}")
            return []

    def update_url_status(self, domain, new_status, filename='urls_collected.csv'):
        filepath = self.data_dir / filename
        if not filepath.exists():
            return False
        try:
            df = pd.read_csv(filepath, encoding='utf-8')
            df.loc[df['domain'] == domain, 'status'] = new_status
            df.loc[df['domain'] == domain, 'updated_date'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            df.to_csv(filepath, index=False, encoding='utf-8')
            return True
        except Exception as e:
            collector_logger.error(f"❌ Erreur mise à jour statut {domain}: {str(e)}")
            return False
