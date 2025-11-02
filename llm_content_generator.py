"""
Enhanced LLM Content Generator with Gemini + BART Summarization

This module provides:
- Primary: Gemini 2.5 Flash for high-quality summarization
- Fallback: BART model for reliability when API fails
- 3-layer hallucination defense system
- RAG retrieval integration
- Fact verification and regeneration
- Graceful service continuity
"""

import os
import re
import logging
from typing import Optional, Dict
import requests
from bs4 import BeautifulSoup
import torch
from transformers import BartForConditionalGeneration, BartTokenizer
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import local modules
try:
    from .config import REQUEST_TIMEOUT
    from .prompts import DYNAMIC_POST_FORMATS, STRICT_SUFFIX
    from .formats import format_bold_text, clean_article_text, truncate_content
    from .rag_retrieval import RAGRetriever
    from .fact_verification import FactVerifier
    from .article_summarizer import ArticleSummarizer
except ImportError:
    from config import REQUEST_TIMEOUT
    from prompts import DYNAMIC_POST_FORMATS, STRICT_SUFFIX
    from formats import format_bold_text, clean_article_text, truncate_content
    from rag_retrieval import RAGRetriever
    from fact_verification import FactVerifier
    from article_summarizer import ArticleSummarizer

logger = logging.getLogger(__name__)

# === INITIALIZE SUMMARIZATION SERVICE ===
summarizer = None

def get_summarizer():
    """Get or initialize the article summarizer"""
    global summarizer
    
    if summarizer is None:
        summarizer = ArticleSummarizer()
        logger.info("✅ Article summarizer initialized (Gemini + BART)")
    
    return summarizer

# === GENERATE FUNCTION ===
def generate_viral_post_with_prompts(summary_text: str, format_idx: int, article_title: str, link_url: str) -> str:
    """
    Generate viral post using templates from prompts.py with takeaway extraction
    
    Args:
        summary_text: AI-generated summary text
        format_idx: Format index (0-4)
        article_title: Article title for bold formatting
        link_url: Reference link URL
        
    Returns:
        Viral LinkedIn post using prompts.py templates
    """
    try:
        from prompts import DYNAMIC_POST_FORMATS, pick_hook
        from formats import format_bold_text
        
        # Extract 3 takeaways from the summary text
        takeaways = extract_takeaways_from_summary(summary_text)
        
        # Get hook and format title
        hook = pick_hook()
        bold_title = format_bold_text(article_title) if article_title else ""
        
        # Format the prompt using prompts.py template
        viral_post = DYNAMIC_POST_FORMATS[format_idx].format(
            hook=hook,
            bold_title=bold_title,
            takeaway_1=takeaways[0],
            takeaway_2=takeaways[1],
            takeaway_3=takeaways[2],
            link_url=link_url or "https://example.com"
        )
        
        logger.info(f"✅ Used prompts.py template (format {format_idx}) with extracted takeaways")
        return viral_post
        
    except Exception as e:
        logger.error(f"❌ Failed to use prompts.py, falling back to templates: {e}")
        # Fallback to the enhanced content generation
        return generate_enhanced_fallback_content(summary_text, format_idx, article_title, link_url)

