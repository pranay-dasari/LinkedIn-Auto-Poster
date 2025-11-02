#!/usr/bin/env python3
"""
Test to verify the system is using prompts.py templates correctly
"""

import sys
sys.path.append('.')

def test_prompts_py_usage():
    """Test that the system uses prompts.py templates"""
    print("🧪 TESTING PROMPTS.PY USAGE")
    print("=" * 35)
    
    # Test data
    test_title = "New AI Model Released"
    test_context = "Researchers developed an advanced AI model with improved capabilities."
    test_url = "https://example.com/ai-model"
    
    try:
        # Test 1: Direct prompts.py usage
        print("📋 Test 1: Direct prompts.py usage")
        from prompts import build_viral_prompt, DYNAMIC_POST_FORMATS
        
        direct_result = build_viral_prompt(1, test_title, test_context, test_url)
        
        print(f"✅ Direct prompts.py call successful")
        print(f"   Length: {len(direct_result)} chars")
        print(f"   Contains hook: {'✅' if any(hook in direct_result.lower() for hook in ['just stumbled', 'breaking', 'what if', 'came across', 'this is huge']) else '❌'}")
        print(f"   Contains bold title: {'✅' if '𝐍𝐞𝐰' in direct_result or '𝐧𝐞𝐰' in direct_result else '❌'}")
        print(f"   Contains reference link: {'✅' if '𝐫𝐞𝐟𝐞𝐫𝐞𝐧𝐜𝐞 𝐥𝐢𝐧𝐤:' in direct_result else '❌'}")
        print(f"   Contains URL: {'✅' if test_url in direct_result else '❌'}")
        
        # Test 2: Through content generator
        print(f"\n📋 Test 2: Through llm_content_generator")
        from llm_content_generator import generate_with_summarizer
        
        generator_result = generate_with_summarizer(test_context, 1, test_title, test_url)
        
        print(f"✅ Content generator call successful")
        print(f"   Length: {len(generator_result)} chars")
        print(f"   Contains hook: {'✅' if any(hook in generator_result.lower() for hook in ['just stumbled', 'breaking', 'what if', 'came across', 'this is huge']) else '❌'}")
        print(f"   Contains bold title: {'✅' if '𝐍𝐞𝐰' in generator_result or '𝐧𝐞𝐰' in generator_result else '❌'}")
        print(f"   Contains reference link: {'✅' if '𝐫𝐞𝐟𝐞𝐫𝐞𝐧𝐜𝐞 𝐥𝐢𝐧𝐤:' in generator_result else '❌'}")
        print(f"   Contains URL: {'✅' if test_url in generator_result else '❌'}")
        
        # Test 3: Compare results
        print(f"\n📋 Test 3: Comparing Results")
        
        # Check if both use similar structure (indicating prompts.py usage)
        direct_has_linkedin_fam = "LinkedIn fam" in direct_result
        generator_has_linkedin_fam = "LinkedIn fam" in generator_result
        
        direct_has_hashtags = "#TechUpdates" in direct_result or "#AI" in direct_result
        generator_has_hashtags = "#TechUpdates" in generator_result or "#AI" in generator_result
        
        print(f"   Both use 'LinkedIn fam': {'✅' if direct_has_linkedin_fam and generator_has_linkedin_fam else '❌'}")
        print(f"   Both use hashtags: {'✅' if direct_has_hashtags and generator_has_hashtags else '❌'}")
        
        # Test 4: Show actual outputs
        print(f"\n📄 Direct prompts.py output:")
        print("=" * 50)
        print(direct_result[:300] + "..." if len(direct_result) > 300 else direct_result)
        
        print(f"\n📄 Content generator output:")
        print("=" * 50)
        print(generator_result[:300] + "..." if len(generator_result) > 300 else generator_result)
        
        # Determine if prompts.py is being used
        using_prompts = (
            direct_has_linkedin_fam and generator_has_linkedin_fam and
            direct_has_hashtags and generator_has_hashtags
        )
        
        return using_prompts, direct_result, generator_result
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False, "", ""

def test_all_formats():
    """Test all 5 formats to ensure they use prompts.py"""
    print(f"\n🎨 TESTING ALL FORMATS FROM PROMPTS.PY")
    print("=" * 40)
    
    test_context = "AI breakthrough announced by researchers"
    test_title = "AI Breakthrough"
    test_url = "https://example.com/breakthrough"
    
    try:
        from llm_content_generator import generate_with_summarizer
        from prompts import get_format_name
        
        all_using_prompts = True
        
        for i in range(5):
            print(f"\n📝 Format {i}: {get_format_name(i)}")
            print("-" * 30)
            
            result = generate_with_summarizer(test_context, i, test_title, test_url)
            
            # Check for prompts.py indicators
            has_ref_link = "𝐫𝐞𝐟𝐞𝐫𝐞𝐧𝐜𝐞 𝐥𝐢𝐧𝐤:" in result
            has_url = test_url in result
            has_hook = any(hook in result.lower() for hook in [
                'just stumbled', 'breaking', 'what if', 'came across', 'this is huge',
                'heads-up', 'won\'t believe', 'ai alert', 'check this out', 'this is wild',
                'changes everything', 'saw this'
            ])
            
            format_using_prompts = has_ref_link and has_url and has_hook
            
            print(f"   Hook: {'✅' if has_hook else '❌'}")
            print(f"   Ref Link: {'✅' if has_ref_link else '❌'}")
            print(f"   URL: {'✅' if has_url else '❌'}")
            print(f"   Using prompts.py: {'✅' if format_using_prompts else '❌'}")
            
            if not format_using_prompts:
                all_using_prompts = False
                print(f"   ⚠️ Format {i} not using prompts.py properly!")
        
        return all_using_prompts
        
    except Exception as e:
        print(f"❌ Format test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🔍 VERIFYING PROMPTS.PY USAGE")
    print("=" * 30)
    
    # Test basic usage
    using_prompts, direct, generator = test_prompts_py_usage()
    
    # Test all formats
    all_formats_ok = test_all_formats()
    
    # Final verdict
    print(f"\n🎯 FINAL VERDICT:")
    print("=" * 20)
    print(f"   Basic Usage: {'✅ Using prompts.py' if using_prompts else '❌ NOT using prompts.py'}")
    print(f"   All Formats: {'✅ All formats OK' if all_formats_ok else '❌ Some formats broken'}")
    
    if using_prompts and all_formats_ok:
        print(f"\n🎉 SUCCESS: System is correctly using prompts.py!")
        print(f"   ✅ Viral hooks from prompts.py")
        print(f"   ✅ Dynamic templates from DYNAMIC_POST_FORMATS")
        print(f"   ✅ Reference links properly formatted")
        print(f"   ✅ All 5 formats working correctly")
    else:
        print(f"\n⚠️ ISSUE: System is NOT using prompts.py correctly")
        print(f"   Check the generate_with_summarizer function")
        print(f"   Ensure build_viral_prompt is being called")

if __name__ == "__main__":
    main()