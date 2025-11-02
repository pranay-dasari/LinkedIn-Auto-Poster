"""
Configuration management for API keys, URLs, constants, and news source priorities.

This module handles:
- Environment variable loading and validation (LinkedInConfig class)
- API endpoints and timeouts
- Tech keywords for content filtering
- News source priority ranking system
- All application constants
"""

import os
import logging
from typing import Dict
from dotenv import load_dotenv
try:
    from .exceptions import ConfigurationError
except ImportError:
    from exceptions import ConfigurationError

logger = logging.getLogger(__name__)

# API Endpoints
HACKER_NEWS_TOP_STORIES_URL = "https://hacker-news.firebaseio.com/v0/topstories.json"
HACKER_NEWS_ITEM_URL = "https://hacker-news.firebaseio.com/v0/item/{}.json"
NEWSAPI_URL = "https://newsdata.io/api/1/news"  # Updated to use NewsData.io
ARXIV_API_URL = "http://export.arxiv.org/api/query"
GITHUB_SEARCH_URL = "https://api.github.com/search/repositories"
PRODUCTHUNT_GRAPHQL_URL = "https://api.producthunt.com/v2/api/graphql"
LINKEDIN_TOKEN_URL = "https://www.linkedin.com/oauth/v2/accessToken"
LINKEDIN_UGC_URL = "https://api.linkedin.com/v2/ugcPosts"
# Comment functionality removed for simplification
LINKEDIN_ASSETS_URL = "https://api.linkedin.com/v2/assets?action=registerUpload"

# Request timeouts
REQUEST_TIMEOUT = 30
UPLOAD_TIMEOUT = 60

# Retry configuration
MAX_RETRIES = 3
RETRY_DELAY = 5  # seconds

# News source priority ranking (lower number = higher priority)
NEWS_SOURCE_PRIORITIES = {
    'ai_digest': 1,  # New targeted AI fetcher (highest priority)
    'newsapi': 2,
    'arxiv': 3, 
    'github': 4,
    'producthunt': 5,
    'hackernews': 6  # fallback
}

# Tech keywords for content filtering, scoring, and dynamic hashtags
TECH_KEYWORDS = [
    'ai', 'artificial intelligence', 'machine learning', 'llm', 'neural network',
    'deep learning', 'transformer', 'research paper', 'open source', 'release',
    'software', 'update', 'product', 'launch', 'programming', 'tool', 'startup',
    'research', 'blockchain', 'cloud', 'devops', 'coding', 'developer',
    'api', 'framework', 'library', 'database', 'security', 'automation',
    'TechNews', 'AIUpdates'
]

# Minimum relevance score for story selection
MIN_RELEVANCE_SCORE = 2

# Dynamic post generation configuration
DYNAMIC_POST_EMOJIS = ['🚀', '💡', '🔥', '🌟', '⚡', '📈', '🛠️', '🎯', '🤖', '📱']
DEFAULT_IMAGES_FOLDER = "images"

# Random image configuration
ENABLE_RANDOM_IMAGES = True  # Set to False to disable random image selection
MAX_IMAGE_SIZE_MB = 20  # Maximum image size in MB for LinkedIn upload
SUPPORTED_IMAGE_FORMATS = ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp']


class LinkedInConfig:
    """Configuration management with validation"""
    
    def __init__(self):
        load_dotenv()
        self._validate_and_load()
    
    def _validate_and_load(self) -> None:
        """Validate and load configuration from environment"""
        required_vars = [
            'CLIENT_ID', 'CLIENT_SECRET', 'ACCESS_TOKEN', 'PERSON_ID',
            'NEWSAPI_KEY', 'PRODUCTHUNT_TOKEN'
        ]
        missing_vars = []
        
        for var in required_vars:
            value = os.getenv(var)
            if not value or value.strip() == '':
                missing_vars.append(var)
        
        if missing_vars:
            raise ConfigurationError(
                f"Missing required environment variables: {', '.join(missing_vars)}"
            )
        
        self.client_id = os.getenv('CLIENT_ID').strip()
        self.client_secret = os.getenv('CLIENT_SECRET').strip()
        self.access_token = os.getenv('ACCESS_TOKEN').strip()
        self.refresh_token = os.getenv('REFRESH_TOKEN', '').strip()
        self.person_id = os.getenv('PERSON_ID').strip()
        self.newsapi_key = os.getenv('NEWSAPI_KEY', '').strip()
        self.producthunt_token = os.getenv('PRODUCTHUNT_TOKEN', '').strip()
        
        if not self.person_id.startswith('urn:li:person:'):
            raise ConfigurationError(
                f"Invalid PERSON_ID format. Expected 'urn:li:person:...', got: {self.person_id}"
            )
        
        logger.info("Configuration loaded and validated successfully")
    
    def update_tokens(self, access_token: str, refresh_token: str = None) -> None:
        """Update tokens in memory"""
        self.access_token = access_token
        if refresh_token:
            self.refresh_token = refresh_token
        logger.info("Tokens updated in configuration")