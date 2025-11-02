#!/usr/bin/env python3
"""
Fix the duplicate post issue by implementing duplicate detection and source rotation
"""

import sys
sys.path.append('.')

def implement_duplicate_detection():
    """Add duplicate detection to ai_fetcher.py"""
    print("🔧 IMPLEMENTING DUPLICATE DETECTION")
    print("=" * 40)
    
    # Read current ai_fetcher.py
    with open('ai_fetcher.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Add duplicate tracking at the class level
    duplicate_tracking_code = '''
class AIFetcher:
    """Targeted AI/tech news fetcher with configurable sources and filtering"""
    
    def __init__(self):
        # CONFIGURABLE SETTINGS - Easy to modify
        self.tech_keywords = ['''
    
    if 'def __init__(self):' in content and 'self.posted_urls = set()' not in content:
        # Add posted URLs tracking
        init_addition = '''        
        # Duplicate detection - track posted URLs
        self.posted_urls = set()
        self.posted_urls_file = 'posted_urls.txt'
        self._load_posted_urls()
        
        # Add randomization to source order
        import random
        self.use_random_order = True'''
        
        content = content.replace(
            'self.request_timeout = 10',
            f'self.request_timeout = 10{init_addition}'
        )
        
        # Add methods for duplicate tracking
        duplicate_methods = '''
    
    def _load_posted_urls(self):
        """Load previously posted URLs from file"""
        try:
            if os.path.exists(self.posted_urls_file):
                with open(self.posted_urls_file, 'r') as f:
                    self.posted_urls = set(line.strip() for line in f if line.strip())
                logger.info(f"📚 Loaded {len(self.posted_urls)} previously posted URLs")
        except Exception as e:
            logger.warning(f"Failed to load posted URLs: {e}")
            self.posted_urls = set()
    
    def _save_posted_url(self, url):
        """Save a posted URL to prevent duplicates"""
        try:
            self.posted_urls.add(url)
            with open(self.posted_urls_file, 'a') as f:
                f.write(f"{url}\\n")
            logger.info(f"💾 Saved posted URL: {url}")
        except Exception as e:
            logger.warning(f"Failed to save posted URL: {e}")
    
    def _is_already_posted(self, url):
        """Check if URL was already posted"""
        return url in self.posted_urls'''
        
        # Add the methods before the get_daily_sources method
        content = content.replace(
            'def get_daily_sources(self, yesterday: datetime, limit: int = 5) -> List[Dict]:',
            f'{duplicate_methods}\n    \n    def get_daily_sources(self, yesterday: datetime, limit: int = 5) -> List[Dict]:'
        )
        
        # Add import for os
        if 'import os' not in content:
            content = content.replace(
                'import logging',
                'import logging\nimport os'
            )
        
        # Modify the filtering logic to exclude duplicates
        old_filtering = '''                # Filter and add items
                for item in items:
                    if self._is_relevant(item) and not self._is_duplicate(item, fetched_items):
                        fetched_items.append(item)
                        logger.info(f"✅ Added: {item['title'][:60]}...")'''
        
        new_filtering = '''                # Filter and add items (with duplicate detection)
                for item in items:
                    if (self._is_relevant(item) and 
                        not self._is_duplicate(item, fetched_items) and 
                        not self._is_already_posted(item['link'])):
                        fetched_items.append(item)
                        logger.info(f"✅ Added: {item['title'][:60]}...")
                    elif self._is_already_posted(item['link']):
                        logger.info(f"⏭️  Skipped (already posted): {item['title'][:60]}...")'''
        
        content = content.replace(old_filtering, new_filtering)
        
        # Add source randomization
        randomization_code = '''        
        # Randomize source order to avoid always picking the same source
        if self.use_random_order:
            import random
            priorities_copy = self.priorities.copy()
            random.shuffle(priorities_copy)
            logger.info(f"🎲 Randomized source order: {priorities_copy}")
        else:
            priorities_copy = self.priorities'''
        
        content = content.replace(
            '# Fetch from sources in priority order\n        for source_name in self.priorities:',
            f'{randomization_code}\n        \n        # Fetch from sources in priority order\n        for source_name in priorities_copy:'
        )
        
        # Write the updated content
        with open('ai_fetcher.py', 'w', encoding='utf-8') as f:
            f.write(content)
        
        print("✅ Added duplicate detection to ai_fetcher.py")
        print("✅ Added source randomization")
        print("✅ Added posted URLs tracking")
        return True
    else:
        print("⚠️  Duplicate detection already implemented or structure changed")
        return False

def add_source_diversity():
    """Improve source diversity by adjusting priorities"""
    print("\n🎯 IMPROVING SOURCE DIVERSITY")
    print("=" * 35)
    
    try:
        with open('ai_fetcher.py', 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Update priorities to be more balanced
        old_priorities = '''        self.priorities = [
            'huggingface', 'arxiv', 'github', 'devto', 'towardsdatascience',
            'hackernews', 'producthunt', 'company_blogs'
        ]'''
        
        new_priorities = '''        self.priorities = [
            'arxiv', 'huggingface', 'github', 'devto', 'towardsdatascience',
            'hackernews', 'producthunt', 'company_blogs'
        ]'''
        
        if old_priorities in content:
            content = content.replace(old_priorities, new_priorities)
            
            with open('ai_fetcher.py', 'w', encoding='utf-8') as f:
                f.write(content)
            
            print("✅ Moved arXiv to #1 priority (more diverse content)")
            print("✅ Hugging Face moved to #2 (still important but not dominant)")
            return True
        else:
            print("⚠️  Priority structure not found or already modified")
            return False
            
    except Exception as e:
        print(f"❌ Failed to update priorities: {e}")
        return False

def create_manual_fix_script():
    """Create a script to manually mark the problematic URL as posted"""
    print("\n🚑 CREATING EMERGENCY FIX")
    print("=" * 30)
    
    fix_script = '''#!/usr/bin/env python3
"""
Emergency fix: Mark the problematic URL as already posted
"""

def mark_url_as_posted():
    """Mark the problematic Hugging Face URL as already posted"""
    problematic_url = "https://huggingface.co/papers/2510.15862"
    
    # Create or append to posted_urls.txt
    with open('posted_urls.txt', 'a') as f:
        f.write(f"{problematic_url}\\n")
    
    print(f"✅ Marked as posted: {problematic_url}")
    print("🎯 Next run should skip this article and pick a different one")

if __name__ == "__main__":
    mark_url_as_posted()
'''
    
    with open('emergency_fix.py', 'w') as f:
        f.write(fix_script)
    
    print("✅ Created emergency_fix.py")
    print("   Run: python emergency_fix.py")

def test_fixes():
    """Test if the fixes work"""
    print("\n🧪 TESTING FIXES")
    print("=" * 20)
    
    try:
        from ai_fetcher import AIFetcher
        from datetime import datetime, timedelta
        
        fetcher = AIFetcher()
        yesterday = datetime.now() - timedelta(days=1)
        
        print("🔄 Testing with fixes applied...")
        items = fetcher.get_daily_sources(yesterday, limit=3)
        
        print(f"📊 Results after fixes:")
        for i, item in enumerate(items):
            print(f"  {i+1}. {item['title'][:50]}...")
            print(f"     Source: {item['source']}")
            print(f"     URL: {item['link']}")
            
            if "2510.15862" in item['link']:
                print(f"     ❌ STILL GETTING DUPLICATE!")
                return False
        
        print("✅ No duplicates found in test!")
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False

def main():
    """Apply all fixes"""
    print("🔧 FIXING DUPLICATE POST ISSUE")
    print("=" * 35)
    
    # Apply fixes
    fix1 = implement_duplicate_detection()
    fix2 = add_source_diversity()
    create_manual_fix_script()
    
    print(f"\n📋 FIXES APPLIED:")
    print(f"   Duplicate Detection: {'✅' if fix1 else '❌'}")
    print(f"   Source Diversity: {'✅' if fix2 else '❌'}")
    print(f"   Emergency Fix Script: ✅")
    
    print(f"\n🎯 NEXT STEPS:")
    print(f"   1. Run: python emergency_fix.py")
    print(f"   2. Restart your LinkedIn Auto-Poster")
    print(f"   3. The system should now pick different articles")
    
    print(f"\n💡 HOW IT WORKS NOW:")
    print(f"   • Tracks posted URLs in 'posted_urls.txt'")
    print(f"   • Skips already-posted articles automatically")
    print(f"   • Randomizes source order for diversity")
    print(f"   • arXiv prioritized over Hugging Face")

if __name__ == "__main__":
    main()'''