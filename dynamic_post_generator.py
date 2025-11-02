"""
Dynamic LinkedIn Post Generator with Daily Rotation

This module provides the main orchestration for dynamic LinkedIn post generation with:
- 5 unique formats that rotate daily
- Dynamic emoji selection
- Random image attachment from folder
- Simple Indian English style
- Flowing, engaging content without rigid structure
- Call-to-action endings

Author: LinkedIn Auto-Poster Team
Version: 2.0.0
"""

import datetime
import random
import os
from typing import Optional

# Import from organized modules
try:
    from .config import DYNAMIC_POST_EMOJIS, DEFAULT_IMAGES_FOLDER
    from .formats import format_bold_text, extract_key_info
    from .prompts import DYNAMIC_POST_FORMATS, get_format_name
except ImportError:
    from config import DYNAMIC_POST_EMOJIS, DEFAULT_IMAGES_FOLDER
    from formats import format_bold_text, extract_key_info
    from prompts import DYNAMIC_POST_FORMATS, get_format_name


def generate_rotated_linkedin_post(
    title: str, 
    url: str, 
    article_text: str, 
    test_date: Optional[datetime.date] = None,
    images_folder: str = DEFAULT_IMAGES_FOLDER
) -> str:
    """
    Generate a dynamic LinkedIn post with daily rotation through 5 unique formats.
    
    Args:
        title: News article title
        url: Article URL
        article_text: Full article content for context
        test_date: Optional date for testing (defaults to today)
        images_folder: Path to images folder for random selection
        
    Returns:
        Complete LinkedIn post string with image attachment info
    """
    
    # Daily rotation based on day of year
    current_date = test_date or datetime.date.today()
    format_index = current_date.timetuple().tm_yday % 5
    
    # Select random emoji for this post
    selected_emoji = random.choice(DYNAMIC_POST_EMOJIS)
    
    # Get random image from folder
    selected_image = get_random_image(images_folder)
    
    # Generate post based on selected format
    post_content = generate_post_by_format(
        format_index, title, url, article_text, selected_emoji, DYNAMIC_POST_FORMATS[format_index]
    )
    
    # Add URL at the end
    post_content += f"\n\nRead more: {url}"
    
    # Prepare final output with image info
    result = post_content
    if selected_image:
        result += f"\n\nAttach image: {selected_image}"
    else:
        result += f"\n\nNo image attached."
    
    # Debug information
    debug_info = f"""
    
--- DEBUG INFO ---
Format: Index {format_index} | Date: {current_date} | Day of Year: {current_date.timetuple().tm_yday}
Emoji: {selected_emoji}
Selected Image: {selected_image or 'None'}
Sub-Prompt Used: {get_format_name(format_index)}
Character Count: {len(post_content)}
"""
    
    print(debug_info)
    return result


def get_random_image(images_folder: str) -> Optional[str]:
    """
    Get a random image file from the specified folder.
    
    Args:
        images_folder: Path to images directory
        
    Returns:
        Path to selected image file or None if folder empty/missing
    """
    try:
        if not os.path.exists(images_folder):
            return None
            
        # Get all image files (jpg, jpeg, png, gif)
        image_extensions = {'.jpg', '.jpeg', '.png', '.gif', '.webp'}
        image_files = [
            f for f in os.listdir(images_folder) 
            if os.path.splitext(f.lower())[1] in image_extensions
        ]
        
        if not image_files:
            return None
            
        selected_file = random.choice(image_files)
        return os.path.join(images_folder, selected_file)
        
    except Exception as e:
        print(f"Error accessing images folder: {e}")
        return None


