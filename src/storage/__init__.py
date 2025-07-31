# ===== src/storage/__init__.py =====
"""
Modules de stockage et gestion des données

Contient les gestionnaires pour:
- CSV: Sauvegarde et chargement des données
- Excel: Export vers fichiers Excel
"""

from .csv_manager import CSVManager

__all__ = [
    'CSVManager'
]