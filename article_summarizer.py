#!/usr/bin/env python3
"""
Article Summarization Service with Gemini 2.5 Flash + BART Fallback

This module provides:
- Primary: Google Gemini 2.5 Flash API for high-quality summarization
- Fallback: Local BART model for reliability when API fails
- Graceful error handling and service continuity
- Configuration via .env file
"""

import os
import logging
import time
from typing import Optional, Dict, Any
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)

class ArticleSummarizer:
    """
    Dual-service article summarizer with Gemini primary and BART fallback
    """
    
    def __init__(self):
        """Initialize the summarizer with both services"""
        self.gemini_client = None
        self.bart_model = None
        self.bart_tokenizer = None
        
        # Load configuration from .env
        self.gemini_api_key = os.getenv("GEMINI_API_KEY")
        self.gemini_model = os.getenv("GEMINI_MODEL", "gemini-2.0-flash-exp")
        self.gemini_max_tokens = int(os.getenv("GEMINI_MAX_TOKENS", "1000"))
        self.gemini_temperature = float(os.getenv("GEMINI_TEMPERATURE", "0.3"))
        
        self.bart_model_name = os.getenv("SUMMARIZATION_MODEL", "facebook/bart-large-cnn")
        self.device = os.getenv("DEVICE", "cpu")
        self.bart_max_length = int(os.getenv("BART_MAX_LENGTH", "180"))
        self.bart_min_length = int(os.getenv("BART_MIN_LENGTH", "60"))
        
        # Initialize Gemini client
        self._init_gemini_client()
        
        logger.info("✅ ArticleSummarizer initialized with Gemini + BART fallback")
    
    def _init_gemini_client(self):
        """Initialize Gemini client if API key is available"""
        if not self.gemini_api_key or self.gemini_api_key == "your_gemini_api_key_here":
            logger.warning("⚠️ Gemini API key not configured, will use BART fallback only")
            return
        
        try:
            import google.generativeai as genai
            
            genai.configure(api_key=self.gemini_api_key)
            self.gemini_client = genai.GenerativeModel(self.gemini_model)
            
            logger.info(f"✅ Gemini client initialized: {self.gemini_model}")
            
        except ImportError:
            logger.error("❌ google-generativeai not installed. Run: pip install google-generativeai")
            self.gemini_client = None
        except Exception as e:
            logger.error(f"❌ Failed to initialize Gemini client: {e}")
            self.gemini_client = None
    
    def _load_bart_model(self):
        """Lazy load BART model when needed"""
        if self.bart_model is not None and self.bart_tokenizer is not None:
            return True
        
        try:
            from transformers import BartForConditionalGeneration, BartTokenizer
            
            logger.info(f"Loading BART model ({self.bart_model_name})...")
            
            self.bart_tokenizer = BartTokenizer.from_pretrained(self.bart_model_name)
            self.bart_model = BartForConditionalGeneration.from_pretrained(self.bart_model_name).to(self.device)
            
            logger.info("✅ BART model loaded successfully")
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to load BART model: {e}")
            return False
    
    def _summarize_with_gemini(self, article_text: str) -> Optional[str]:
        """
        Summarize article using Gemini 2.5 Flash
        
        Args:
            article_text: Full article text to summarize
            
        Returns:
            Summary text or None if failed
        """
        if not self.gemini_client:
            logger.debug("Gemini client not available, skipping")
            return None
        
        try:
            # Create summarization prompt
            prompt = f"""
Please provide a concise, factual summary of the following article. Focus on:
- Key technical details and innovations
- Main findings or announcements
- Practical implications
- Keep it under 150 words
- Use clear, engaging language suitable for LinkedIn

Article:
{article_text[:4000]}  # Limit input to avoid token limits
"""
            
            logger.info("🤖 Generating summary with Gemini 2.5 Flash...")
            
            # Generate summary with Gemini
            response = self.gemini_client.generate_content(
                prompt,
                generation_config={
                    "max_output_tokens": self.gemini_max_tokens,
                    "temperature": self.gemini_temperature,
                }
            )
            
            if response and response.text:
                summary = response.text.strip()
                logger.info(f"✅ Gemini summary generated: {len(summary)} characters")
                return summary
            else:
                logger.warning("⚠️ Gemini returned empty response")
                return None
                
        except Exception as e:
            error_msg = str(e).lower()
            
            # Check for specific API errors
            if any(keyword in error_msg for keyword in ['quota', 'limit', 'rate']):
                logger.warning(f"⚠️ Gemini API quota/rate limit: {e}")
            elif any(keyword in error_msg for keyword in ['unavailable', 'timeout', 'connection']):
                logger.warning(f"⚠️ Gemini API unavailable: {e}")
            elif 'api_key' in error_msg or 'authentication' in error_msg:
                logger.error(f"❌ Gemini API authentication error: {e}")
            else:
                logger.error(f"❌ Gemini API error: {e}")
            
            return None
    
    def _summarize_with_bart(self, article_text: str) -> Optional[str]:
        """
        Summarize article using local BART model
        
        Args:
            article_text: Full article text to summarize
            
        Returns:
            Summary text or None if failed
        """
        if not self._load_bart_model():
            logger.error("❌ BART model not available")
            return None
        
        try:
            logger.info("🤖 Generating summary with BART (fallback)...")
            
            # Tokenize input
            inputs = self.bart_tokenizer(
                [article_text], 
                max_length=1024, 
                return_tensors="pt", 
                truncation=True
            )
            
            # Generate summary
            summary_ids = self.bart_model.generate(
                inputs["input_ids"].to(self.device),
                num_beams=4,
                min_length=self.bart_min_length,
                max_length=self.bart_max_length,
                early_stopping=True
            )
            
            # Decode summary
            summary = self.bart_tokenizer.decode(summary_ids[0], skip_special_tokens=True)
            
            logger.info(f"✅ BART summary generated: {len(summary)} characters")
            return summary
            
        except Exception as e:
            logger.error(f"❌ BART summarization failed: {e}")
            return None
    
    def summarize_article(self, article_text: str, title: str = "") -> Dict[str, Any]:
        """
        Summarize article with Gemini primary + BART fallback
        
        Args:
            article_text: Full article text to summarize
            title: Article title (optional, for context)
            
        Returns:
            Dictionary with summary, service used, and metadata
        """
        if not article_text or len(article_text.strip()) < 50:
            return {
                "summary": "Article too short to summarize",
                "service_used": "none",
                "success": False,
                "error": "Insufficient content"
            }
        
        logger.info(f"📰 Summarizing article: {title[:50]}..." if title else "📰 Summarizing article...")
        
        start_time = time.time()
        
        # Try Gemini first (primary service)
        gemini_summary = self._summarize_with_gemini(article_text)
        
        if gemini_summary:
            duration = time.time() - start_time
            return {
                "summary": gemini_summary,
                "service_used": "gemini",
                "model": self.gemini_model,
                "success": True,
                "duration_seconds": round(duration, 2),
                "character_count": len(gemini_summary)
            }
        
        # Fallback to BART if Gemini fails
        logger.info("🔄 Falling back to BART model...")
        bart_summary = self._summarize_with_bart(article_text)
        
        if bart_summary:
            duration = time.time() - start_time
            return {
                "summary": bart_summary,
                "service_used": "bart",
                "model": self.bart_model_name,
                "success": True,
                "duration_seconds": round(duration, 2),
                "character_count": len(bart_summary)
            }
        
        # Both services failed
        duration = time.time() - start_time
        return {
            "summary": "Unable to generate summary - both services failed",
            "service_used": "none",
            "success": False,
            "duration_seconds": round(duration, 2),
            "error": "Both Gemini and BART services failed"
        }
    
    def get_service_status(self) -> Dict[str, Any]:
        """
        Get status of both summarization services
        
        Returns:
            Dictionary with service availability status
        """
        status = {
            "gemini": {
                "available": self.gemini_client is not None,
                "model": self.gemini_model,
                "api_key_configured": bool(self.gemini_api_key and self.gemini_api_key != "your_gemini_api_key_here")
            },
            "bart": {
                "available": self._load_bart_model(),
                "model": self.bart_model_name,
                "device": self.device
            }
        }
        
        return status


