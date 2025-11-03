"""
Main entry point for the LinkedIn Auto-Poster application.

This module provides:
- LinkedInPoster orchestrator class
- Main execution function for serverless deployment
- Vercel handler for cloud deployment
- Comprehensive logging setup
- Error handling and response formatting
"""

import json
import logging
from typing import Dict, Any
try:
    # Try relative imports first (when used as module)
    from .config import LinkedInConfig
    from .news_fetcher import NewsFetcher
    from .linkedin_client import LinkedInClient
    from .exceptions import ConfigurationError
except ImportError:
    # Fall back to absolute imports (when run directly)
    from config import LinkedInConfig
    from news_fetcher import NewsFetcher
    from linkedin_client import LinkedInClient
    from exceptions import ConfigurationError

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class LinkedInPoster:
    """Main LinkedIn posting orchestrator"""
    
    def __init__(self):
        """Initialize the LinkedIn poster with configuration and clients"""
        try:
            self.config = LinkedInConfig()
            self.news_fetcher = NewsFetcher(self.config)
            self.linkedin_client = LinkedInClient(self.config)
            logger.info("LinkedIn Poster initialized successfully")
        except ConfigurationError as e:
            logger.error(f"Configuration error: {e}")
            raise
        except Exception as e:
            logger.error(f"Initialization error: {e}")
            raise
    
    def post_top_tech_story(self) -> Dict[str, Any]:
        """
        Fetch and post top tech story using priority algorithm
        
        Returns:
            Dictionary with success status and relevant data
        """
        try:
            logger.info("Fetching top tech story using priority algorithm...")
            story_data = self.news_fetcher.fetch_top_tech_story()
            
            if not story_data:
                return {
                    'success': False,
                    'error': 'No suitable tech stories found'
                }
            
            logger.info(f"Selected story: {story_data.get('heading', 'Unknown')}")
            
            logger.info("Posting to LinkedIn...")
            post_urn = self.linkedin_client.post_content(story_data)
            
            if post_urn:
                # Extract numeric ID for public URL
                activity_id = post_urn.split(':')[-1]
                public_url = f"https://www.linkedin.com/feed/update/urn:li:activity:{activity_id}/"
                
                # Save the posted URL to prevent duplicates
                story_url = story_data.get('link_url')
                if story_url:
                    try:
                        # Import and use AIFetcher to save the URL
                        from ai_fetcher import AIFetcher
                        ai_fetcher = AIFetcher()
                        ai_fetcher._save_posted_url(story_url)
                        logger.info(f"💾 Saved posted URL to prevent duplicates: {story_url}")
                    except Exception as e:
                        logger.warning(f"Failed to save posted URL: {e}")
                
                return {
                    'success': True,
                    'post_urn': post_urn,
                    'public_url': public_url,
                    'story_title': story_data.get('heading'),
                    'story_url': story_url
                }
            else:
                return {
                    'success': False,
                    'error': 'Failed to post to LinkedIn'
                }
                
        except Exception as e:
            logger.error(f"Error in post_top_tech_story: {e}")
            return {
                'success': False,
                'error': str(e)
            }


def main():
    """Main execution function for serverless deployment"""
    try:
        poster = LinkedInPoster()
        result = poster.post_top_tech_story()
        
        if result['success']:
            logger.info(f"✅ Post successful: {result['public_url']}")
        else:
            logger.error(f"❌ Post failed: {result['error']}")
        
        print(json.dumps(result, indent=2))
        return result
        
    except Exception as e:
        error_result = {
            'success': False,
            'error': str(e)
        }
        logger.error(f"❌ Application error: {e}")
        print(json.dumps(error_result, indent=2))
        return error_result


def handler(event=None, context=None):
    """
    Vercel serverless handler
    
    Args:
        event: Vercel event object (unused)
        context: Vercel context object (unused)
        
    Returns:
        HTTP response dictionary
    """
    try:
        result = main()
        
        return {
            'statusCode': 200 if result['success'] else 500,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps(result)
        }
        
    except Exception as e:
        error_response = {
            'success': False,
            'error': str(e)
        }
        
        return {
            'statusCode': 500,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps(error_response)
        }


if __name__ == "__main__":
    main()