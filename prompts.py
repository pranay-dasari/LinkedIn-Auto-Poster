"""
Upgraded prompt configurations for viral LinkedIn posts with hooks and bold titles.

This module contains:
- Attention-grabbing hooks for viral engagement
- Short, punchy formats (~1000 chars)
- Bold titles and cited facts
- Indian English casual style
"""

import random
from typing import List

# CONFIGURABLE HOOKS - Easy to add more
HOOKS = [
    "just stumbled on this!",
    "Breaking:",
    "What if AI could…?",
    "Just came across this gem:",
    "Hold on, this is huge:",
    "Quick heads-up:",
    "You won't believe what just launched:",
    "AI alert:",
    "Techies, check this out:",
    "Everyone, this is wild:",
    "Bhai, this changes everything:",
    "Just saw this and had to share:",
]

def pick_hook() -> str:
    """Pick a random hook for viral engagement"""
    return random.choice(HOOKS)
# UPGRADED DYNAMIC_POST_FORMATS - Optimized for Saves, Comments, and GDE Visibility
# Key variables: {hook}, {bold_title}, {takeaway_1}, {takeaway_2}, {takeaway_3}, {link_url}
DYNAMIC_POST_FORMATS = [
    # FORMAT 0 - High Utility Save-Driven Format (The NEW #1)
    """{hook} 💡

{bold_title}

This one technique changed my workflow. Here's the 3-step breakdown you need to know:

🔑 𝐊𝐄𝐘 𝐓𝐀𝐊𝐄𝐀𝐖𝐀𝐘𝐒
✅ 𝐓𝐡𝐞 𝐈𝐧𝐬𝐢𝐠𝐡𝐭: {takeaway_1}
⚙️ 𝐓𝐡𝐞 𝐇𝐨𝐰-𝐓𝐨: {takeaway_2}
🚀 𝐓𝐡𝐞 𝐈𝐦𝐩𝐚𝐜𝐭: {takeaway_3}

𝐫𝐞𝐟𝐞𝐫𝐞𝐧𝐜𝐞 𝐥𝐢𝐧𝐤: {link_url}

Want to master this approach? 𝐒𝐀𝐕𝐄 𝐭𝐡𝐢𝐬 𝐩𝐨𝐬𝐭 for your next AI project. It's a game-changer.

What's your go-to model for deep technical work right now?

#TechTips #Innovation #DataScience #AIHacks""",

    # FORMAT 1 - Question-Driven Comment-Booster
    """{hook}

{bold_title}

Everyone's talking about the performance lift, but what about the practical trade-offs? This summary has a clear take:

• 𝐁𝐢𝐠 𝐏𝐢𝐜𝐭𝐮𝐫𝐞: {takeaway_1}
• 𝐓𝐡𝐞 𝐂𝐚𝐭𝐜𝐡: {takeaway_2}
• 𝐅𝐢𝐧𝐚𝐥 𝐕𝐞𝐫𝐝𝐢𝐜𝐭: {takeaway_3}

𝐫𝐞𝐟𝐞𝐫𝐞𝐧𝐜𝐞 𝐥𝐢𝐧𝐤: {link_url}

Curious to hear from the community: Are we overhyping this technology, or is it the real deal? 𝐇𝐲𝐩𝐞 𝐨𝐫 𝐃𝐞𝐚𝐥 in the comments!

#TechUpdates #AICommunity #FutureOfWork""",

    # FORMAT 2 - Storytelling Arc with Clear Lessons
    """{hook}

{bold_title}

Picture this: I struggled with [A common challenge] for weeks. Then I found this solution.

My 3 biggest lessons from this:
1. {takeaway_1}
2. {takeaway_2}
3. {takeaway_3}

𝐫𝐞𝐟𝐞𝐫𝐞𝐧𝐜𝐞 𝐥𝐢𝐧𝐤: {link_url}

If you had access to this technology today, what's the first project you'd apply it to? Share your idea below!

#Technology #CareerGrowth #Learning #Innovation""",

    # FORMAT 3 - GDE-Aligned: Direct Gemini API Showcase (Use Often!)
    """{hook} 🔥

{bold_title}

I built this solution using the 𝐆𝐞𝐦𝐢𝐧𝐢 𝐀𝐏𝐈 on the free tier to prove a point: you don't need a huge budget to do cutting-edge work.

Here is the technical breakdown:
🧠 𝐏𝐫𝐨𝐦𝐩𝐭 𝐒𝐭𝐫𝐚𝐭𝐞𝐠𝐲: {takeaway_1}
💻 𝐏𝐲𝐭𝐡𝐨𝐧 𝐈𝐦𝐩𝐥𝐞𝐦𝐞𝐧𝐭𝐚𝐭𝐢𝐨𝐧: {takeaway_2}
📈 𝐎𝐛𝐬𝐞𝐫𝐯𝐞𝐝 𝐑𝐞𝐬𝐮𝐥𝐭𝐬: {takeaway_3}

𝐫𝐞𝐟𝐞𝐫𝐞𝐧𝐜𝐞 𝐥𝐢𝐧𝐤: {link_url}

Want the Colab notebook with the full code? 𝐑𝐞𝐚𝐜𝐭 𝐰𝐢𝐭𝐡 𝐚 🚀 𝐚𝐧𝐝 𝐈'𝐥𝐥 𝐃𝐌 𝐲𝐨𝐮 𝐭𝐡𝐞 𝐥𝐢𝐧𝐤! This is a great GDE project template.

#GeminiAPI #GoogleAI #PromptEngineering #GDE""",

    # FORMAT 4 - The Quick Scannable Insight
    """{hook} ⚡️

{bold_title}

Quick, actionable breakdown for the LinkedIn community. Here are the must-knows:

- {takeaway_1}
- {takeaway_2}
- {takeaway_3}

𝐫𝐞𝐟𝐞𝐫𝐞𝐧𝐜𝐞 𝐥𝐢𝐧𝐤: {link_url}

𝐏𝐫𝐨 𝐓𝐢𝐩: 𝐒𝐀𝐕𝐄 𝐭𝐡𝐢𝐬 𝐩𝐨𝐬𝐭 and revisit these points before your next technical deep-dive.

What's the #1 free tool you rely on for your AI workflow? Share your secret below!

#TechNews #Productivity #AI #Solutions"""
]

