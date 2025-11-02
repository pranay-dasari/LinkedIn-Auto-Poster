#!/usr/bin/env python3
"""
Test the new Gemini + BART summarization system
"""

import sys
sys.path.append('.')

def test_summarizer_services():
    """Test both Gemini and BART services"""
    print("🧪 TESTING GEMINI + BART SUMMARIZATION SYSTEM")
    print("=" * 55)
    
    try:
        from article_summarizer import ArticleSummarizer
        
        # Initialize summarizer
        summarizer = ArticleSummarizer()
        
        # Check service status
        print("📊 Service Status Check:")
        status = summarizer.get_service_status()
        
        print(f"   🤖 Gemini 2.5 Flash:")
        print(f"      Available: {'✅' if status['gemini']['available'] else '❌'}")
        print(f"      Model: {status['gemini']['model']}")
        print(f"      API Key: {'✅ Configured' if status['gemini']['api_key_configured'] else '❌ Not configured'}")
        
        print(f"   🤖 BART Fallback:")
        print(f"      Available: {'✅' if status['bart']['available'] else '❌'}")
        print(f"      Model: {status['bart']['model']}")
        print(f"      Device: {status['bart']['device']}")
        
        return summarizer, status
        
    except Exception as e:
        print(f"❌ Failed to initialize summarizer: {e}")
        return None, None

def test_summarization():
    """Test article summarization with sample content"""
    print(f"\n📝 Testing Article Summarization:")
    print("=" * 35)
    
    # Sample article about AI/tech
    sample_article = """
    Researchers at OpenAI have announced GPT-5, a groundbreaking language model that represents a significant leap forward in artificial intelligence capabilities. The new model demonstrates unprecedented performance across multiple domains including natural language understanding, code generation, mathematical reasoning, and creative writing.
    
    Key technical improvements include a novel architecture that combines transformer networks with advanced memory mechanisms, allowing the model to maintain context over much longer conversations. The training process utilized a massive dataset of over 50 trillion tokens, incorporating diverse sources including scientific papers, code repositories, and multilingual text.
    
    In benchmark evaluations, GPT-5 achieved remarkable results: 95% accuracy on the MMLU benchmark (compared to 86% for GPT-4), 89% on HumanEval coding tasks, and demonstrated human-level performance on complex reasoning problems. The model also shows significant improvements in factual accuracy and reduced hallucination rates.
    
    Safety measures have been enhanced with advanced alignment techniques and robust content filtering. The model underwent extensive red-teaming exercises and demonstrates better adherence to ethical guidelines while maintaining creative capabilities.
    
    OpenAI plans to release GPT-5 through their API platform starting next month, with pricing expected to be competitive with current offerings. The company also announced partnerships with major cloud providers to ensure global availability and scalability.
    """
    
    try:
        from article_summarizer import summarize_article
        
        # Test summarization
        result = summarize_article(sample_article, "OpenAI Announces GPT-5 Language Model")
        
        print(f"📊 Summarization Results:")
        print(f"   Service Used: {result['service_used'].upper()}")
        print(f"   Success: {'✅' if result['success'] else '❌'}")
        print(f"   Duration: {result.get('duration_seconds', 0)} seconds")
        print(f"   Characters: {result.get('character_count', 0)}")
        
        if result['success']:
            print(f"\n📄 Generated Summary:")
            print(f"   {result['summary']}")
        else:
            print(f"\n❌ Error: {result.get('error', 'Unknown error')}")
        
        return result
        
    except Exception as e:
        print(f"❌ Summarization test failed: {e}")
        import traceback
        traceback.print_exc()
        return None