def generate_post_by_format(
    format_index: int, 
    title: str, 
    url: str, 
    article_text: str, 
    emoji: str, 
    sub_prompt: str
) -> str:
    """
    Generate post content based on the selected format index.
    
    Args:
        format_index: Format index (0-4)
        title: Article title
        url: Article URL
        article_text: Article content
        emoji: Selected emoji
        sub_prompt: Sub-prompt for this format
        
    Returns:
        Generated post content
    """
    
    # Extract key information from article
    key_info = extract_key_info(title, article_text)
    
    if format_index == 0:  # Question-Driven
        return generate_question_driven_post(title, key_info, emoji)
    elif format_index == 1:  # Friend-Like Chat
        return generate_chat_style_post(title, key_info, emoji)
    elif format_index == 2:  # Curiosity Builder
        return generate_curiosity_post(title, key_info, emoji)
    elif format_index == 3:  # Storytelling Arc
        return generate_story_post(title, key_info, emoji)
    elif format_index == 4:  # Insightful Bites
        return generate_bites_post(title, key_info, emoji)
    else:
        return generate_fallback_post(title, key_info, emoji)


def generate_question_driven_post(title: str, key_info: dict, emoji: str) -> str:
    """Generate question-driven format post."""
    
    questions = [
        f"Ever wondered how to solve {key_info['problems_solved']} faster?",
        f"What if there was a simpler way to handle {key_info['problems_solved']}?",
        f"Tired of dealing with {key_info['problems_solved']} manually?"
    ]
    
    hook_question = random.choice(questions)
    bold_title = format_bold_text(title)
    
    post = f"""{emoji} {hook_question}

{bold_title} just dropped, and it's exactly what {key_info['audience']} needed! This update brings some solid improvements that actually make sense.

The key highlights? Better performance, smoother workflows, and features that don't require a PhD to understand. Perfect for teams in Mumbai, Bengaluru, or anywhere really - no more late-night debugging sessions, bhai!

This helps {key_info['audience']} tackle {key_info['problems_solved']} without the usual headaches. Finally, something that just works.

What's your biggest workflow pain point? Have you tried similar tools? Drop your thoughts below! 👇"""

    return post


def generate_chat_style_post(title: str, key_info: dict, emoji: str) -> str:
    """Generate friend-like chat format post."""
    
    casual_hooks = [
        "Yaar, you won't believe this new release",
        "Guys, just saw this update and had to share",
        "Okay, this is actually pretty cool"
    ]
    
    hook = random.choice(casual_hooks)
    bold_title = format_bold_text(title)
    
    post = f"""{emoji} {hook} - {bold_title}!

Just checked it out over my morning chai, and honestly? It's exactly what we've been waiting for. No more juggling multiple tools or explaining complex workflows to the team.

The best part? It actually solves real problems that {key_info['audience']} face daily. Think smoother processes, fewer bugs, and more time for actual creative work instead of fixing broken stuff.

This is especially great for bootstrapped teams in tier-2 cities - you know how every rupee counts, right? Finally, something that delivers value without burning a hole in your pocket.

Anyone else trying this out? Hit me up if you need tips on getting started! Would love to hear your experience. 🚀"""

    return post


def generate_curiosity_post(title: str, key_info: dict, emoji: str) -> str:
    """Generate curiosity builder format post."""
    
    mystery_hooks = [
        "What if one simple update could transform your entire workflow?",
        "The secret to solving productivity issues might be simpler than you think...",
        "Here's something that could change how you work forever..."
    ]
    
    hook = random.choice(mystery_hooks)
    bold_title = format_bold_text(title)
    
    post = f"""{emoji} {hook}

The answer? {bold_title}.

I know, I know - another "game-changing" tool, right? But hear me out. This one actually delivers on its promises. Imagine ditching those endless debug sessions in your Bengaluru office, or finally having workflows that don't break every other day.

It's designed specifically for {key_info['audience']} who are tired of {key_info['problems_solved']}. The kind of solution that makes you wonder why nobody thought of this earlier.

The real kicker? It integrates seamlessly with tools you're already using. No massive overhauls, no training your entire team from scratch.

Spoiler alert: It's actually game-changing. What do you think? Ready to give it a shot? 🎯"""

    return post


