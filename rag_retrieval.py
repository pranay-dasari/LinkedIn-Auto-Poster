"""
RAG Retrieval System for Hallucination Prevention

This module provides:
- Layer 1: RAG retrieval using sentence-transformers
- Article chunking and embedding
- Context retrieval for grounding
- Local model processing (no API costs)
"""

import logging
import re
from typing import List, Tuple
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

logger = logging.getLogger(__name__)


class RAGRetriever:
    """RAG retrieval system for grounding LLM responses"""
    
    def __init__(self, model_name: str = "sentence-transformers/all-MiniLM-L6-v2"):
        """
        Initialize RAG retriever with local sentence transformer
        
        Args:
            model_name: Sentence transformer model name
        """
        try:
            self.model = SentenceTransformer(model_name)
            logger.info(f"✅ RAG retriever initialized with {model_name}")
        except Exception as e:
            logger.error(f"❌ Failed to load sentence transformer: {e}")
            raise
    
    def chunk_article(self, article_text: str, max_chunk_size: int = 600) -> List[str]:
        """
        Split article into chunks of maximum 600 characters each
        
        Args:
            article_text: Full article text
            max_chunk_size: Maximum characters per chunk
            
        Returns:
            List of text chunks
        """
        if not article_text or len(article_text.strip()) == 0:
            return []
        
        # Clean the text first
        cleaned_text = re.sub(r'\s+', ' ', article_text.strip())
        
        # Split by sentences first to maintain coherence
        sentences = re.split(r'[.!?]+', cleaned_text)
        
        chunks = []
        current_chunk = ""
        
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
                
            # If adding this sentence would exceed limit, save current chunk
            if len(current_chunk) + len(sentence) + 1 > max_chunk_size:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                current_chunk = sentence
            else:
                if current_chunk:
                    current_chunk += ". " + sentence
                else:
                    current_chunk = sentence
        
        # Add the last chunk
        if current_chunk:
            chunks.append(current_chunk.strip())
        
        # Filter out very short chunks (less than 50 characters)
        chunks = [chunk for chunk in chunks if len(chunk) >= 50]
        
        logger.info(f"📄 Article chunked into {len(chunks)} pieces (max {max_chunk_size} chars each)")
        return chunks
    
    def retrieve_context(self, article_text: str, query: str = "key features, audience, partners, clients, metrics, problems solved", top_k: int = 5) -> str:
        """
        Retrieve top-k most relevant chunks for grounding
        
        Args:
            article_text: Full article text
            query: Query for retrieval
            top_k: Number of top chunks to retrieve
            
        Returns:
            Retrieved context joined with double newlines
        """
        try:
            # Step 1: Chunk the article
            chunks = self.chunk_article(article_text)
            
            if not chunks:
                logger.warning("⚠️ No chunks created from article")
                return article_text[:1200] if article_text else ""
            
            # Step 2: Embed all chunks and query
            logger.info(f"🔍 Embedding {len(chunks)} chunks and query...")
            chunk_embeddings = self.model.encode(chunks)
            query_embedding = self.model.encode([query])
            
            # Step 3: Calculate similarities
            similarities = cosine_similarity(query_embedding, chunk_embeddings)[0]
            
            # Step 4: Get top-k chunks
            top_indices = np.argsort(similarities)[-top_k:][::-1]  # Descending order
            
            retrieved_chunks = []
            for idx in top_indices:
                score = similarities[idx]
                chunk = chunks[idx]
                retrieved_chunks.append(chunk)
                logger.info(f"📋 Retrieved chunk {idx+1} (similarity: {score:.3f}): {chunk[:100]}...")
            
            # Step 5: Join with double newlines
            retrieved_context = "\n\n".join(retrieved_chunks)
            
            logger.info(f"✅ Retrieved context: {len(retrieved_context)} characters from top {len(retrieved_chunks)} chunks")
            return retrieved_context
            
        except Exception as e:
            logger.error(f"❌ RAG retrieval failed: {e}")
            # Fallback to truncated article
            return article_text[:1200] if article_text else ""


def test_rag_retrieval():
    """Test RAG retrieval system"""
    print("🧪 Testing RAG Retrieval System")
    print("=" * 50)
    
    # Sample article for testing
    sample_article = """
    Anthropic has announced a major partnership with financial institutions to integrate Claude AI 
    into Excel spreadsheets. The integration provides cell-level transparency and human-in-the-loop 
    validation for financial models. Major clients include LSEG (London Stock Exchange Group), 
    NBIM (Norway's sovereign wealth fund), and AIG insurance. The system allows financial analysts 
    to track and explain every change made by AI in their spreadsheets. NBIM reported a 20% 
    productivity gain in their risk modeling workflows. The solution addresses the critical need 
    for explainable AI in high-stakes financial decisions. Claude connects to LSEG's live market 
    data feeds to provide real-time analysis. AIG improved their model accuracy from 75% to 90% 
    using the new transparency features. The integration costs $50 per user per month for enterprise 
    clients. Financial regulators have praised the human-in-the-loop approach for maintaining 
    accountability in AI-driven decisions.
    """
    
    try:
        # Initialize retriever
        retriever = RAGRetriever()
        
        # Test chunking
        chunks = retriever.chunk_article(sample_article)
        print(f"\n📄 Created {len(chunks)} chunks:")
        for i, chunk in enumerate(chunks, 1):
            print(f"  Chunk {i}: {chunk[:100]}...")
        
        # Test retrieval
        print(f"\n🔍 Retrieving context...")
        retrieved_context = retriever.retrieve_context(sample_article)
        
        print(f"\n✅ Retrieved Context ({len(retrieved_context)} chars):")
        print("-" * 50)
        print(retrieved_context)
        print("-" * 50)
        
        # Test with different query
        custom_query = "partnerships, clients, financial institutions"
        custom_context = retriever.retrieve_context(sample_article, custom_query)
        
        print(f"\n🎯 Custom Query Result ({len(custom_context)} chars):")
        print("-" * 50)
        print(custom_context)
        print("-" * 50)
        
        print("\n🎉 RAG Retrieval Test Complete!")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")


if __name__ == "__main__":
    test_rag_retrieval()