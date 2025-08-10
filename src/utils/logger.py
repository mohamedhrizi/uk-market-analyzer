# src/utils/logger.py
"""
Système de logging centralisé pour UK Market Analyzer
"""

import logging
import sys
from pathlib import Path
from config.settings import LOGGING_CONFIG

def setup_logger(name, log_file, level=logging.INFO):
    """
    Configure un logger avec handlers fichier et console
    
    Args:
        name: Nom du logger
        log_file: Chemin du fichier de log
        level: Niveau de log
    
    Returns:
        Logger configuré
    """
    
    # Création du dossier de logs si nécessaire
    log_file.parent.mkdir(parents=True, exist_ok=True)
    
    # Formatter avec timestamp détaillé
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Handler fichier avec encoding UTF-8
    file_handler = logging.FileHandler(log_file, encoding='utf-8')
    file_handler.setFormatter(formatter)
    file_handler.setLevel(level)
    
    # Handler console avec couleurs
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    console_handler.setLevel(level)
    
    # Configuration du logger
    logger = logging.getLogger(name)
    logger.setLevel(level)
    
    # Éviter duplication des handlers
    if not logger.handlers:
        logger.addHandler(file_handler)
        logger.addHandler(console_handler)
    
    return logger

# Loggers principaux
collector_logger = setup_logger('collector', LOGGING_CONFIG['collector_log'])
analyzer_logger = setup_logger('analyzer', LOGGING_CONFIG['analyzer_log'])
error_logger = setup_logger('errors', LOGGING_CONFIG['error_log'], logging.ERROR)

# Logger de debug pour développement
debug_logger = setup_logger('debug', Path(LOGGING_CONFIG['collector_log'].parent / 'debug.log'), logging.DEBUG)

def log_performance(operation, duration, count=None, success_rate=None):
    """
    Log de performance standardisé
    
    Args:
        operation: Nom de l'opération
        duration: Durée en secondes
        count: Nombre d'éléments traités
        success_rate: Taux de succès (0-100)
    """
    message = f"PERFORMANCE - {operation}: {duration:.2f}s"
    
    if count is not None:
        message += f" | {count} éléments"
        if duration > 0:
            rate = count / duration
            message += f" | {rate:.1f} éléments/s"
    
    if success_rate is not None:
        message += f" | {success_rate:.1f}% succès"
    
    collector_logger.info(message)

def log_batch_progress(batch_num, total_batches, current_count, total_count):
    """
    Log de progression pour les traitements par batch
    
    Args:
        batch_num: Numéro du batch actuel
        total_batches: Nombre total de batches
        current_count: Nombre d'éléments traités dans ce batch
        total_count: Nombre total d'éléments
    """
    progress = (batch_num / total_batches) * 100
    message = f"BATCH {batch_num}/{total_batches} ({progress:.1f}%) | {current_count}/{total_count} éléments"
    collector_logger.info(message)