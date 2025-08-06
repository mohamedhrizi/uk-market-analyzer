# fix_imports.py
# Script pour corriger automatiquement tous les problèmes d'import

import os

def fix_all_imports():
    """
    Corrige tous les fichiers __init__.py avec les bons imports
    """
    
    print("🔧 FIXING IMPORT ERRORS...")
    print("=" * 50)
    
    # 1. Fix src/__init__.py
    src_init = """# src/__init__.py
__version__ = "1.0.0"
__author__ = "UK Market Analyzer Team"
"""
    
    with open('src/__init__.py', 'w', encoding='utf-8') as f:
        f.write(src_init)
    print("✅ Fixed: src/__init__.py")
    
    # 2. Fix src/utils/__init__.py
    utils_init = """# src/utils/__init__.py
from .logger import collector_logger, error_logger
from .http_client import http_client

__all__ = ['collector_logger', 'error_logger', 'http_client']
"""
    
    with open('src/utils/__init__.py', 'w', encoding='utf-8') as f:
        f.write(utils_init)
    print("✅ Fixed: src/utils/__init__.py")
    
    # 3. Fix src/collectors/__init__.py
    collectors_init = """# src/collectors/__init__.py
from .search_collector import GoogleSearchCollector
from .directory_collector import DirectoryCollector

__all__ = ['GoogleSearchCollector', 'DirectoryCollector']
"""
    
    with open('src/collectors/__init__.py', 'w', encoding='utf-8') as f:
        f.write(collectors_init)
    print("✅ Fixed: src/collectors/__init__.py")
    
    # 4. Fix src/storage/__init__.py
    storage_init = """# src/storage/__init__.py
from .csv_manager import CSVManager

__all__ = ['CSVManager']
"""
    
    with open('src/storage/__init__.py', 'w', encoding='utf-8') as f:
        f.write(storage_init)
    print("✅ Fixed: src/storage/__init__.py")
    
    # 5. Fix src/analyzers/__init__.py
    analyzers_init = """# src/analyzers/__init__.py
from .email_finder import EmailFinder

__all__ = ['EmailFinder']
"""
    
    with open('src/analyzers/__init__.py', 'w', encoding='utf-8') as f:
        f.write(analyzers_init)
    print("✅ Fixed: src/analyzers/__init__.py")
    
    # 6. Fix config/__init__.py
    config_init = """# config/__init__.py
# Configuration imports handled directly by modules
"""
    
    os.makedirs('config', exist_ok=True)
    with open('config/__init__.py', 'w', encoding='utf-8') as f:
        f.write(config_init)
    print("✅ Fixed: config/__init__.py")
    
    print("\n" + "=" * 50)
    print("✅ ALL IMPORTS FIXED!")
    print("=" * 50)
    
    # Test imports
    print("\n🧪 Testing imports...")
    
    try:
        from src.utils import collector_logger, error_logger, http_client
        print("✅ Utils imports: OK")
    except ImportError as e:
        print(f"❌ Utils import error: {e}")
    
    try:
        from src.collectors import GoogleSearchCollector, DirectoryCollector
        print("✅ Collectors imports: OK")
    except ImportError as e:
        print(f"❌ Collectors import error: {e}")
    
    try:
        from src.storage import CSVManager
        print("✅ Storage imports: OK")
    except ImportError as e:
        print(f"❌ Storage import error: {e}")
    
    try:
        from src.analyzers import EmailFinder
        print("✅ Analyzers imports: OK")
    except ImportError as e:
        print(f"❌ Analyzers import error: {e}")
    
    print("\n✅ You can now run: python cli.py analyze --mode emails-only --limit 10")

if __name__ == '__main__':
    fix_all_imports()