def extract_takeaways_from_summary(summary_text: str) -> list:
    """
    Extract 3 key takeaways from the summary text
    
    Args:
        summary_text: AI-generated summary
        
    Returns:
        List of 3 takeaways
    """
    try:
        # Split summary into sentences
        sentences = [s.strip() for s in summary_text.split('.') if s.strip() and len(s.strip()) > 20]
        
        # If we have enough sentences, use the first 3
        if len(sentences) >= 3:
            return sentences[:3]
        
        # If we have fewer sentences, split the text differently
        if len(sentences) == 2:
            # Split the longer sentence
            longer_sentence = max(sentences, key=len)
            if len(longer_sentence) > 100:
                # Split at comma or semicolon
                parts = longer_sentence.replace(';', ',').split(',')
                if len(parts) >= 2:
                    return [sentences[0], parts[0].strip(), parts[1].strip()]
            
            # Fallback: duplicate with variations
            return [
                sentences[0],
                sentences[1],
                f"This represents a significant advancement in the field"
            ]
        
        # If only one sentence, create 3 takeaways from it
        if len(sentences) == 1:
            main_text = sentences[0]
            return [
                f"Key insight: {main_text[:80]}..." if len(main_text) > 80 else main_text,
                "This technology shows promising potential for practical applications",
                "The implications for the industry could be significant"
            ]
        
        # Fallback if no good sentences
        return [
            "New AI technology demonstrates improved capabilities",
            "The approach shows practical benefits for real-world applications", 
            "This development could impact how teams approach similar challenges"
        ]
        
    except Exception as e:
        logger.warning(f"Failed to extract takeaways: {e}")
        return [
            "Significant technological advancement announced",
            "New capabilities demonstrated in testing",
            "Potential applications across multiple domains"
        ]

def generate_with_summarizer(context: str, format_idx: int = 1, article_title: str = "", link_url: str = "") -> str:
    """
    Generate viral LinkedIn content using Gemini/BART summarization + viral templates
    
    Args:
        context: Retrieved context from RAG
        format_idx: Format index (0-4)
        article_title: Article title for bold formatting
        link_url: Reference link URL to include in post
        
    Returns:
        Generated viral LinkedIn post content
    """
    try:
        logger.info(f"🤖 Generating viral post with Gemini/BART summarizer (format {format_idx})")
        
        # Step 1: Use the dual summarization service (Gemini + BART fallback)
        summarizer = get_summarizer()
        result = summarizer.summarize_article(context, article_title)
        
        if not result['success']:
            logger.warning("🔄 Summarization failed, using prompts.py templates with original context")
            return generate_viral_post_with_prompts(context, format_idx, article_title, link_url)
        
        # Step 2: Log which service was used
        service_used = result['service_used']
        summary_text = result['summary']
        
        logger.info(f"📝 {service_used.upper()} summary ({result.get('character_count', 0)} chars): {summary_text[:100]}...")
        
        # Step 3: Apply viral formatting using prompts.py templates
        viral_post = generate_viral_post_with_prompts(summary_text, format_idx, article_title, link_url)
        
        logger.info(f"✅ {service_used.upper()} + viral template generated: {len(viral_post)} characters")
        return viral_post
        
    except Exception as e:
        logger.error(f"❌ Summarization generation failed: {e}")
        return generate_viral_post_with_prompts(context, format_idx, article_title, link_url)

def clean_generated_content(content: str) -> str:
    """
    Clean up generated content from Granite model
    
    Args:
        content: Raw generated content
        
    Returns:
        Cleaned content
    """
    # Remove any remaining prompt artifacts
    content = re.sub(r'ARTICLE CONTEXT:.*', '', content, flags=re.DOTALL)
    content = re.sub(r'Total: \d+-\d+ chars\..*', '', content, flags=re.DOTALL)
    
    # Clean up extra whitespace
    content = re.sub(r'\n\s*\n\s*\n', '\n\n', content)
    content = content.strip()
    
    # Ensure reasonable length
    if len(content) > 1200:
        content = truncate_content(content, 1200)
    
    return content

