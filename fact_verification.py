"""
Fact Verification System for Hallucination Detection

This module provides:
- Layer 3: Post-generation fact checking
- Claim extraction from generated content
- Entailment checking using embeddings
- Regeneration trigger for failed verification
"""

import logging
import re
from typing import List, Tuple, Dict
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

logger = logging.getLogger(__name__)


class FactVerifier:
    """Fact verification system for detecting hallucinations"""
    
    def __init__(self, model_name: str = "sentence-transformers/all-MiniLM-L6-v2"):
        """
        Initialize fact verifier with sentence transformer
        
        Args:
            model_name: Sentence transformer model name
        """
        try:
            self.model = SentenceTransformer(model_name)
            self.similarity_threshold = 0.65  # Adjusted threshold for entailment
            logger.info(f"✅ Fact verifier initialized with {model_name}")
        except Exception as e:
            logger.error(f"❌ Failed to load sentence transformer: {e}")
            raise
    
    def extract_claims(self, generated_text: str) -> List[str]:
        """
        Extract factual claims from generated text
        
        Args:
            generated_text: Generated LinkedIn post content
            
        Returns:
            List of individual claims (sentences)
        """
        # Remove emojis and special formatting
        clean_text = re.sub(r'[🚀💡🔥🌟⚡📈🛠️🎯🤖📱👇☕💬🔍]', '', generated_text)
        clean_text = re.sub(r'[𝐀-𝐳]', lambda m: chr(ord(m.group()) - 0x1D400 + ord('A')) if 'A' <= chr(ord(m.group()) - 0x1D400 + ord('A')) <= 'Z' else chr(ord(m.group()) - 0x1D400 + ord('a')), clean_text)
        
        # Split into sentences
        sentences = re.split(r'[.!?]+', clean_text)
        
        claims = []
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
                
            # Filter out questions, CTAs, and generic statements
            if any(marker in sentence.lower() for marker in [
                'what', 'how', 'why', 'thoughts', 'drop', 'comment', 'share', 'hit me up',
                'let me know', 'would love', 'anyone else', 'what do you think'
            ]):
                continue
                
            # Filter out very short sentences (likely not factual claims)
            if len(sentence) < 20:
                continue
                
            # Keep sentences that likely contain factual claims
            if any(indicator in sentence.lower() for indicator in [
                'features', 'includes', 'provides', 'offers', 'supports', 'integrates',
                'costs', 'price', 'reported', 'improved', 'increased', 'decreased',
                'partnership', 'clients', 'users', 'companies', 'percent', '%',
                'announced', 'launched', 'released', 'update', 'version'
            ]):
                claims.append(sentence.strip())
        
        logger.info(f"📝 Extracted {len(claims)} factual claims from generated text")
        return claims
    
    def check_entailment(self, claim: str, context_chunks: List[str]) -> Tuple[bool, float, str]:
        """
        Check if a claim is entailed by any context chunk
        
        Args:
            claim: Individual claim to verify
            context_chunks: List of retrieved context chunks
            
        Returns:
            Tuple of (is_entailed, max_similarity, best_matching_chunk)
        """
        try:
            # Embed the claim
            claim_embedding = self.model.encode([claim])
            
            # Embed all context chunks
            chunk_embeddings = self.model.encode(context_chunks)
            
            # Calculate similarities
            similarities = cosine_similarity(claim_embedding, chunk_embeddings)[0]
            
            # Find best match
            max_similarity = np.max(similarities)
            best_chunk_idx = np.argmax(similarities)
            best_chunk = context_chunks[best_chunk_idx]
            
            is_entailed = max_similarity >= self.similarity_threshold
            
            return is_entailed, max_similarity, best_chunk
            
        except Exception as e:
            logger.error(f"❌ Entailment check failed: {e}")
            return False, 0.0, ""
    
    def verify_content(self, generated_text: str, retrieved_context: str) -> Dict:
        """
        Verify generated content against retrieved context
        
        Args:
            generated_text: Generated LinkedIn post
            retrieved_context: Retrieved context from RAG
            
        Returns:
            Verification results dictionary
        """
        try:
            # Extract claims from generated text
            claims = self.extract_claims(generated_text)
            
            if not claims:
                logger.info("✅ No factual claims found to verify")
                return {
                    'verified': True,
                    'total_claims': 0,
                    'failed_claims': 0,
                    'failed_claim_details': [],
                    'verification_log': "No factual claims to verify"
                }
            
            # Split context into chunks
            context_chunks = [chunk.strip() for chunk in retrieved_context.split('\n\n') if chunk.strip()]
            
            if not context_chunks:
                logger.warning("⚠️ No context chunks available for verification")
                return {
                    'verified': False,
                    'total_claims': len(claims),
                    'failed_claims': len(claims),
                    'failed_claim_details': [{'claim': claim, 'reason': 'No context available'} for claim in claims],
                    'verification_log': "No context available for verification"
                }
            
            # Verify each claim
            failed_claims = []
            verification_details = []
            
            for i, claim in enumerate(claims, 1):
                is_entailed, similarity, best_chunk = self.check_entailment(claim, context_chunks)
                
                verification_details.append({
                    'claim': claim,
                    'entailed': is_entailed,
                    'similarity': similarity,
                    'best_match': best_chunk[:100] + "..." if len(best_chunk) > 100 else best_chunk
                })
                
                if not is_entailed:
                    failed_claims.append({
                        'claim': claim,
                        'similarity': similarity,
                        'reason': f'Low similarity ({similarity:.3f} < {self.similarity_threshold})'
                    })
                    logger.warning(f"❌ Claim {i} failed: {claim[:50]}... (similarity: {similarity:.3f})")
                else:
                    logger.info(f"✅ Claim {i} verified: {claim[:50]}... (similarity: {similarity:.3f})")
            
            # Determine if verification passed
            failed_count = len(failed_claims)
            total_count = len(claims)
            verification_passed = failed_count <= 1  # Allow 1 failed claim
            
            verification_log = f"VERIFIED: {total_count - failed_count}/{total_count} claims passed"
            if failed_count > 1:
                verification_log = f"REGENERATED: {failed_count} claims uncited"
            
            logger.info(f"📊 Verification complete: {verification_log}")
            
            return {
                'verified': verification_passed,
                'total_claims': total_count,
                'failed_claims': failed_count,
                'failed_claim_details': failed_claims,
                'verification_details': verification_details,
                'verification_log': verification_log
            }
            
        except Exception as e:
            logger.error(f"❌ Content verification failed: {e}")
            return {
                'verified': False,
                'total_claims': 0,
                'failed_claims': 0,
                'failed_claim_details': [],
                'verification_log': f"Verification error: {str(e)}"
            }


