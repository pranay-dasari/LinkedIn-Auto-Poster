"""
Utilities for formatting post text, hashtags, and output structures.

This module provides:
- Unicode bold and italic text formatting functions
- Post content structuring utilities
- Hashtag generation and management
- Text truncation and cleanup functions
"""

import re
from typing import List
try:
    from .config import TECH_KEYWORDS
except ImportError:
    from config import TECH_KEYWORDS


def format_bold_text(text: str) -> str:
    """
    Format text as bold using Unicode bold characters
    
    Args:
        text: Input text to format
        
    Returns:
        Text with Unicode bold characters
    """
    if text is None:
        return ''
        
    bold_map = {
        'A': '𝐀', 'B': '𝐁', 'C': '𝐂', 'D': '𝐃', 'E': '𝐄', 'F': '𝐅', 'G': '𝐆', 'H': '𝐇', 'I': '𝐈', 'J': '𝐉',
        'K': '𝐊', 'L': '𝐋', 'M': '𝐌', 'N': '𝐍', 'O': '𝐎', 'P': '𝐏', 'Q': '𝐐', 'R': '𝐑', 'S': '𝐒', 'T': '𝐓',
        'U': '𝐔', 'V': '𝐕', 'W': '𝐖', 'X': '𝐗', 'Y': '𝐘', 'Z': '𝐙',
        'a': '𝐚', 'b': '𝐛', 'c': '𝐜', 'd': '𝐝', 'e': '𝐞', 'f': '𝐟', 'g': '𝐠', 'h': '𝐡', 'i': '𝐢', 'j': '𝐣',
        'k': '𝐤', 'l': '𝐥', 'm': '𝐦', 'n': '𝐧', 'o': '𝐨', 'p': '𝐩', 'q': '𝐪', 'r': '𝐫', 's': '𝐬', 't': '𝐭',
        'u': '𝐮', 'v': '𝐯', 'w': '𝐰', 'x': '𝐱', 'y': '𝐯', 'z': '𝐳',
        '0': '𝟎', '1': '𝟏', '2': '𝟐', '3': '𝟑', '4': '𝟒', '5': '𝟓', '6': '𝟔', '7': '𝟕', '8': '𝟖', '9': '𝟗',
        ' ': ' ', '.': '.', ',': ',', '!': '!', '?': '?', '-': '-', ':': ':', ';': ';'
    }
    return "".join(bold_map.get(c, c) for c in str(text))


def format_bold_italic_text(text: str) -> str:
    """
    Format text as bold italic using Unicode bold italic characters
    
    Args:
        text: Input text to format
        
    Returns:
        Text with Unicode bold italic characters
    """
    if text is None:
        return ''
    
    bold_italic_map = {
        'A': '𝑨', 'B': '𝑩', 'C': '𝑪', 'D': '𝑫', 'E': '𝑬', 'F': '𝑭', 'G': '𝑮', 'H': '𝑯', 'I': '𝑰', 'J': '𝑱',
        'K': '𝑲', 'L': '𝑳', 'M': '𝑴', 'N': '𝑵', 'O': '𝑶', 'P': '𝑷', 'Q': '𝑸', 'R': '𝑹', 'S': '𝑺', 'T': '𝑻',
        'U': '𝑼', 'V': '𝑽', 'W': '𝑾', 'X': '𝑿', 'Y': '𝒀', 'Z': '𝒁',
        'a': '𝒂', 'b': '𝒃', 'c': '𝒄', 'd': '𝒅', 'e': '𝒆', 'f': '𝒇', 'g': '𝒈', 'h': '𝒉', 'i': '𝒊', 'j': '𝒋',
        'k': '𝒌', 'l': '𝒍', 'm': '𝒎', 'n': '𝒏', 'o': '𝒐', 'p': '𝒑', 'q': '𝒒', 'r': '𝒓', 's': '𝒔', 't': '𝒕',
        'u': '𝒖', 'v': '𝒗', 'w': '𝒘', 'x': '𝒙', 'y': '𝒚', 'z': '𝒛',
        '0': '𝟎', '1': '𝟏', '2': '𝟐', '3': '𝟑', '4': '𝟒', '5': '𝟓', '6': '𝟔', '7': '𝟇', '8': '𝟖', '9': '𝟗',
        ' ': ' ', '.': '.', ',': ',', '!': '!', '?': '?', '-': '-', ':': ':', ';': ';'
    }
    return "".join(bold_italic_map.get(c, c) for c in str(text))