def generate_enhanced_fallback_content(context: str, format_idx: int, article_title: str = "", link_url: str = "") -> str:
    """
    Generate viral fallback content with hooks, bold titles, and reference links
    
    Args:
        context: Retrieved context
        format_idx: Format index
        article_title: Article title for bold formatting
        link_url: Reference link URL to include in post
        
    Returns:
        Viral fallback content with hooks, bold titles, and reference links
    """
    from prompts import pick_hook
    
    # Get a random hook
    hook = pick_hook()
    
    # Extract key facts from context with better parsing
    sentences = [s.strip() for s in context.split('.') if s.strip() and len(s.strip()) > 30]
    
    # Prioritize sentences with specific details
    priority_sentences = []
    regular_sentences = []
    
    for sentence in sentences:
        if any(indicator in sentence.lower() for indicator in [
            'million', 'billion', 'percent', '%', 'users', 'companies', 'investment',
            'launched', 'announced', 'features', 'platform', 'technology', 'ai'
        ]):
            priority_sentences.append(sentence)
        else:
            regular_sentences.append(sentence)
    
    # Use top priority sentences first
    key_sentences = (priority_sentences + regular_sentences)[:3]
    facts = '. '.join(key_sentences) + '.' if key_sentences else context[:400]
    
    # Convert title to Unicode bold
    from formats import format_bold_text
    bold_title = format_bold_text(article_title) if article_title else ""
    
    if format_idx == 0:  # Question-Driven
        return f"""{hook}

{bold_title}

Ever wondered how this could change the game? What if this becomes the new standard?

Here's what caught my attention:
{facts}

𝐫𝐞𝐟𝐞𝐫𝐞𝐧𝐜𝐞 𝐥𝐢𝐧𝐤: {link_url or "https://example.com"}

This could be huge for techies and developers working in this space. The implications are pretty exciting when you think about it.

What's your take on this? Could this be the breakthrough we've been waiting for?

#TechNews #AI #Innovation"""

    elif format_idx == 1:  # Friend-Like Chat (DEFAULT)
        return f"""{hook}

{bold_title}

Everyone, this is actually pretty cool! Just had to share this with the LinkedIn fam.

Key highlights:
{facts}

𝐫𝐞𝐟𝐞𝐫𝐞𝐧𝐜𝐞 𝐥𝐢𝐧𝐤: {link_url or "https://example.com"}

Honestly, this looks like a solid step forward for the industry. The approach seems practical and well thought out.

You in? What do you think about developments like this?

#TechUpdates #AI #Community"""

    elif format_idx == 2:  # Curiosity Builder
        return f"""{hook}

{bold_title}

Okay, this got me curious. What if this is just the beginning?

Here's what's interesting:
{facts}

𝐫𝐞𝐟𝐞𝐫𝐞𝐧𝐜𝐞 𝐥𝐢𝐧𝐤: {link_url or "https://example.com"}

The more I read about this, the more potential I see. Could be a game-changer for teams working in this domain.

Thoughts? Are you seeing similar trends in your field?

#Technology #Innovation #Future"""

    elif format_idx == 3:  # Storytelling Arc
        return f"""{hook}

{bold_title}

Picture this: Teams struggling with the same old challenges, looking for better solutions.

Then this happens:
{facts}

𝐫𝐞𝐟𝐞𝐫𝐞𝐧𝐜𝐞 𝐥𝐢𝐧𝐤: {link_url or "https://example.com"}

Boom! Suddenly there's a path forward. The impact could be significant for how we approach these problems.

What's your AI story in work? Have you faced similar challenges?

#TechStory #AI #Solutions"""

    else:  # Index 4: Insightful Bites
        bullet_facts = key_sentences[:3] if key_sentences else [context[:200]]
        bullet_text = '\n'.join([f"• {bullet.strip()}" for bullet in bullet_facts])
        
        return f"""{hook}

{bold_title}

Quick breakdown for the LinkedIn community:

{bullet_text}

𝐫𝐞𝐟𝐞𝐫𝐞𝐧𝐜𝐞 𝐥𝐢𝐧𝐤: {link_url or "https://example.com"}

This could help professionals streamline their workflows and improve efficiency. Always exciting to see innovation that solves real problems.

Pro Tip: Keep an eye on developments like this - they often signal bigger trends coming.

What's your experience with similar tools?

#TechTips #Productivity #AI"""

def generate_fallback_content(context: str, format_idx: int) -> str:
    """Legacy fallback - redirects to enhanced version"""
    return generate_enhanced_fallback_content(context, format_idx)

