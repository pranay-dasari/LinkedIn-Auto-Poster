"""
Fetches top tech stories from priority sources with fallback to Hacker News.

This module provides:
- NewsFetcher class with priority-based news aggregation
- Integration with multiple news sources (NewsAPI, arXiv, GitHub, Product Hunt)
- Intelligent story scoring and selection
- Hacker News fallback mechanism
- LLM content generation integration
"""

import logging
from datetime import datetime, timedelta, timezone
from typing import Dict, List, Optional
from bs4 import BeautifulSoup
try:
    from .api_client import APIClient
    from .config import (
        LinkedInConfig, NEWS_SOURCE_PRIORITIES, MIN_RELEVANCE_SCORE, TECH_KEYWORDS,
        NEWSAPI_URL, ARXIV_API_URL, GITHUB_SEARCH_URL, PRODUCTHUNT_GRAPHQL_URL,
        HACKER_NEWS_TOP_STORIES_URL, HACKER_NEWS_ITEM_URL
    )
    from .llm_content_generator import LLMContentGenerator
    from .formats import generate_hashtags
except ImportError:
    from api_client import APIClient
    from config import (
        LinkedInConfig, NEWS_SOURCE_PRIORITIES, MIN_RELEVANCE_SCORE, TECH_KEYWORDS,
        NEWSAPI_URL, ARXIV_API_URL, GITHUB_SEARCH_URL, PRODUCTHUNT_GRAPHQL_URL,
        HACKER_NEWS_TOP_STORIES_URL, HACKER_NEWS_ITEM_URL
    )
    from llm_content_generator import LLMContentGenerator
    from formats import generate_hashtags

logger = logging.getLogger(__name__)


