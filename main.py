# main.py
"""
UK Market Analyzer - Point d'entrée principal

Lancement rapide du système d'analyse de marché UK
"""

import sys
from pathlib import Path

# Ajout du répertoire racine au path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def main():
    """Point d'entrée principal"""
    
    print("🎯 UK Market Analyzer - Version 2.0")
    print("=" * 50)
    print()
    print("📋 Commandes disponibles:")
    print("  python cli_simple.py test                    # Test rapide")
    print("  python cli_simple.py collect --limit 1000    # Collecte URLs")
    print("  python cli_simple.py analyze --limit 500     # Analyse emails")
    print("  python cli_simple.py stats                   # Statistiques")
    print("  python cli_simple.py export                  # Export Excel")
    print()
    print("💡 Pour commencer:")
    print("  1. Configurez vos clés API dans .env")
    print("  2. Lancez: python cli_simple.py test")
    print("  3. Puis: python cli_simple.py collect --limit 1000")
    print()
    print("📖 Documentation: README.md")

if __name__ == '__main__':
    main()