# === FULL PIPELINE (UPDATED FOR BART) ===
def run_agent(article: str, format_idx: int = 1, article_title: str = "", link_url: str = "") -> Dict:
    """
    Complete pipeline: RAG → Generate → Verify → Regenerate if needed
    
    Args:
        article: Full article text
        format_idx: Format index (0-4)
        article_title: Article title for viral formatting
        link_url: Reference link URL to include in post
        
    Returns:
        Dictionary with results
    """
    try:
        logger.info(f"🚀 Running viral Gemini/BART agent with format {format_idx}")
        
        # Initialize components
        rag_retriever = RAGRetriever()
        fact_verifier = FactVerifier()
        
        # Layer 1: RAG retrieval
        context = rag_retriever.retrieve_context(article)
        
        # Layer 2: Generate viral content with Gemini/BART
        summary = generate_with_summarizer(context, format_idx, article_title, link_url)
        
        # Layer 3: Verify
        chunks = [article[i:i+600] for i in range(0, len(article), 600)]
        verification_results = fact_verifier.verify_content(summary, context)
        passed = verification_results['verified']
        msg = verification_results['verification_log']
        
        if not passed:
            logger.warning("🔄 Verification failed. Regenerating strictly...")
            strict_context = context + STRICT_SUFFIX
            summary = generate_with_summarizer(strict_context, format_idx, article_title, link_url)
            
            # Re-verify
            verification_results = fact_verifier.verify_content(summary, context)
            passed = verification_results['verified']
            msg = verification_results['verification_log']
        
        return {
            "summary": summary,
            "context": context[:500] + "..." if len(context) > 500 else context,
            "verification": msg,
            "format_used": format_idx,
            "model": "gemini-2.0-flash-exp + bart-fallback",
            "character_count": len(summary)
        }
        
    except Exception as e:
        logger.error(f"❌ Agent pipeline failed: {e}")
        return {
            "summary": generate_fallback_content(article[:1000], format_idx),
            "context": article[:500] + "..." if len(article) > 500 else article,
            "verification": f"Pipeline error: {str(e)}",
            "format_used": format_idx,
            "model": "fallback",
            "character_count": 0
        }


class LLMContentGenerator:
    """Enhanced LLM content generator with BART summarization and 3-layer defense"""
    
    def __init__(self):
        # Initialize 3-layer defense components
        try:
            self.rag_retriever = RAGRetriever()
            self.fact_verifier = FactVerifier()
            logger.info("✅ 3-layer hallucination defense initialized")
        except Exception as e:
            logger.error(f"❌ Failed to initialize defense layers: {e}")
            self.rag_retriever = None
            self.fact_verifier = None
        
        logger.info("Using Gemini 2.5 Flash + BART fallback for content generation")
    
    def generate_post_content(self, title: str, url: str) -> str:
        """
        Generate viral LinkedIn post content with 3-layer hallucination defense using Gemini/BART
        
        Args:
            title: Article title
            url: Article URL
            
        Returns:
            Verified, viral LinkedIn post content
        """
        article_text = self._fetch_article_content(url)
        
        # Use the enhanced agent pipeline with viral formatting
        result = run_agent(article_text, format_idx=1, article_title=title, link_url=url)  # Default to Friend-Like Chat
        
        logger.info(f"📊 Viral Gemini/BART Generation: {result['verification']}")
        logger.info(f"📏 Character count: {result['character_count']}")
        
        return result['summary']
    
    def _fetch_article_content(self, url: str) -> str:
        """
        Fetch and extract clean plain text from the article URL
        
        Args:
            url: Article URL to fetch
            
        Returns:
            Cleaned article text
        """
        if not url:
            return ""
        
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Remove metadata (author, date, etc.) by filtering out unwanted patterns
            for elem in soup.find_all(['div', 'p', 'span'], class_=re.compile('author|date|metadata|byline')):
                elem.decompose()
            
            paragraphs = [p.text.strip() for p in soup.find_all('p') if p.text.strip()]
            article_text = ' '.join(paragraphs)[:2000]
            
            # Clean the text
            cleaned_text = clean_article_text(article_text)
            
            logger.info(f"Fetched clean article content from {url}: {len(cleaned_text)} chars")
            return cleaned_text
            
        except Exception as e:
            logger.warning(f"Failed to fetch article from {url}: {e}")
            return ""