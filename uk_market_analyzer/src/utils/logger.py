import logging, sys
from config.settings import LOGS_DIR



def setup_logger(name, log_file, level=logging.INFO):
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    # Use UTF-8 encoding for file handler to support emojis and special chars
    fh = logging.FileHandler(log_file, encoding='utf-8')
    ch = logging.StreamHandler(sys.stdout)
    fh.setFormatter(formatter)
    ch.setFormatter(formatter)

    logger = logging.getLogger(name)
    logger.setLevel(level)
    # Avoid duplicate handlers
    if not logger.handlers:
        logger.addHandler(fh)
        logger.addHandler(ch)
    return logger

collector_logger = setup_logger('collector', LOGS_DIR / 'collector.log')
error_logger = setup_logger('errors', LOGS_DIR / 'errors.log', logging.ERROR)