# NOTE: Ensure your summarizer_agent.py function is updated to return 
# three separate variables (takeaway_1, takeaway_2, takeaway_3) 
# instead of a single {context} block to populate these new formats.
# Strict suffix for fact accuracy
STRICT_SUFFIX = "\n\nBE STRICT: Cite every fact. No inventions. Use only context."

def get_format_name(format_index: int) -> str:
    """Get human-readable format name for the given index."""
    format_names = [
        "Hook + Question-Driven",
        "Friend-Like Chat", 
        "Curiosity Builder",
        "Storytelling Arc",
        "Insightful Bites"
    ]
    return format_names[format_index] if 0 <= format_index < 5 else "Fallback"

def build_viral_prompt(format_idx: int, title: str, context: str, link_url: str = "") -> str:
    """
    Build a viral LinkedIn prompt with hook, Unicode bold title, takeaways, and reference link
    
    Args:
        format_idx: Format index (0-4)
        title: Article title to be bolded with Unicode
        context: RAG retrieved context with facts
        link_url: Reference link URL to include in post
        
    Returns:
        Complete prompt ready for LLM generation
    """
    from formats import format_bold_text
    
    hook = pick_hook()
    
    # Convert title to Unicode bold
    bold_title = format_bold_text(title)
    
    # Extract 3 takeaways from context
    takeaways = extract_takeaways_from_context(context)
    
    # Format the prompt with hook, bold title, takeaways, and link
    base_prompt = DYNAMIC_POST_FORMATS[format_idx].format(
        hook=hook,
        bold_title=bold_title,
        takeaway_1=takeaways[0],
        takeaway_2=takeaways[1], 
        takeaway_3=takeaways[2],
        link_url=link_url or "https://example.com"  # Fallback URL if none provided
    )
    
    # Add strict suffix
    full_prompt = base_prompt + STRICT_SUFFIX
    
    return full_prompt

def extract_takeaways_from_context(context: str) -> list:
    """
    Extract 3 key takeaways from context text
    
    Args:
        context: Input context text
        
    Returns:
        List of 3 takeaways
    """
    try:
        # Split context into sentences
        sentences = [s.strip() for s in context.split('.') if s.strip() and len(s.strip()) > 15]
        
        # If we have enough sentences, use the first 3
        if len(sentences) >= 3:
            return [s + "." for s in sentences[:3]]
        
        # If we have fewer sentences, create variations
        if len(sentences) == 2:
            return [
                sentences[0] + ".",
                sentences[1] + ".",
                "This development shows significant potential for the industry."
            ]
        
        # If only one sentence, break it down
        if len(sentences) == 1:
            main_text = sentences[0]
            if len(main_text) > 100:
                # Try to split at logical points
                parts = main_text.replace(' and ', ' | ').replace(' with ', ' | ').split(' | ')
                if len(parts) >= 2:
                    return [
                        parts[0].strip() + ".",
                        parts[1].strip() + ".",
                        "The implications for future development are promising."
                    ]
            
            return [
                main_text + ".",
                "This represents a significant technological advancement.",
                "The potential applications are wide-ranging."
            ]
        
        # Fallback if no good content
        return [
            "New technological development announced.",
            "The innovation shows promising capabilities.",
            "Industry experts are optimistic about the potential impact."
        ]
        
    except Exception:
        return [
            "Significant advancement in technology reported.",
            "New capabilities demonstrated in recent testing.",
            "The development could have broad industry applications."
        ]

# Example usage and testing
if __name__ == "__main__":
    # Test with sample data
    sample_title = "Meet the 11 startups using AI to build a safer digital future in Latin America"
    sample_context = """Google launched AI Cybersecurity Accelerator with 11 startups from Brazil, Chile, Colombia, and other Latin American countries. The program focuses on using AI to combat cyber threats and build safer digital infrastructure. Selected companies will receive mentorship, funding, and access to Google's AI tools and resources."""
    
    print("🧪 Testing Viral Prompt Generation")
    print("=" * 60)
    
    for i in range(5):
        print(f"\n📝 FORMAT {i}: {get_format_name(i)}")
        print("-" * 40)
        
        prompt = build_viral_prompt(i, sample_title, sample_context, "https://example.com/test-link")
        print(prompt)
        print(f"\nLength: {len(prompt)} characters")
        print("=" * 60)