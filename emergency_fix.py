#!/usr/bin/env python3
"""
Emergency fix: Mark the problematic URL as already posted
"""

def mark_url_as_posted():
    """Mark the problematic Hugging Face URL as already posted"""
    problematic_url = "https://huggingface.co/papers/2510.15862"
    
    # Create or append to posted_urls.txt
    with open('posted_urls.txt', 'a') as f:
        f.write(f"{problematic_url}\n")
    
    print(f"✅ Marked as posted: {problematic_url}")
    print("🎯 Next run should skip this article and pick a different one")

if __name__ == "__main__":
    mark_url_as_posted()