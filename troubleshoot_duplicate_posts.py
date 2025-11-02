#!/usr/bin/env python3
"""
Troubleshoot why the same article keeps getting posted
"""

import sys
sys.path.append('.')

from datetime import datetime, timedelta

def test_news_fetching_diversity():
    """Test if news fetching is returning diverse articles"""
    print("🔍 TROUBLESHOOTING DUPLICATE POSTS")
    print("=" * 50)
    
    print("📰 Testing AI News Fetcher Diversity...")
    
    try:
        from ai_fetcher import AIFetcher
        
        fetcher = AIFetcher()
        yesterday = datetime.now() - timedelta(days=1)
        
        # Test multiple fetches to see if we get the same results
        print(f"🕐 Fetch 1:")
        items1 = fetcher.get_daily_sources(yesterday, limit=5)
        for i, item in enumerate(items1):
            print(f"  {i+1}. {item['title'][:60]}...")
            print(f"     Source: {item['source']} | Link: {item['link']}")
        
        print(f"\n🕑 Fetch 2 (should be different if random):")
        items2 = fetcher.get_daily_sources(yesterday, limit=5)
        for i, item in enumerate(items2):
            print(f"  {i+1}. {item['title'][:60]}...")
            print(f"     Source: {item['source']} | Link: {item['link']}")
        
        # Check if results are identical
        same_results = True
        if len(items1) == len(items2):
            for i in range(len(items1)):
                if items1[i]['link'] != items2[i]['link']:
                    same_results = False
                    break
        else:
            same_results = False
        
        print(f"\n📊 Results Analysis:")
        print(f"   Same results both times: {'❌ YES (PROBLEM!)' if same_results else '✅ NO (Good)'}")
        
        return items1, same_results
        
    except Exception as e:
        print(f"❌ News fetching test failed: {e}")
        import traceback
        traceback.print_exc()
        return [], True

def test_huggingface_fetching():
    """Test Hugging Face fetching specifically"""
    print(f"\n🤗 Testing Hugging Face Paper Fetching...")
    
    try:
        from ai_fetcher import AIFetcher
        
        fetcher = AIFetcher()
        yesterday = datetime.now() - timedelta(days=1)
        
        # Test HF fetching directly
        hf_items = fetcher.fetch_huggingface(yesterday)
        
        print(f"📄 Found {len(hf_items)} Hugging Face papers:")
        for i, item in enumerate(hf_items[:10]):
            print(f"  {i+1}. {item['title'][:60]}...")
            print(f"     Link: {item['link']}")
            if "2510.15862" in item['link']:
                print(f"     ⚠️  THIS IS THE REPEATED ARTICLE!")
        
        # Check if the problematic article is always first
        if hf_items and "2510.15862" in hf_items[0]['link']:
            print(f"\n❌ PROBLEM FOUND: The same article is always returned first!")
            print(f"   This suggests Hugging Face trending page isn't updating")
            print(f"   or our scraping is getting cached results")
        
        return hf_items
        
    except Exception as e:
        print(f"❌ Hugging Face test failed: {e}")
        return []

def test_source_priorities():
    """Test if source priorities are working correctly"""
    print(f"\n🎯 Testing Source Priority System...")
    
    try:
        from ai_fetcher import AIFetcher
        
        fetcher = AIFetcher()
        
        print(f"📋 Current source priorities:")
        for i, source in enumerate(fetcher.priorities):
            print(f"  {i+1}. {source}")
        
        print(f"\n🔍 Testing each source individually:")
        yesterday = datetime.now() - timedelta(days=1)
        
        for source in fetcher.priorities[:3]:  # Test top 3 sources
            try:
                if source == 'huggingface':
                    items = fetcher.fetch_huggingface(yesterday)
                elif source == 'arxiv':
                    items = fetcher.fetch_arxiv(yesterday)
                elif source == 'github':
                    items = fetcher.fetch_github_trending(yesterday)
                else:
                    continue
                
                print(f"   {source}: {len(items)} items")
                if items:
                    print(f"     Top item: {items[0]['title'][:50]}...")
                    if "2510.15862" in items[0]['link']:
                        print(f"     ❌ DUPLICATE FOUND in {source}!")
                
            except Exception as e:
                print(f"   {source}: ❌ Failed - {e}")
        
    except Exception as e:
        print(f"❌ Priority test failed: {e}")