def generate_hashtags(title: str) -> List[str]:
    """
    Generate hashtags based on title content
    
    Args:
        title: Article title to analyze
        
    Returns:
        List of relevant hashtags
    """
    # Default hashtags for all posts
    default_hashtags = ['#AIUpdates', '#TechNews', '#ai']
    
    # Add dynamic hashtags based on content
    matching_keywords = [
        f'#{keyword.capitalize()}' 
        for keyword in TECH_KEYWORDS 
        if keyword in title.lower()
    ]
    dynamic_hashtags = matching_keywords[:2]  # Limit to 2 dynamic hashtags
    
    # Combine default and dynamic hashtags
    return default_hashtags + dynamic_hashtags


def truncate_content(content: str, max_length: int = 1000) -> str:
    """
    Intelligently truncate content while preserving complete sentences
    
    Args:
        content: Content to truncate
        max_length: Maximum character length
        
    Returns:
        Truncated content
    """
    if len(content) <= max_length:
        return content
    
    # Trim intelligently, keeping complete sentences
    sentences = re.split(r'(?<=[.!?])\s+', content)
    trimmed_content = ""
    char_count = 0
    
    for sentence in sentences:
        if char_count + len(sentence) <= max_length - 3:  # Reserve space for "..."
            trimmed_content += sentence + " "
            char_count += len(sentence) + 1
        else:
            break
    
    return trimmed_content.strip() + "..." if trimmed_content else content[:max_length-3] + "..."


def clean_article_text(article_text: str) -> str:
    """
    Clean and normalize article text
    
    Args:
        article_text: Raw article text
        
    Returns:
        Cleaned article text
    """
    if not article_text:
        return ""
    
    # Remove dates, author names, and extra whitespace
    cleaned = re.sub(r'\b(?:by|author)\s+[A-Za-z\s]+?\|', '', article_text, flags=re.IGNORECASE)
    cleaned = re.sub(r'\b(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},\s+\d{4}\b', '', cleaned)
    cleaned = re.sub(r'\s+', ' ', cleaned).strip()
    
    return cleaned


def extract_key_info(title: str, article_text: str) -> dict:
    """
    Extract key information from title and article text for dynamic post generation.
    
    Args:
        title: Article title
        article_text: Full article content
        
    Returns:
        Dictionary with extracted key information
    """
    
    # Clean and prepare text
    text = article_text or title
    text_lower = text.lower()
    
    # Extract features (look for common tech feature indicators)
    features = []
    feature_patterns = [
        r'features?\s+include[s]?\s+([^.]+)',
        r'new\s+([^.]+)\s+feature',
        r'introduces?\s+([^.]+)',
        r'supports?\s+([^.]+)',
        r'enables?\s+([^.]+)'
    ]
    
    for pattern in feature_patterns:
        matches = re.findall(pattern, text_lower)
        features.extend(matches[:2])  # Limit to avoid too many
    
    # Extract pricing info
    pricing = ""
    price_patterns = [
        r'\$[\d,]+(?:\.\d{2})?',
        r'free',
        r'subscription',
        r'premium',
        r'enterprise',
        r'pricing',
        r'cost'
    ]
    
    for pattern in price_patterns:
        if re.search(pattern, text_lower):
            pricing = "pricing available"
            break
    
    # Determine target audience
    audience_keywords = {
        'developers': ['developer', 'programmer', 'coder', 'dev'],
        'startups': ['startup', 'entrepreneur', 'founder'],
        'businesses': ['business', 'enterprise', 'company'],
        'creators': ['creator', 'designer', 'artist'],
        'students': ['student', 'learner', 'beginner']
    }
    
    audience = "tech professionals"
    for aud_type, keywords in audience_keywords.items():
        if any(keyword in text_lower for keyword in keywords):
            audience = aud_type
            break
    
    # Identify problems solved
    problem_indicators = [
        'solves', 'fixes', 'addresses', 'eliminates', 'reduces',
        'improves', 'optimizes', 'streamlines', 'automates'
    ]
    
    problems_solved = "workflow challenges"
    for indicator in problem_indicators:
        if indicator in text_lower:
            problems_solved = "efficiency and productivity issues"
            break
    
    return {
        'features': features[:3],  # Top 3 features
        'pricing': pricing,
        'audience': audience,
        'problems_solved': problems_solved,
        'summary': text[:200] + "..." if len(text) > 200 else text
    }