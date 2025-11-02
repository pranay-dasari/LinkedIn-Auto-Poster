"""
AI-focused news fetcher with targeted sources and configurable filtering.

This module provides:
- AIFetcher class for targeted AI/tech news
- RSS and API integration for quality sources
- Configurable keyword filtering and priorities
- Safe fallback when all sources fail
- Date filtering for last 24h content
- Enhanced for stricter relevance (min 2 keyword matches) and open-source focus
- New GitHub trending source for fresh open-source projects
- Added Anthropic blog for Claude updates
- Developer-focused additions: Dev.to AI/ML, Towards Data Science, Hacker News (filtered for data/ML/algorithms)
"""

from datetime import datetime, timedelta
import feedparser
import requests
import re
import logging
import os
from typing import List, Dict, Optional
from urllib.parse import urljoin

logger = logging.getLogger(__name__)


class AIFetcher:
    """Targeted AI/tech news fetcher with configurable sources and filtering"""
    
    def __init__(self):
        # CONFIGURABLE SETTINGS - Easy to modify
        self.tech_keywords = [
            'AI', 'LLM', 'model', 'neural', 'algorithm', 'research', 'tool', 
            'launch', 'code', 'dataset', 'machine learning', 'deep learning',
            'transformer', 'GPT', 'Claude', 'Sonnet', 'Gemini', 'ChatGPT', 'OpenAI',
            'Google', 'Meta', 'Microsoft', 'Anthropic', 'startup', 'release',
            'framework', 'library', 'API', 'platform', 'innovation', 'open-source',
            'github', 'huggingface', 'Genkit', 'toolkit', 'benchmark', 'quantization',
            'adapter', 'agent', 'diffusion', 'python', 'pytorch', 'tensorflow',
            'scikit', 'numpy', 'pandas', 'jupyter', 'data science', 'mlo ps',
            'feature engineering', 'gradient descent', 'backpropagation', 'loss function',
            'overfitting', 'underfitting', 'cross-validation', 'hyperparameter','mcp',
            'learning rate', 'regularization', 'dropout', 'batch normalization','rag',
            'prompt engineering', 'prompt design'
        ]
        
        self.exclude_keywords = [
            r'military', r'policy', r'war', r'geopolitical', r'government',
            r'china.*military', r'defense', r'weapon', r'surveillance',
            r'politics', r'election', r'regulation', r'lawsuit', r'court',
            r'figma', r'design', r'marketing', r'investing', r'acquires', r'funding',
            r'business', r'sales', r'collaboration',r'acquisition',r'acquire',
        ]
        
        self.priorities = [
            'huggingface', 'arxiv', 'company_blogs', 'hackernews', 'devto', 
            'towardsdatascience', 'github', 'producthunt'
        ]
        
        self.request_timeout = 10
        self.min_keyword_matches = 2  # Stricter: require at least 2 matches for relevance
        
        # Duplicate detection - track posted URLs
        self.posted_urls = set()
        self.posted_urls_file = 'posted_urls.txt'
        self._load_posted_urls()
        
        logger.info("✅ AIFetcher initialized with enhanced AI/open-source/developer focus and duplicate detection")
    
    def _load_posted_urls(self):
        """Load previously posted URLs from file"""
        try:
            if os.path.exists(self.posted_urls_file):
                with open(self.posted_urls_file, 'r') as f:
                    self.posted_urls = set(line.strip() for line in f if line.strip())
                logger.info(f"📚 Loaded {len(self.posted_urls)} previously posted URLs")
        except Exception as e:
            logger.warning(f"Failed to load posted URLs: {e}")
            self.posted_urls = set()
    
    def _save_posted_url(self, url):
        """Save a posted URL to prevent duplicates"""
        try:
            self.posted_urls.add(url)
            with open(self.posted_urls_file, 'a') as f:
                f.write(f"{url}\n")
            logger.info(f"💾 Saved posted URL: {url}")
        except Exception as e:
            logger.warning(f"Failed to save posted URL: {e}")
    
    def _is_already_posted(self, url):
        """Check if URL was already posted"""
        return url in self.posted_urls

    def get_daily_sources(self, yesterday: datetime, limit: int = 5) -> List[Dict]:
        """
        Get daily AI/tech news from configured sources
        
        Args:
            yesterday: Date for filtering (last 24h)
            limit: Maximum items to return
            
        Returns:
            List of news items with title, link, summary, source, date
        """
        fetched_items = []
        
        # Add some randomization to source order for diversity
        import random
        priorities_copy = self.priorities.copy()
        # Shuffle the middle sources, keep top 2 and last 2 in order
        if len(priorities_copy) > 4:
            middle = priorities_copy[2:-2]
            random.shuffle(middle)
            priorities_copy = priorities_copy[:2] + middle + priorities_copy[-2:]
        
        logger.info(f"🎲 Source order: {priorities_copy}")
        
        # Fetch from sources in priority order
        for source_name in priorities_copy:
            try:
                logger.info(f"🔍 Fetching from {source_name}")
                
                if source_name == 'huggingface':
                    items = self.fetch_huggingface(yesterday)
                elif source_name == 'arxiv':
                    items = self.fetch_arxiv(yesterday)
                elif source_name == 'github':
                    items = self.fetch_github_trending(yesterday)
                elif source_name == 'devto':
                    items = self.fetch_devto(yesterday)
                elif source_name == 'towardsdatascience':
                    items = self.fetch_towardsdatascience(yesterday)
                elif source_name == 'hackernews':
                    items = self.fetch_hackernews(yesterday)
                elif source_name == 'producthunt':
                    items = self.fetch_producthunt(yesterday)
                elif source_name == 'company_blogs':
                    items = self.fetch_company_blogs(yesterday)
                else:
                    continue
                
                # Filter and add items (with duplicate detection)
                for item in items:
                    if (self._is_relevant(item) and 
                        not self._is_duplicate(item, fetched_items) and 
                        not self._is_already_posted(item['link'])):
                        fetched_items.append(item)
                        logger.info(f"✅ Added: {item['title'][:60]}...")
                    elif self._is_already_posted(item['link']):
                        logger.info(f"⏭️  Skipped (already posted): {item['title'][:60]}...")
                
                # Stop if we have enough items
                if len(fetched_items) >= limit:
                    break
                    
            except Exception as e:
                logger.warning(f"❌ Failed to fetch from {source_name}: {e}")
                continue
        
        # Return items or fallback
        if fetched_items:
            logger.info(f"📊 Retrieved {len(fetched_items)} AI/tech items")
            return fetched_items[:limit]
        else:
            logger.warning("⚠️ No items found, using fallback")
            return self._get_fallback_item()
    
    def fetch_arxiv(self, yesterday: datetime) -> List[Dict]:
        """Fetch from arXiv AI/ML RSS feeds - cs.AI and cs.LG for dev focus"""
        try:
            # Fetch from both AI and LG categories
            ai_feed = feedparser.parse("https://export.arxiv.org/rss/cs.AI")
            lg_feed = feedparser.parse("https://export.arxiv.org/rss/cs.LG")
            combined = list(ai_feed.entries) + list(lg_feed.entries)
            combined.sort(key=lambda x: getattr(x, 'published_parsed', datetime.now()), reverse=True)
            
            items = []
            seen_links = set()
            
            for entry in combined[:15]:  # Increased limit for combined
                if entry.link in seen_links:
                    continue
                seen_links.add(entry.link)
                
                # Parse date
                published = datetime(*entry.published_parsed[:6])
                
                # Filter by date (last 24-72 hours for better coverage)
                if (datetime.now() - published).days <= 7:
                    items.append({
                        'title': entry.title,
                        'link': entry.link,
                        'summary': entry.summary[:200] + '...' if len(entry.summary) > 200 else entry.summary,
                        'source': 'arXiv (AI/ML)',
                        'date': published.strftime('%Y-%m-%d')
                    })
            
            return items
            
        except Exception as e:
            logger.error(f"❌ arXiv fetch failed: {e}")
            return []
    
    def fetch_huggingface(self, yesterday: datetime) -> List[Dict]:
        """Fetch trending papers from Hugging Face Papers"""
        try:
            import requests
            from bs4 import BeautifulSoup
            
            # Fetch the trending papers page
            url = "https://huggingface.co/papers/trending"
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
            
            response = requests.get(url, headers=headers, timeout=self.request_timeout)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            items = []
            
            # Find paper articles on Hugging Face trending page
            paper_elements = soup.find_all('article')[:10]  # Get first 10 articles
            
            for element in paper_elements[:10]:
                try:
                    # Extract title (HF uses h1, h2, h3, or h4 for paper titles)
                    title_elem = (element.find('h1') or element.find('h2') or element.find('h3') or 
                                element.find('h4') or element.find(class_='title'))
                    
                    if title_elem:
                        title = title_elem.get_text(strip=True)
                        # Skip if title is too short or generic
                        if len(title) < 10:
                            continue
                    else:
                        continue
                    
                    # Extract link
                    link_elem = element if element.name == 'a' else element.find('a')
                    if link_elem and link_elem.get('href'):
                        link = link_elem['href']
                        if link.startswith('/'):
                            link = f"https://huggingface.co{link}"
                    else:
                        continue
                    
                    # Extract summary/abstract
                    summary_elem = element.find('p') or element.find(class_='abstract') or element.find(class_='summary')
                    if summary_elem:
                        summary = summary_elem.get_text(strip=True)[:200] + '...'
                    else:
                        summary = "Trending AI research paper on Hugging Face"
                    
                    items.append({
                        'title': title,
                        'link': link,
                        'summary': summary,
                        'source': 'Hugging Face Papers',
                        'date': datetime.now().strftime('%Y-%m-%d')
                    })
                    
                except Exception as e:
                    logger.debug(f"Error parsing HF paper element: {e}")
                    continue
            
            logger.info(f"✅ Fetched {len(items)} papers from Hugging Face")
            return items
            
        except Exception as e:
            logger.error(f"❌ Hugging Face fetch failed: {e}")
            return []
    
    def fetch_paperswithcode(self, yesterday: datetime) -> List[Dict]:
        """Fetch from Papers with Code API - with fallback if API issues"""
        try:
            url = "https://paperswithcode.com/api/v1/papers/"
            params = {
                'ordering': '-date_added',
                'limit': 10
            }
            
            response = requests.get(url, params=params, timeout=self.request_timeout)
            response.raise_for_status()
            
            data = response.json()
            items = []
            
            for paper in data.get('results', []):
                # Parse date
                date_added = datetime.fromisoformat(paper['date_added'].replace('Z', '+00:00'))
                
                # Filter by date - relaxed to 3 days
                if (datetime.now(date_added.tzinfo) - date_added).days <= 3:
                    abstract = paper.get('abstract', '')
                    items.append({
                        'title': paper['title'],
                        'link': f"https://paperswithcode.com/paper/{paper['id']}",
                        'summary': abstract[:200] + '...' if len(abstract) > 200 else abstract,
                        'source': 'PapersWithCode',
                        'date': date_added.strftime('%Y-%m-%d')
                    })
            
            return items
            
        except Exception as e:
            logger.error(f"❌ PapersWithCode fetch failed: {e}")
            # Fallback: Suggest arXiv alternative if needed
            return []
    
    def fetch_github_trending(self, yesterday: datetime) -> List[Dict]:
        """Fetch trending open-source AI projects from GitHub - new source for open-source focus"""
        try:
            url = "https://api.github.com/search/repositories"
            from_date = yesterday.strftime('%Y-%m-%d')
            params = {
                'q': f'("ai" OR "machine learning" OR "open source" OR llm OR "neural network" OR "data science") created:>{from_date}',
                'sort': 'stars',
                'order': 'desc',
                'per_page': 5
            }
            
            response = requests.get(url, params=params, timeout=self.request_timeout)
            response.raise_for_status()
            
            data = response.json()
            items = []
            
            for repo in data.get('items', [])[:5]:
                created = datetime.fromisoformat(repo['created_at'].replace('Z', '+00:00'))
                
                # Filter by date (last 1-2 days)
                if (datetime.now(created.tzinfo) - created).days <= 2:
                    desc = repo.get('description', '')
                    stars = repo.get('stargazers_count', 0)
                    items.append({
                        'title': f"🌟 Trending Open-Source: {repo['full_name']} ({stars} stars)",
                        'link': repo['html_url'],
                        'summary': (desc + f' | Language: {repo.get("language", "N/A")}')[:200] + '...' if desc else f'New AI/open-source repo gaining traction on GitHub.',
                        'source': 'GitHub Trending',
                        'date': created.strftime('%Y-%m-%d')
                    })
            
            logger.info(f"✅ Found {len(items)} GitHub trending items")
            return items
            
        except Exception as e:
            logger.error(f"❌ GitHub fetch failed: {e}")
            return []
    
    def fetch_devto(self, yesterday: datetime) -> List[Dict]:
        """Fetch developer-focused AI/ML articles from Dev.to"""
        try:
            feed = feedparser.parse("https://dev.to/t/ai/feed")
            items = []
            
            for entry in feed.entries[:10]:
                # Parse date
                published = datetime(*entry.published_parsed[:6])
                
                # Filter by date
                if (datetime.now() - published).days <= 7:
                    summary = entry.get('summary', entry.get('description', ''))
                    items.append({
                        'title': entry.title,
                        'link': entry.link,
                        'summary': summary[:200] + '...' if len(summary) > 200 else summary,
                        'source': 'Dev.to AI',
                        'date': published.strftime('%Y-%m-%d')
                    })
            
            return items
            
        except Exception as e:
            logger.error(f"❌ Dev.to fetch failed: {e}")
            return []
    
    def fetch_towardsdatascience(self, yesterday: datetime) -> List[Dict]:
        """Fetch data science/ML articles from Towards Data Science"""
        try:
            feed = feedparser.parse("https://towardsdatascience.com/tag/machine-learning")
            items = []
            
            for entry in feed.entries[:10]:
                # Parse date
                published = datetime(*entry.published_parsed[:6])
                
                # Filter by date
                if (datetime.now() - published).days <= 7:
                    summary = entry.get('summary', entry.get('description', ''))
                    items.append({
                        'title': entry.title,
                        'link': entry.link,
                        'summary': summary[:200] + '...' if len(summary) > 200 else summary,
                        'source': 'Towards Data Science',
                        'date': published.strftime('%Y-%m-%d')
                    })
            
            return items
            
        except Exception as e:
            logger.error(f"❌ Towards Data Science fetch failed: {e}")
            return []
    
    def fetch_hackernews(self, yesterday: datetime) -> List[Dict]:
        """Fetch recent Hacker News stories filtered for AI/ML/data/algorithms"""
        try:
            # Get recent story IDs
            response = requests.get("https://hacker-news.firebaseio.com/v0/newstories.json", timeout=self.request_timeout)
            response.raise_for_status()
            story_ids = response.json()[:20]  # Top 20 recent
            
            items = []
            yesterday_timestamp = int(yesterday.timestamp())
            
            for story_id in story_ids:
                # Fetch story details
                story_url = f"https://hacker-news.firebaseio.com/v0/item/{story_id}.json"
                story_resp = requests.get(story_url, timeout=self.request_timeout)
                if story_resp.status_code != 200:
                    continue
                story = story_resp.json()
                
                if not story or story.get('type') != 'story' or not story.get('url'):
                    continue
                
                # Filter by time (last 3 days) and dev relevance in title
                time_posted = story.get('time', 0)
                if time_posted < yesterday_timestamp - (3 * 24 * 3600):
                    continue
                
                title = story.get('title', '')
                if any(kw.lower() in title.lower() for kw in ['ai', 'ml', 'machine learning', 'data', 'algorithm', 'neural', 'model', 'pytorch', 'tensorflow']):
                    items.append({
                        'title': title,
                        'link': story['url'],
                        'summary': story.get('text', '')[:200] + '...' if story.get('text') else f'Hacker News discussion on {title[:100]}...',
                        'source': 'Hacker News',
                        'date': datetime.fromtimestamp(time_posted).strftime('%Y-%m-%d')
                    })
                
                if len(items) >= 5:  # Limit per source
                    break
            
            return items
            
        except Exception as e:
            logger.error(f"❌ Hacker News fetch failed: {e}")
            return []
    
    def fetch_techcrunch(self, yesterday: datetime) -> List[Dict]:
        """Fetch from TechCrunch AI RSS feed - relaxed to 3 days"""
        try:
            feed = feedparser.parse("https://techcrunch.com/category/artificial-intelligence/feed/")
            items = []
            
            for entry in feed.entries[:10]:
                # Parse date
                published = datetime(*entry.published_parsed[:6])
                
                # Filter by date
                if (datetime.now() - published).days <= 7:
                    summary = entry.get('summary', entry.get('description', ''))
                    items.append({
                        'title': entry.title,
                        'link': entry.link,
                        'summary': summary[:200] + '...' if len(summary) > 200 else summary,
                        'source': 'TechCrunch',
                        'date': published.strftime('%Y-%m-%d')
                    })
            
            return items
            
        except Exception as e:
            logger.error(f"❌ TechCrunch fetch failed: {e}")
            return []
    
    def fetch_producthunt(self, yesterday: datetime) -> List[Dict]:
        """Fetch from Product Hunt AI RSS feed - relaxed to 3 days"""
        try:
            feed = feedparser.parse("https://www.producthunt.com/topics/artificial-intelligence/rss")
            items = []
            
            for entry in feed.entries[:10]:
                # Parse date
                published = datetime(*entry.published_parsed[:6])
                
                # Filter by date
                if (datetime.now() - published).days <= 7:
                    summary = entry.get('summary', entry.get('description', ''))
                    items.append({
                        'title': entry.title,
                        'link': entry.link,
                        'summary': summary[:200] + '...' if len(summary) > 200 else summary,
                        'source': 'ProductHunt',
                        'date': published.strftime('%Y-%m-%d')
                    })
            
            return items
            
        except Exception as e:
            logger.error(f"❌ ProductHunt fetch failed: {e}")
            return []
    
    def fetch_company_blogs(self, yesterday: datetime) -> List[Dict]:
        """Fetch from major AI company blogs - added Hugging Face for dev tools/models"""
        blog_feeds = [
            ("https://blog.google/technology/ai/rss/", "Google AI"),
            ("https://openai.com/blog/rss/", "OpenAI"),
            ("https://ai.meta.com/blog/rss.xml", "Meta AI"),
            ("https://www.anthropic.com/news/rss.xml", "Anthropic"),
            ("https://huggingface.co/blog/rss.xml", "Hugging Face")
        ]
        
        items = []
        
        for feed_url, source_name in blog_feeds:
            try:
                feed = feedparser.parse(feed_url)
                
                # Get top 2 items per blog
                for entry in feed.entries[:2]:
                    # Parse date
                    published = datetime(*entry.published_parsed[:6])
                    
                    # Filter by date (last week for company blogs)
                    if (datetime.now() - published).days <= 7:
                        summary = entry.get('summary', entry.get('description', ''))
                        items.append({
                            'title': entry.title,
                            'link': entry.link,
                            'summary': summary[:200] + '...' if len(summary) > 200 else summary,
                            'source': source_name,
                            'date': published.strftime('%Y-%m-%d')
                        })
                
            except Exception as e:
                logger.warning(f"❌ Failed to fetch from {source_name}: {e}")
                continue
        
        return items
    
    def _is_relevant(self, item: Dict) -> bool:
        """Check if item is relevant based on keywords - stricter: min 2 matches"""
        text = f"{item['title']} {item['summary']}".lower()
        
        # Check for exclude keywords first
        for exclude_pattern in self.exclude_keywords:
            if re.search(exclude_pattern, text, re.IGNORECASE):
                logger.debug(f"❌ Excluded: {item['title'][:50]}... (matched: {exclude_pattern})")
                return False
        
        # Count tech keyword matches
        keyword_matches = sum(1 for keyword in self.tech_keywords if keyword.lower() in text)
        
        if keyword_matches >= self.min_keyword_matches:
            logger.debug(f"✅ Relevant: {item['title'][:50]}... ({keyword_matches} matches)")
            return True
        
        logger.debug(f"❌ Not relevant: {item['title'][:50]}... ({keyword_matches} matches, need {self.min_keyword_matches})")
        return False
    
    def _is_duplicate(self, item: Dict, existing_items: List[Dict]) -> bool:
        """Check if item is duplicate based on title similarity"""
        for existing in existing_items:
            # Simple duplicate check by title similarity
            if (item['title'].lower() == existing['title'].lower() or 
                item['link'] == existing['link']):
                return True
        return False
    
    def _get_fallback_item(self) -> List[Dict]:
        """Return safe fallback when all sources fail"""
        return [{
            'title': 'No Fresh AI Updates Today',
            'link': 'https://arxiv.org/list/cs.AI/recent',
            'summary': 'Check arXiv for the latest AI papers or GitHub for open-source trends. Stay tuned for tomorrow\'s digest!',
            'source': 'Fallback',
            'date': datetime.now().strftime('%Y-%m-%d')
        }]


def test_fetch():
    """Test function for AIFetcher"""
    print("🧪 Testing AIFetcher...")
    
    yesterday = datetime.now() - timedelta(days=1)
    fetcher = AIFetcher()
    
    items = fetcher.get_daily_sources(yesterday, limit=3)
    
    print(f"📊 Found {len(items)} items:")
    for i, item in enumerate(items, 1):
        print(f"  {i}. {item['title']}")
        print(f"     Source: {item['source']} | Date: {item['date']}")
        print(f"     Link: {item['link']}")
        print(f"     Summary: {item['summary'][:100]}...")
        print()
    
    return items


if __name__ == "__main__":
    test_fetch()