# fix_csv_permanent.py - Réparation définitive CSV
import pandas as pd
from pathlib import Path

def fix_csv_once_and_for_all():
    """Répare le CSV une fois pour toutes"""
    
    print("🔧 RÉPARATION DÉFINITIVE CSV")
    print("=" * 50)
    
    csv_file = Path("data/urls_collected.csv")
    backup_file = Path("data/urls_collected_backup.csv")
    
    if not csv_file.exists():
        print(f"❌ Fichier {csv_file} non trouvé")
        return False
    
    try:
        # Backup
        import shutil
        shutil.copy(csv_file, backup_file)
        print(f"✅ Backup: {backup_file}")
        
        # Lecture avec gestion d'erreurs
        df = pd.read_csv(csv_file, encoding='utf-8', on_bad_lines='skip')
        print(f"📊 Lignes lues: {len(df)}")
        
        # Nettoyage des colonnes
        expected_columns = [
            'domain', 'url', 'title', 'snippet', 'source', 
            'query', 'collected_date', 'status'
        ]
        
        # Garde seulement colonnes valides
        df = df[[col for col in expected_columns if col in df.columns]]
        
        # Complète colonnes manquantes
        for col in expected_columns:
            if col not in df.columns:
                if col == 'status':
                    df[col] = 'pending'
                elif col == 'collected_date':
                    df[col] = '2025-08-06 17:00:00'
                else:
                    df[col] = ''
        
        # Supprime doublons par domaine
        df = df.drop_duplicates(subset=['domain'], keep='first')
        
        # Réorganise colonnes dans bon ordre
        df = df[expected_columns]
        
        # Sauvegarde propre
        df.to_csv(csv_file, index=False, encoding='utf-8')
        
        print(f"✅ CSV réparé: {len(df)} lignes propres")
        print(f"📋 Colonnes: {list(df.columns)}")
        
        # Vérification finale
        df_test = pd.read_csv(csv_file)
        print(f"🧪 Test lecture: {len(df_test)} lignes OK")
        
        return True
        
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return False

if __name__ == '__main__':
    fix_csv_once_and_for_all()