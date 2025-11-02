#!/usr/bin/env python3
"""
Test the fixed BART system with proper viral formatting
"""

import sys
sys.path.append('.')

def test_fixed_bart_generation():
    """Test BART with viral templates"""
    print("🧪 Testing Fixed BART + Viral Templates")
    print("=" * 50)
    
    # Test data matching your example
    test_title = "PokeeResearch: Effective Deep Research via Reinforcement Learning from AI Feedback and Robust Reasoning Scaffold"
    test_context = """PokeeResearch-7B, a 7B-parameter deep research agent, achieves state-of-the-art performance using reinforcement learning and chain-of-thought reasoning to enhance robustness and alignment. Tool-augmented large language models (LLMs) are emerging as deep research agents, systems that decompose complex queries, retrieve external evidence, and synthesize grounded responses. Yet current agents remain limited by shallow retrieval, weak alignment metrics, and brittle tool-use behavior. We introduce PokeeResearch-7B, a 7B-parameter deep research agent built under a unified ReinforcementLearning framework for robustness, alignment, and scalability."""
    
    try:
        from llm_content_generator import generate_with_bart
        
        print(f"📝 Title: {test_title}")
        print(f"📝 Context: {test_context[:100]}...")
        
        # Test with format 1 (Friend-Like Chat)
        result = generate_with_bart(test_context, 1, test_title)
        
        print(f"\n✅ Generated Post ({len(result)} chars):")
        print("=" * 40)
        print(result)
        print("=" * 40)
        
        # Check if it has all required elements
        checks = {
            "Has hook": any(hook in result for hook in [
                "just stumbled on this!", "Breaking:", "What if AI could", 
                "Just came across this gem:", "Hold on, this is huge:",
                "Quick heads-up:", "You won't believe", "AI alert:",
                "Techies, check this out:", "Everyone, this is wild:",
                "Bhai, this changes everything:", "Just saw this"
            ]),
            "Has bold title": "𝐏𝐨𝐤𝐞𝐞𝐑𝐞𝐬𝐞𝐚𝐫𝐜𝐡" in result,
            "Has reference link": "𝐂𝐡𝐞𝐜𝐤 𝐭𝐡𝐞 𝐟𝐢𝐫𝐬𝐭 𝐜𝐨𝐦𝐦𝐞𝐧𝐭" in result,
            "Has hashtags": "#" in result,
            "Has LinkedIn fam": "LinkedIn fam" in result
        }
        
        print(f"\n📊 Quality Checks:")
        for check, passed in checks.items():
            print(f"  {'✅' if passed else '❌'} {check}")
        
        all_passed = all(checks.values())
        print(f"\n🎯 Overall: {'✅ PERFECT' if all_passed else '⚠️ NEEDS FIXES'}")
        
        return all_passed
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False

def test_all_formats():
    """Test all 5 viral formats"""
    print("\n🎨 Testing All Viral Formats")
    print("=" * 35)
    
    test_context = "AI researchers released PokeeResearch-7B with reinforcement learning capabilities."
    test_title = "PokeeResearch: New AI Research Agent"
    
    format_names = [
        "Question-Driven",
        "Friend-Like Chat", 
        "Curiosity Builder",
        "Storytelling Arc",
        "Insightful Bites"
    ]
    
    try:
        from llm_content_generator import generate_with_bart
        
        for i in range(5):
            print(f"\n📝 Format {i}: {format_names[i]}")
            print("-" * 30)
            
            result = generate_with_bart(test_context, i, test_title)
            
            # Show preview
            preview = result[:200] + "..." if len(result) > 200 else result
            print(preview)
            
            # Check key elements
            has_hook = any(hook in result for hook in [
                "just stumbled", "Breaking", "What if", "came across", "this is huge",
                "heads-up", "won't believe", "AI alert", "check this out", "this is wild",
                "changes everything", "saw this"
            ])
            has_ref_link = "𝐂𝐡𝐞𝐜𝐤 𝐭𝐡𝐞 𝐟𝐢𝐫𝐬𝐭 𝐜𝐨𝐦𝐦𝐞𝐧𝐭" in result
            
            print(f"Hook: {'✅' if has_hook else '❌'} | Ref Link: {'✅' if has_ref_link else '❌'}")
        
        return True
        
    except Exception as e:
        print(f"❌ Format test failed: {e}")
        return False

if __name__ == "__main__":
    print("🚀 BART Viral Format Fix Test")
    print("=" * 35)
    
    test1 = test_fixed_bart_generation()
    test2 = test_all_formats()
    
    print(f"\n📊 FINAL RESULTS:")
    print(f"Main Test: {'✅ PASS' if test1 else '❌ FAIL'}")
    print(f"Format Test: {'✅ PASS' if test2 else '❌ FAIL'}")
    
    if test1 and test2:
        print("\n🎉 SUCCESS: BART now generates proper viral posts!")
    else:
        print("\n⚠️ Issues found - check output above")