def test_news_fetcher_selection():
    """Test the main news fetcher selection logic"""
    print(f"\n🎲 Testing Main News Fetcher Selection...")
    
    try:
        from news_fetcher import NewsFetcher
        from config import LinkedInConfig
        
        config = LinkedInConfig()
        fetcher = NewsFetcher(config)
        
        print(f"🔄 Testing story selection 3 times:")
        
        for i in range(3):
            try:
                story = fetcher.fetch_top_tech_story(limit=5)
                if story:
                    title = story.get('raw_text', '')[:60] if story.get('raw_text') else 'No title'
                    url = story.get('link_url', 'No URL')
                    print(f"  Run {i+1}: {title}...")
                    print(f"         URL: {url}")
                    
                    if "2510.15862" in url:
                        print(f"         ❌ DUPLICATE DETECTED!")
                else:
                    print(f"  Run {i+1}: ❌ No story returned")
                    
            except Exception as e:
                print(f"  Run {i+1}: ❌ Error - {e}")
        
    except Exception as e:
        print(f"❌ Main fetcher test failed: {e}")

def analyze_caching_issues():
    """Check for potential caching issues"""
    print(f"\n💾 Analyzing Potential Caching Issues...")
    
    # Check if there are any cache files
    import os
    cache_indicators = [
        '__pycache__',
        '.cache',
        'cache',
        '*.pyc'
    ]
    
    print(f"🔍 Checking for cache files:")
    for indicator in cache_indicators:
        if os.path.exists(indicator):
            print(f"   ❌ Found: {indicator}")
        else:
            print(f"   ✅ Not found: {indicator}")
    
    # Check if requests might be cached
    print(f"\n🌐 Potential HTTP Caching Issues:")
    print(f"   • Hugging Face might be serving cached trending page")
    print(f"   • Browser cache might be interfering")
    print(f"   • CDN caching on Hugging Face side")

def provide_solutions():
    """Provide potential solutions"""
    print(f"\n💡 POTENTIAL SOLUTIONS:")
    print(f"=" * 30)
    
    solutions = [
        "1. **Clear Python Cache**: Delete __pycache__ folders",
        "2. **Add Random Delay**: Wait random seconds between requests",
        "3. **Rotate User Agents**: Use different browser headers",
        "4. **Skip Hugging Face Temporarily**: Prioritize other sources",
        "5. **Add Duplicate Detection**: Track posted URLs to avoid repeats",
        "6. **Increase Source Diversity**: Fetch from more sources",
        "7. **Add Time-based Filtering**: Skip articles older than X hours"
    ]
    
    for solution in solutions:
        print(f"   {solution}")

def main():
    """Run all troubleshooting tests"""
    print("🚨 DUPLICATE POST TROUBLESHOOTING")
    print("=" * 40)
    
    # Run tests
    items, same_results = test_news_fetching_diversity()
    hf_items = test_huggingface_fetching()
    test_source_priorities()
    test_news_fetcher_selection()
    analyze_caching_issues()
    provide_solutions()
    
    # Final diagnosis
    print(f"\n🏥 DIAGNOSIS:")
    print(f"=" * 15)
    
    if same_results:
        print(f"❌ CONFIRMED: System returns identical results each time")
        print(f"   Root cause: Likely Hugging Face trending page not updating")
        print(f"   or caching issues in the scraping process")
    else:
        print(f"✅ Results vary between runs - issue might be intermittent")
    
    if hf_items and "2510.15862" in hf_items[0]['link']:
        print(f"❌ CONFIRMED: Same HF paper always appears first")
        print(f"   Recommendation: Implement duplicate detection or rotate sources")
    
    print(f"\n🎯 IMMEDIATE FIXES TO TRY:")
    print(f"   1. Restart the system to clear any memory cache")
    print(f"   2. Temporarily disable Hugging Face source")
    print(f"   3. Add duplicate URL tracking")

if __name__ == "__main__":
    main()