def test_fact_verification():
    """Test fact verification system"""
    print("🧪 Testing Fact Verification System")
    print("=" * 50)
    
    # Sample generated content with potential hallucinations
    sample_generated = """
    🚀 Ever wondered how Wall Street handles trillion-dollar models? This changes everything!
    
    𝐀𝐧𝐭𝐡𝐫𝐨𝐩𝐢𝐜 𝐩𝐚𝐫𝐭𝐧𝐞𝐫𝐬 𝐰𝐢𝐭𝐡 𝐄𝐱𝐜𝐞𝐥 just launched with revolutionary features! Claude AI now integrates directly into spreadsheets with cell-level transparency. Major clients like LSEG and NBIM are already seeing 20% productivity gains. The system costs $50 per user monthly and works with Git repositories for version control.
    
    This helps financial analysts track every AI change in their models. AIG improved accuracy from 75% to 90% using these transparency features.
    
    What's your experience with AI in finance? Have you tried similar tools? 💬
    """
    
    # Sample context (ground truth)
    sample_context = """
    Anthropic has announced a major partnership with financial institutions to integrate Claude AI into Excel spreadsheets. The integration provides cell-level transparency and human-in-the-loop validation for financial models.
    
    Major clients include LSEG (London Stock Exchange Group), NBIM (Norway's sovereign wealth fund), and AIG insurance. The system allows financial analysts to track and explain every change made by AI in their spreadsheets.
    
    NBIM reported a 20% productivity gain in their risk modeling workflows. The solution addresses the critical need for explainable AI in high-stakes financial decisions. AIG improved their model accuracy from 75% to 90% using the new transparency features.
    """
    
    try:
        # Initialize verifier
        verifier = FactVerifier()
        
        # Test claim extraction
        claims = verifier.extract_claims(sample_generated)
        print(f"\n📝 Extracted {len(claims)} claims:")
        for i, claim in enumerate(claims, 1):
            print(f"  {i}. {claim}")
        
        # Test verification
        print(f"\n🔍 Verifying claims against context...")
        results = verifier.verify_content(sample_generated, sample_context)
        
        print(f"\n📊 Verification Results:")
        print(f"  Total Claims: {results['total_claims']}")
        print(f"  Failed Claims: {results['failed_claims']}")
        print(f"  Verification Passed: {'✅ Yes' if results['verified'] else '❌ No'}")
        print(f"  Log: {results['verification_log']}")
        
        if results['failed_claim_details']:
            print(f"\n❌ Failed Claims:")
            for i, failed in enumerate(results['failed_claim_details'], 1):
                print(f"  {i}. {failed['claim'][:80]}...")
                print(f"     Reason: {failed['reason']}")
        
        print(f"\n📋 Detailed Verification:")
        for i, detail in enumerate(results['verification_details'], 1):
            status = "✅" if detail['entailed'] else "❌"
            print(f"  {status} Claim {i}: {detail['claim'][:60]}...")
            print(f"     Similarity: {detail['similarity']:.3f}")
            print(f"     Best Match: {detail['best_match']}")
            print()
        
        print("🎉 Fact Verification Test Complete!")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")


if __name__ == "__main__":
    test_fact_verification()