class NewsFetcher(APIClient):
    """News fetching client with priority algorithm and LLM integration"""
    
    def __init__(self, config: LinkedInConfig):
        self.llm_generator = LLMContentGenerator()
        self.config = config
    
    def fetch_top_tech_story(self, limit: int = 10) -> Optional[Dict]:
        """
        Fetch the top tech story using priority algorithm, fallback to Hacker News
        
        Args:
            limit: Maximum number of stories to fetch per source
            
        Returns:
            Formatted story data for LinkedIn posting or None if no stories found
        """
        yesterday = (datetime.now(timezone.utc) - timedelta(days=1)).strftime('%Y-%m-%d')
        candidates = []
        
        # Fetch from priority sources in order
        priority_sources = self._get_priority_sources(yesterday, limit)
        
        for source_name, source_candidates in priority_sources:
            logger.info(f"Fetching from {source_name} (priority {NEWS_SOURCE_PRIORITIES.get(source_name, 99)})")
            
            for item in source_candidates:
                # Ensure title and summary are not None before concatenation
                title = item.get('title', '') or ''
                summary = item.get('summary', '') or ''
                score = self._calculate_relevance_score(title + ' ' + summary)
                if score >= MIN_RELEVANCE_SCORE:
                    item['score'] = score
                    item['source'] = source_name
                    candidates.append(item)
            
            # Early stop if enough high-quality candidates found
            if len(candidates) >= 3:
                logger.info(f"Found {len(candidates)} candidates, stopping early")
                break
        
        if candidates:
            # Sort by score desc and pick top
            candidates.sort(key=lambda x: x['score'], reverse=True)
            best_item = candidates[0]
            logger.info(f"Selected priority story: {best_item['title']} (score: {best_item['score']}, source: {best_item.get('source', 'unknown')})")
        else:
            # Fallback to Hacker News
            logger.info("No priority candidates found, falling back to Hacker News")
            hn_story = self._fetch_hackernews_fallback(limit)
            if not hn_story:
                return None
            best_item = hn_story
            logger.info(f"Selected fallback HN story: {best_item['title']}")
        
        title = best_item.get('title', 'Tech News Update')
        url = best_item.get('url', '')
        logger.info(f"Formatting story - Title: {title}, URL: {url}")
        return self._format_story_for_linkedin(title, url)
    
    def _get_priority_sources(self, yesterday: str, limit: int) -> List[tuple]:
        """
        Get news sources using targeted AI fetcher
        
        Args:
            yesterday: Date string for filtering
            limit: Number of items per source
            
        Returns:
            List of (source_name, candidates) tuples in priority order
        """
        try:
            # Import and use the new AI fetcher
            from ai_fetcher import AIFetcher
            from datetime import datetime, timedelta
            
            # Convert yesterday string to datetime
            yesterday_dt = datetime.now() - timedelta(days=1)
            
            # Initialize AI fetcher
            ai_fetcher = AIFetcher()
            
            # Get targeted AI/tech items
            ai_items = ai_fetcher.get_daily_sources(yesterday_dt, limit=limit*2)  # Get more for filtering
            
            # Convert to expected format
            candidates = []
            for item in ai_items:
                candidates.append({
                    'title': item['title'],
                    'url': item['link'],
                    'summary': item['summary'],
                    'published_date': item['date']
                })
            
            # Return as single high-priority source
            return [('ai_digest', candidates)]
            
        except Exception as e:
            logger.error(f"❌ AI fetcher failed: {e}, falling back to old sources")
            
            # Fallback to old sources if AI fetcher fails
            sources = [
                ('newsapi', self._fetch_newsapi(yesterday, limit)),
                ('arxiv', self._fetch_arxiv(yesterday, limit)),
                ('github', self._fetch_github(yesterday, limit)),
                ('producthunt', self._fetch_producthunt(yesterday, limit))
            ]
            
            # Sort by priority (lower number = higher priority)
            return sorted(sources, key=lambda x: NEWS_SOURCE_PRIORITIES.get(x[0], 99))
    
    def _fetch_newsapi(self, yesterday: str, limit: int) -> List[Dict]:
        """Fetch from NewsData.io API"""
        params = {
            'q': 'AI',
            'language': 'en',
            'apikey': self.config.newsapi_key,
            'size': limit,
            'category': 'technology'
        }
        try:
            response = self.make_request('GET', NEWSAPI_URL, params=params)
            response.raise_for_status()
            data = response.json()
            
            # Check if response has expected structure for NewsData.io
            if 'results' not in data:
                logger.warning(f"NewsAPI fetch failed: Unexpected response structure - {data}")
                return []
                
            articles = data.get('results', [])
            return [
                {
                    'title': a.get('title', ''), 
                    'url': a.get('link', ''), 
                    'summary': a.get('description', ''), 
                    'published_date': a.get('pubDate', '')
                } 
                for a in articles if a.get('title') and a.get('link')
            ]
        except Exception as e:
            logger.warning(f"NewsAPI fetch failed: {e}")
            return []
    
    def _fetch_arxiv(self, yesterday: str, limit: int) -> List[Dict]:
        """Fetch from arXiv API"""
        query = f'search_query=cat:cs.AI+AND+submittedDate:[{yesterday}000000 TO {datetime.now(timezone.utc).strftime("%Y-%m-%d")}235959]&start=0&max_results={limit}&sortBy=submittedDate&sortOrder=descending'
        url = f"{ARXIV_API_URL}?{query}"
        try:
            response = self.make_request('GET', url)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, 'xml')
            entries = soup.find_all('entry')
            return [
                {
                    'title': e.find('title').text if e.find('title') else '', 
                    'url': e.find('id').text if e.find('id') else '', 
                    'summary': e.find('summary').text if e.find('summary') else '', 
                    'published_date': e.find('published').text if e.find('published') else ''
                } 
                for e in entries if e.find('title') and e.find('id')
            ]
        except Exception as e:
            logger.warning(f"arXiv fetch failed: {e}")
            return []
    
    def _fetch_github(self, yesterday: str, limit: int) -> List[Dict]:
        """Fetch from GitHub API"""
        params = {
            'q': f'AI OR open source OR neural networks created:>{yesterday}',
            'sort': 'stars',
            'order': 'desc',
            'per_page': limit
        }
        headers = {'Accept': 'application/vnd.github.v3+json'}
        try:
            response = self.make_request('GET', GITHUB_SEARCH_URL, headers=headers, params=params)
            response.raise_for_status()
            repos = response.json().get('items', [])
            return [
                {
                    'title': r['full_name'], 
                    'url': r['html_url'], 
                    'summary': r.get('description', ''), 
                    'published_date': r['created_at']
                } 
                for r in repos
            ]
        except Exception as e:
            logger.warning(f"GitHub fetch failed: {e}")
            return []
    
    def _fetch_producthunt(self, yesterday: str, limit: int) -> List[Dict]:
        """Fetch from Product Hunt GraphQL API"""
        query = {
            "query": """
            query { 
                posts(first: %d, order: NEWEST) { 
                    edges { 
                        node { 
                            id name tagline url votesCount 
                        } 
                    } 
                } 
            }
            """ % limit
        }
        headers = {
            'Authorization': f'Bearer {self.config.producthunt_token}',
            'Content-Type': 'application/json'
        }
        try:
            response = self.make_request('POST', PRODUCTHUNT_GRAPHQL_URL, headers=headers, json_data=query)
            response.raise_for_status()
            response_data = response.json()
            
            # Check if response has expected structure
            if 'data' not in response_data or 'posts' not in response_data['data'] or 'edges' not in response_data['data']['posts']:
                logger.warning(f"Product Hunt fetch failed: Unexpected response structure - {response_data}")
                return []
                
            data = response_data['data']['posts']['edges']
            return [
                {
                    'title': n['node'].get('name', ''), 
                    'url': n['node'].get('url', ''), 
                    'summary': n['node'].get('tagline', ''), 
                    'published_date': datetime.now(timezone.utc).isoformat(), 
                    'votes': n['node'].get('votesCount', 0)
                } 
                for n in data if n.get('node', {}).get('name') and n.get('node', {}).get('url')
            ]
        except Exception as e:
            logger.warning(f"Product Hunt fetch failed: {e}")
            return []
    
    def _fetch_hackernews_fallback(self, limit: int) -> Optional[Dict]:
        """Fallback to Hacker News"""
        try:
            response = self.make_request('GET', HACKER_NEWS_TOP_STORIES_URL)
            response.raise_for_status()
            story_ids = response.json()[:limit * 10]  # Fetch more to find relevant
            best_story = None
            best_score = -1
            
            for story_id in story_ids:
                story_url = HACKER_NEWS_ITEM_URL.format(story_id)
                resp = self.make_request('GET', story_url)
                if resp.status_code != 200:
                    continue
                    
                story = resp.json()
                if story.get('type') != 'story' or not story.get('title') or not story.get('url'):
                    continue
                    
                score = self._calculate_relevance_score(story['title'])
                if score >= MIN_RELEVANCE_SCORE and score > best_score:
                    best_score = score
                    best_story = {
                        'title': story['title'], 
                        'url': story['url'], 
                        'score': story.get('score', 0)
                    }
            return best_story
        except Exception as e:
            logger.error(f"Hacker News fallback failed: {e}")
            return None
    
    def _calculate_relevance_score(self, text: str) -> int:
        """
        Calculate relevance score based on keyword matches
        
        Args:
            text: Text to analyze
            
        Returns:
            Relevance score (higher is better)
        """
        if not text:
            return 0
        text_lower = str(text).lower()
        return sum(1 for keyword in TECH_KEYWORDS if keyword in text_lower)
    
    def _format_story_for_linkedin(self, title: str, url: str) -> Dict:
        """
        Format story for LinkedIn posting with LLM-generated content and random image
        
        Args:
            title: Story title
            url: Story URL
            
        Returns:
            Formatted post data dictionary with random image
        """
        # Ensure title and url are not None
        title = title or "Tech News Update"
        url = url or ""
        
        logger.info(f"Generating content for - Title: {title}, URL: {url}")
        post_text = self.llm_generator.generate_post_content(title, url)
        logger.info(f"Generated post text: {post_text[:100] if post_text else 'None'}...")
        
        # Generate hashtags
        hashtags = generate_hashtags(title)
        
        # Select random image from images folder (if enabled)
        random_image = ""
        try:
            from .config import ENABLE_RANDOM_IMAGES
            from .image_utils import get_random_image_path
        except ImportError:
            from config import ENABLE_RANDOM_IMAGES
            from image_utils import get_random_image_path
        
        if ENABLE_RANDOM_IMAGES:
            random_image = get_random_image_path()
            if random_image:
                logger.info(f"🎲 Selected random image for post: {random_image}")
            else:
                logger.warning("⚠️ No random image selected - posting without image")
        else:
            logger.info("📷 Random images disabled in configuration")
        
        return {
            "heading": "",  # Fixed heading
            "raw_text": post_text or "Check out this interesting tech update!",
            "image_path": random_image or "",  # Random image path
            "link_url": url,
            "hashtags": hashtags
        }