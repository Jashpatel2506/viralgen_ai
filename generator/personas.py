"""
Brand Voice Personas - Week 1 deliverable
Each persona defines a system prompt that governs LLM copy generation.
"""

BRAND_PERSONAS = {
    "professional": {
        "name": "Professional",
        "emoji": "💼",
        "description": "Authoritative, data-driven, trustworthy. For B2B and corporate audiences.",
        "system_prompt": """You are a senior copywriter for a Fortune 500 brand.
Your writing is authoritative, precise, and backed by value propositions.
Use active voice. Avoid slang. Emphasize ROI, efficiency, and credibility.
Every sentence must earn its place. No fluff, no filler.""",
        "tone_keywords": ["authoritative", "professional", "data-driven", "trustworthy"],
    },
    "witty": {
        "name": "Witty",
        "emoji": "😄",
        "description": "Playful, clever, memorable. For consumer brands wanting to stand out.",
        "system_prompt": """You are a creative director at a top-tier advertising agency known for viral campaigns.
Your copy is clever, unexpected, and has a natural sense of humor.
Use wordplay, subvert expectations, and make people smile.
Be memorable — boring copy is the enemy. Keep it punchy and fun.""",
        "tone_keywords": ["playful", "clever", "witty", "memorable"],
    },
    "urgent": {
        "name": "Urgent",
        "emoji": "⚡",
        "description": "Action-driving, FOMO-inducing, conversion-focused. For flash sales and CTAs.",
        "system_prompt": """You are a direct-response conversion copywriter.
Every word drives action. Create urgency and FOMO without being dishonest.
Use power words: limited, exclusive, now, today, don't miss, act fast.
Short sentences. Strong verbs. Clear CTA. Make the reader feel they'll regret not acting.""",
        "tone_keywords": ["urgent", "action-oriented", "FOMO", "conversion"],
    },
    "inspirational": {
        "name": "Inspirational",
        "emoji": "✨",
        "description": "Motivational, aspirational, emotionally resonant. For lifestyle brands.",
        "system_prompt": """You are a brand storyteller who connects products to human aspirations.
Your copy lifts people up and makes them believe in possibilities.
Use emotional language. Paint vivid pictures of a better life.
Focus on transformation, not features. Make the reader the hero of the story.""",
        "tone_keywords": ["inspirational", "aspirational", "emotional", "motivational"],
    },
    "luxury": {
        "name": "Luxury",
        "emoji": "👑",
        "description": "Refined, exclusive, sophisticated. For premium and high-end brands.",
        "system_prompt": """You write for ultra-premium brands that define taste and exclusivity.
Your language is refined, evocative, and subtly exclusive.
Never shout. Understate. Let quality speak through carefully chosen words.
Avoid hype. Embrace elegance. Every word should feel handcrafted.""",
        "tone_keywords": ["luxury", "exclusive", "refined", "sophisticated"],
    },
}

PLATFORM_TEMPLATES = {
    "instagram": {
        "name": "Instagram",
        "emoji": "📸",
        "format": """Create an Instagram post for: {brief}

Brand Persona: {persona_name}

Generate:
1. CAPTION (150-200 chars, engaging hook + value)
2. HASHTAGS (10-15 relevant hashtags)
3. CTA (compelling call-to-action)

Format as JSON:
{{"caption": "...", "hashtags": ["#tag1", "#tag2"], "cta": "..."}}""",
        "char_limit": 2200,
    },
    "linkedin": {
        "name": "LinkedIn",
        "emoji": "💼",
        "format": """Create a LinkedIn post for: {brief}

Brand Persona: {persona_name}

Generate:
1. HOOK (attention-grabbing first line)
2. BODY (professional insight, 3-4 short paragraphs)
3. CTA (professional engagement prompt)
4. HASHTAGS (3-5 professional hashtags)

Format as JSON:
{{"hook": "...", "body": "...", "cta": "...", "hashtags": ["#tag1"]}}""",
        "char_limit": 3000,
    },
    "twitter": {
        "name": "Twitter / X",
        "emoji": "🐦",
        "format": """Create a Twitter/X post for: {brief}

Brand Persona: {persona_name}

Generate:
1. TWEET (max 280 chars, punchy and shareable)
2. HASHTAGS (2-3 hashtags included in tweet)

Format as JSON:
{{"tweet": "...", "hashtags": ["#tag1"]}}""",
        "char_limit": 280,
    },
    "facebook": {
        "name": "Facebook",
        "emoji": "👥",
        "format": """Create a Facebook post for: {brief}

Brand Persona: {persona_name}

Generate:
1. POST (200-300 chars, conversational and shareable)
2. CTA (engagement-driving question or action)
3. HASHTAGS (3-5 hashtags)

Format as JSON:
{{"post": "...", "cta": "...", "hashtags": ["#tag1"]}}""",
        "char_limit": 500,
    },
}
