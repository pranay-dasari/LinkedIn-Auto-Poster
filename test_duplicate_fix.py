#!/usr/bin/env python3
"""
Test if the duplicate detection fix is working
"""

import sys
sys.path.append('.')

def test_duplicate_detection():
    """Test the duplicate detection system"""
    print("🧪 TESTING DUPLICATE DETECTION FIX")
    print("=" * 40)
    
    try:
        from ai_fetcher import AIFetcher
        from datetime import datetime, timedelta
        
        fetcher = AIFetcher()
        yesterday = datetime.now() - timedelta(days=1)
        
        print("📋 Testing news fetching with duplicate detection...")
        
        # Test multiple runs
        for run in range(3):
            print(f"\n🔄 Run {run + 1}:")
            items = fetcher.get_daily_sources(yesterday, limit=3)
            
            for i, item in enumerate(items):
                print(f"  {i+1}. {item['title'][:50]}...")
                print(f"     Source: {item['source']}")
                print(f"     URL: {item['link']}")
                
                # Check if it's the problematic URL
                if "2510.15862" in item['link']:
                    print(f"     ❌ DUPLICATE STILL APPEARING!")
                    return False
                else:
                    print(f"     ✅ New article")
        
        print(f"\n✅ SUCCESS: No duplicates found across 3 runs!")
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def check_posted_urls_file():
    """Check if the posted URLs file exists and has content"""
    print(f"\n📁 CHECKING POSTED URLS FILE")
    print("=" * 30)
    
    try:
        with open('posted_urls.txt', 'r') as f:
            urls = [line.strip() for line in f if line.strip()]
        
        print(f"📚 Found {len(urls)} posted URLs:")
        for i, url in enumerate(urls):
            print(f"  {i+1}. {url}")
            
        if "https://huggingface.co/papers/2510.15862" in urls:
            print(f"✅ Problematic URL is marked as posted")
            return True
        else:
            print(f"❌ Problematic URL not found in posted list")
            return False
            
    except FileNotFoundError:
        print(f"❌ posted_urls.txt file not found")
        return False
    except Exception as e:
        print(f"❌ Error reading file: {e}")
        return False

def test_source_diversity():
    """Test if source diversity is working"""
    print(f"\n🎯 TESTING SOURCE DIVERSITY")
    print("=" * 30)
    
    try:
        from ai_fetcher import AIFetcher
        from datetime import datetime, timedelta
        
        fetcher = AIFetcher()
        yesterday = datetime.now() - timedelta(days=1)
        
        sources_used = set()
        
        # Run multiple times to see source diversity
        for run in range(5):
            items = fetcher.get_daily_sources(yesterday, limit=2)
            for item in items:
                sources_used.add(item['source'])
        
        print(f"📊 Sources used across 5 runs: {sources_used}")
        
        if len(sources_used) > 1:
            print(f"✅ Good diversity: {len(sources_used)} different sources")
            return True
        else:
            print(f"⚠️  Limited diversity: Only {len(sources_used)} source(s)")
            return False
            
    except Exception as e:
        print(f"❌ Diversity test failed: {e}")
        return False

if __name__ == "__main__":
    print("🔧 TESTING DUPLICATE POST FIXES")
    print("=" * 35)
    
    test1 = check_posted_urls_file()
    test2 = test_duplicate_detection()
    test3 = test_source_diversity()
    
    print(f"\n📊 TEST RESULTS:")
    print(f"   Posted URLs File: {'✅' if test1 else '❌'}")
    print(f"   Duplicate Detection: {'✅' if test2 else '❌'}")
    print(f"   Source Diversity: {'✅' if test3 else '❌'}")
    
    if test1 and test2 and test3:
        print(f"\n🎉 SUCCESS: All fixes are working!")
        print(f"   Your LinkedIn Auto-Poster should now post different articles")
    else:
        print(f"\n⚠️  Some issues remain - check output above")