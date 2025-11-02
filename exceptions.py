"""
Custom exception classes for the LinkedIn Auto-Poster application.

This module defines specific exceptions for different error scenarios:
- ConfigurationError: For missing or invalid configuration
- LinkedInAPIError: For LinkedIn API-related failures  
- NewsSourceError: For news source API failures
"""


class ConfigurationError(Exception):
    """Raised when configuration is invalid or missing"""
    pass


class LinkedInAPIError(Exception):
    """Raised when LinkedIn API calls fail"""
    pass


class NewsSourceError(Exception):
    """Raised when news source API calls fail"""
    pass