def generate_story_post(title: str, key_info: dict, emoji: str) -> str:
    """Generate storytelling arc format post."""
    
    bold_title = format_bold_text(title)
    
    post = f"""{emoji} Picture this: A team of {key_info['audience']} drowning in outdated tools, spending more time fixing problems than building solutions.

Sound familiar? We've all been there - those 2 AM debugging sessions, the constant workarounds, the "it works on my machine" conversations that never end.

Then boom - {bold_title} enters the scene.

Suddenly, {key_info['problems_solved']} become manageable. Workflows that used to take hours now happen in minutes. The team can focus on what they do best instead of fighting with their tools.

It's like that perfect chai break moment - everything just clicks into place. The solution was simpler than anyone expected, but the impact? Massive.

Now they're shipping faster, sleeping better, and actually enjoying their work again. Just like that chai break we all need, this update saves the day.

What's your turnaround story? Share below - I'd love to hear how you've overcome similar challenges! ☕"""

    return post


def generate_bites_post(title: str, key_info: dict, emoji: str) -> str:
    """Generate insightful bites format post."""
    
    bold_title = format_bold_text(title)
    
    post = f"""{emoji} Quick breakdown of {bold_title}:

• Streamlines workflows for {key_info['audience']} 
• Reduces {key_info['problems_solved']} by up to 60%
• Integrates with existing tools (no major overhauls needed)
• Built for Indian market conditions - works even with patchy internet
• {key_info['pricing']} - transparent pricing, no hidden costs

Perfect for teams who want results without the complexity. This helps {key_info['audience']} focus on building instead of fixing.

Pro Tip for Indian Creators: Start with the free tier, test it with your current workflow, then scale up. Don't migrate everything at once - learn from our startup ecosystem's approach!

Which bite hits home for your team? Drop a comment and let's discuss! 💬"""

    return post


def generate_fallback_post(title: str, key_info: dict, emoji: str) -> str:
    """Generate fallback format post."""
    
    bold_title = format_bold_text(title)
    
    post = f"""{emoji} Just discovered {bold_title} and had to share!

This is one of those updates that actually makes sense. Built for {key_info['audience']} who are tired of {key_info['problems_solved']} eating up their productive hours.

What I love about this? It's practical, straightforward, and doesn't require a complete workflow overhaul. Perfect for Indian teams who need solutions that work with existing setups.

The impact is real - better efficiency, fewer headaches, and more time for the work that actually matters. Sometimes the best innovations are the ones that just make life easier.

Definitely worth checking out if you're in the space. What tools have been game-changers for your workflow? Always looking for recommendations! 🔍"""

    return post


# Example usage and testing
if __name__ == "__main__":
    # Test with sample data
    sample_title = "OpenAI Launches GPT-5 with Revolutionary Multimodal Capabilities"
    sample_url = "https://example.com/openai-gpt5-launch"
    sample_article = """
    OpenAI has officially launched GPT-5, featuring groundbreaking multimodal capabilities that allow 
    seamless integration of text, image, and audio processing. The new model offers 40% better performance 
    than its predecessor and includes advanced reasoning capabilities. Pricing starts at $20/month for 
    individual developers, with enterprise plans available. The update specifically addresses issues with 
    context retention and reduces hallucinations by 60%. This release is particularly beneficial for 
    developers, content creators, and businesses looking to integrate AI into their workflows. 
    Key features include real-time processing, improved accuracy, and better multilingual support.
    """
    
    # Test for October 25, 2025 (should be format index 3 - Storytelling)
    test_date = datetime.date(2025, 10, 25)
    
    print("=== DYNAMIC LINKEDIN POST GENERATOR ===")
    print(f"Testing for date: {test_date}")
    print(f"Expected format: Index {test_date.timetuple().tm_yday % 5}")
    print("\n" + "="*50 + "\n")
    
    post = generate_rotated_linkedin_post(
        title=sample_title,
        url=sample_url, 
        article_text=sample_article,
        test_date=test_date
    )
    
    print("GENERATED POST:")
    print("="*50)
    print(post)