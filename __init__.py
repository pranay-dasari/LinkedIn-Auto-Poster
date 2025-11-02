"""
LinkedIn Auto-Poster - Production Ready Package

A modular, serverless-optimized LinkedIn posting system with priority news sources,
AI-powered content generation, and robust error handling.

Main Components:
- config: Configuration management and constants
- api_client: Base HTTP client with retry logic
- llm_content_generator: Claude Sonnet API integration
- news_fetcher: Multi-source news aggregation with priority ranking
- linkedin_client: LinkedIn API operations
- main: Application orchestrator and entry point
"""

from .main import LinkedInPoster, main, handler
from .config import LinkedInConfig
from .exceptions import ConfigurationError, LinkedInAPIError, NewsSourceError

__version__ = "2.0.0"
__author__ = "LinkedIn Auto-Poster Team"

__all__ = [
    'LinkedInPoster',
    'main', 
    'handler',
    'LinkedInConfig',
    'ConfigurationError',
    'LinkedInAPIError', 
    'NewsSourceError'
]