def test_integration_with_content_generator():
    """Test integration with the main content generator"""
    print(f"\n🔄 Testing Integration with Content Generator:")
    print("=" * 45)
    
    try:
        from llm_content_generator import generate_with_summarizer
        
        # Test context
        test_context = """
        Google has released Gemini 2.0, a new multimodal AI model that significantly outperforms previous versions. The model demonstrates remarkable capabilities in understanding and generating text, images, and code simultaneously. Key improvements include a 40% increase in reasoning accuracy, enhanced code generation capabilities, and better multilingual support.
        """
        
        test_title = "Google Releases Gemini 2.0 Multimodal AI Model"
        test_url = "https://example.com/gemini-2-release"
        
        print(f"📝 Testing viral post generation...")
        
        # Generate viral post
        result = generate_with_summarizer(test_context, 1, test_title, test_url)
        
        print(f"✅ Generated Viral Post ({len(result)} chars):")
        print("=" * 60)
        print(result)
        print("=" * 60)
        
        # Check if it contains expected elements
        checks = {
            "Has hook": any(hook in result.lower() for hook in [
                "just stumbled", "breaking", "what if", "came across", "this is huge",
                "heads-up", "won't believe", "ai alert", "check this out", "this is wild",
                "changes everything", "saw this"
            ]),
            "Has bold title": "𝐆" in result or "𝐠" in result,  # Unicode bold
            "Has reference link": "𝐫𝐞𝐟𝐞𝐫𝐞𝐧𝐜𝐞 𝐥𝐢𝐧𝐤:" in result,
            "Has URL": test_url in result,
            "Has hashtags": "#" in result
        }
        
        print(f"\n📊 Quality Checks:")
        for check, passed in checks.items():
            print(f"   {'✅' if passed else '❌'} {check}")
        
        all_passed = all(checks.values())
        print(f"\n🎯 Overall: {'✅ PERFECT' if all_passed else '⚠️ NEEDS REVIEW'}")
        
        return all_passed
        
    except Exception as e:
        print(f"❌ Integration test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_fallback_behavior():
    """Test fallback behavior when Gemini fails"""
    print(f"\n🔄 Testing Fallback Behavior:")
    print("=" * 30)
    
    try:
        from article_summarizer import ArticleSummarizer
        
        # Create summarizer with invalid Gemini key to test fallback
        summarizer = ArticleSummarizer()
        
        # Temporarily disable Gemini to test BART fallback
        original_client = summarizer.gemini_client
        summarizer.gemini_client = None
        
        print("🔧 Temporarily disabled Gemini to test BART fallback...")
        
        # Test summarization (should use BART)
        test_text = "AI researchers have developed a new neural network architecture that improves performance on language tasks."
        result = summarizer.summarize_article(test_text, "New Neural Network Architecture")
        
        print(f"📊 Fallback Test Results:")
        print(f"   Service Used: {result['service_used'].upper()}")
        print(f"   Success: {'✅' if result['success'] else '❌'}")
        
        if result['service_used'] == 'bart':
            print(f"✅ Fallback working correctly - BART used when Gemini unavailable")
        else:
            print(f"⚠️ Unexpected service used: {result['service_used']}")
        
        # Restore original client
        summarizer.gemini_client = original_client
        
        return result['service_used'] == 'bart'
        
    except Exception as e:
        print(f"❌ Fallback test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 GEMINI + BART SUMMARIZATION SYSTEM TESTS")
    print("=" * 50)
    
    # Test 1: Service initialization
    summarizer, status = test_summarizer_services()
    
    if not summarizer:
        print("❌ Cannot proceed - summarizer initialization failed")
        return
    
    # Test 2: Basic summarization
    summary_result = test_summarization()
    
    # Test 3: Integration with content generator
    integration_result = test_integration_with_content_generator()
    
    # Test 4: Fallback behavior
    fallback_result = test_fallback_behavior()
    
    # Final summary
    print(f"\n📊 TEST SUMMARY:")
    print("=" * 20)
    print(f"   Service Init: {'✅' if summarizer else '❌'}")
    print(f"   Summarization: {'✅' if summary_result and summary_result['success'] else '❌'}")
    print(f"   Integration: {'✅' if integration_result else '❌'}")
    print(f"   Fallback: {'✅' if fallback_result else '❌'}")
    
    if summarizer and summary_result and integration_result and fallback_result:
        print(f"\n🎉 ALL TESTS PASSED!")
        print(f"   ✅ Gemini + BART summarization system is working")
        print(f"   ✅ Graceful fallback implemented")
        print(f"   ✅ Integration with viral post generation complete")
        print(f"   ✅ Ready for production use")
    else:
        print(f"\n⚠️ Some tests failed - check output above")

if __name__ == "__main__":
    main()