# Convenience function for direct usage
def summarize_article(article_text: str, title: str = "") -> Dict[str, Any]:
    """
    Convenience function to summarize an article
    
    Args:
        article_text: Full article text to summarize
        title: Article title (optional)
        
    Returns:
        Dictionary with summary and metadata
    """
    summarizer = ArticleSummarizer()
    return summarizer.summarize_article(article_text, title)


# Test function
def test_summarizer():
    """Test the summarizer with sample content"""
    print("🧪 Testing Article Summarizer")
    print("=" * 40)
    
    # Sample article
    sample_article = """
    Researchers at Google DeepMind have announced a breakthrough in artificial intelligence with the release of Gemini 2.0, a new multimodal AI model that significantly outperforms previous versions. The model demonstrates remarkable capabilities in understanding and generating text, images, and code simultaneously.
    
    Key improvements include a 40% increase in reasoning accuracy, enhanced code generation capabilities, and better multilingual support. The model uses a novel architecture that combines transformer networks with advanced attention mechanisms, allowing it to process multiple types of input more efficiently.
    
    In benchmark tests, Gemini 2.0 achieved state-of-the-art results on several industry-standard evaluations, including MMLU, HumanEval, and HellaSwag. The model also shows improved safety measures and reduced hallucination rates compared to earlier versions.
    
    Google plans to integrate Gemini 2.0 into various products including Google Search, Gmail, and Google Workspace applications. The company expects the rollout to begin in early 2024, with API access available for developers through Google Cloud Platform.
    """
    
    # Test summarization
    summarizer = ArticleSummarizer()
    
    # Check service status
    status = summarizer.get_service_status()
    print("📊 Service Status:")
    print(f"   Gemini: {'✅' if status['gemini']['available'] else '❌'} ({status['gemini']['model']})")
    print(f"   BART: {'✅' if status['bart']['available'] else '❌'} ({status['bart']['model']})")
    
    # Test summarization
    result = summarizer.summarize_article(sample_article, "Google Announces Gemini 2.0 AI Model")
    
    print(f"\n📝 Summarization Result:")
    print(f"   Service Used: {result['service_used']}")
    print(f"   Success: {'✅' if result['success'] else '❌'}")
    print(f"   Duration: {result.get('duration_seconds', 0)} seconds")
    print(f"   Characters: {result.get('character_count', 0)}")
    print(f"\n📄 Summary:")
    print(f"   {result['summary']}")


if __name__ == "__main__":
    test_summarizer()