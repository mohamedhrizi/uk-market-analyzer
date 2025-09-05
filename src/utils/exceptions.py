"""
Custom exceptions for the UK Market Analyzer
"""

class APIError(Exception):
    """Raised when an API request fails"""
    pass

class ScrapingError(Exception):
    """Raised when web scraping fails"""
    pass

class StorageError(Exception):
    """Raised when data storage operations fail"""
    pass

class ValidationError(Exception):
    """Raised when data validation fails"""
    pass

class RateLimitError(Exception):
    """Raised when API rate limits are exceeded"""
    pass

class CaptchaError(Exception):
    """Raised when a CAPTCHA is encountered"""
    pass
