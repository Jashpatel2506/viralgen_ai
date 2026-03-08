"""
AI Agents for ViralGen AI
- PromptEnhancerAgent: Rewrites user brief into detailed image prompt (Week 2)
- CopyGeneratorAgent: Generates platform-specific copy with brand voice (Week 1)
"""

import json
import logging
import os
import re
from django.conf import settings
from .personas import BRAND_PERSONAS, PLATFORM_TEMPLATES

logger = logging.getLogger('generator')


def is_valid_anthropic_key():
    key = getattr(settings, 'ANTHROPIC_API_KEY', '')
    return key and key.startswith('sk-ant-') and len(key) > 20


class PromptEnhancerAgent:
    """
    Week 2: Invisible AI layer that rewrites simple user briefs
    into detailed, high-quality image generation prompts.
    """

    SYSTEM_PROMPT = """You are an expert AI image prompt engineer specializing in commercial photography and advertising.
Your job is to transform simple product/concept descriptions into rich, detailed prompts for AI image generation.

Rules:
- Always specify: subject, environment, lighting, camera style, mood, quality tags
- Use cinematic photography language
- Include technical specs: 8k, photorealistic, professional photography
- Add atmosphere: golden hour, studio lighting, bokeh, etc.
- Consider the marketing context and brand appeal
- Output ONLY the enhanced prompt, nothing else. No preamble, no explanation."""

    def enhance(self, brief: str, platform: str = "instagram", persona: str = "professional") -> str:
        """Transform a simple brief into a detailed image prompt."""

        # Use mock if no valid API key
        if not is_valid_anthropic_key():
            return self._mock_enhance(brief, platform, persona)

        try:
            import anthropic
            client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
            user_msg = f"""Transform this marketing brief into a detailed AI image generation prompt:

Brief: "{brief}"
Platform: {platform}
Brand tone: {persona}

Create a photorealistic commercial image prompt that would work perfectly for {platform} marketing.
Output only the enhanced prompt."""

            message = client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=300,
                system=self.SYSTEM_PROMPT,
                messages=[{"role": "user", "content": user_msg}]
            )
            enhanced = message.content[0].text.strip()
            logger.info(f"Prompt enhanced: '{brief[:50]}' -> '{enhanced[:80]}...'")
            return enhanced
        except Exception as e:
            logger.error(f"Prompt enhancement failed: {e}")
            return self._mock_enhance(brief, platform, persona)

    def _mock_enhance(self, brief: str, platform: str, persona: str) -> str:
        """Fallback prompt enhancer without API key."""
        styles = {
            "instagram": "cinematic close-up, vibrant colors, Instagram-ready composition, shallow depth of field, bokeh background",
            "linkedin": "professional corporate photography, clean background, business aesthetic, high-end commercial look",
            "twitter": "bold graphic composition, high contrast, eye-catching colors, social media optimized",
            "facebook": "warm lifestyle photography, natural lighting, relatable scene, community feel",
        }
        style = styles.get(platform, styles["instagram"])
        return f"photorealistic professional photograph of {brief}, {style}, studio lighting, 8k resolution, sharp focus, commercial photography, award-winning composition"


class CopyGeneratorAgent:
    """
    Week 1: Generates platform-specific marketing copy with brand voice enforcement.
    """

    def generate(self, brief: str, platform: str, persona_key: str) -> dict:
        """Generate marketing copy - uses mock if no valid API key."""

        if not is_valid_anthropic_key():
            return self._mock_generate(brief, platform, persona_key)

        try:
            import anthropic
            persona = BRAND_PERSONAS.get(persona_key, BRAND_PERSONAS["professional"])
            platform_cfg = PLATFORM_TEMPLATES.get(platform, PLATFORM_TEMPLATES["instagram"])

            client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)

            prompt = platform_cfg["format"].format(
                brief=brief,
                persona_name=persona["name"],
            )

            message = client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=600,
                system=persona["system_prompt"],
                messages=[{"role": "user", "content": prompt}]
            )

            raw = message.content[0].text.strip()

            try:
                clean = re.sub(r'```json|```', '', raw).strip()
                copy_data = json.loads(clean)
            except json.JSONDecodeError:
                copy_data = {"raw_copy": raw}

            copy_data["persona"] = persona["name"]
            copy_data["platform"] = platform_cfg["name"]
            logger.info(f"Copy generated for {platform}/{persona_key}: '{brief[:50]}'")
            return {"success": True, "copy": copy_data}

        except Exception as e:
            logger.error(f"Copy generation failed: {e}")
            return self._mock_generate(brief, platform, persona_key)

    def _mock_generate(self, brief: str, platform: str, persona_key: str) -> dict:
        """Returns realistic mock copy for testing without API key."""
        persona = BRAND_PERSONAS.get(persona_key, BRAND_PERSONAS["professional"])

        persona_copy = {
            "professional": {
                "instagram": {
                    "caption": f"Engineered for peak performance. {brief.title()} delivers measurable results for professionals who demand excellence in every step.",
                    "hashtags": ["#Performance", "#Professional", "#Excellence", "#Innovation", "#Quality", "#Results", "#Premium", "#ProGrade"],
                    "cta": "Explore the collection — link in bio.",
                },
                "linkedin": {
                    "hook": f"How {brief} is redefining industry standards in 2026.",
                    "body": f"In today's performance-driven market, {brief} represents a significant advancement. Our data shows professionals who invest in quality equipment see a 34% improvement in output. The details matter — from materials to design, every element is optimized for results.",
                    "cta": "What performance investments have driven the most ROI for your team?",
                    "hashtags": ["#Innovation", "#Performance", "#Leadership", "#B2B"],
                },
                "twitter": {
                    "tweet": f"Performance isn't optional. {brief.title()} — built for professionals who refuse to compromise. Results speak louder than specs. #Performance #ProGrade",
                    "hashtags": ["#Performance", "#ProGrade"],
                },
                "facebook": {
                    "post": f"Introducing {brief} — where professional-grade performance meets everyday practicality. Designed with input from industry experts, built to exceed expectations.",
                    "cta": "Comment below: What performance feature matters most to you?",
                    "hashtags": ["#Performance", "#Professional", "#Quality"],
                },
            },
            "witty": {
                "instagram": {
                    "caption": f"Plot twist: {brief} actually makes you faster. (We checked. Science agrees. Your excuses don't.) 😏",
                    "hashtags": ["#NoExcuses", "#FastAF", "#JustSaying", "#GameChanger", "#SorryNotSorry", "#TreatYourself", "#RunnerLife"],
                    "cta": "Tap the link in bio before your willpower runs out. ⚡",
                },
                "linkedin": {
                    "hook": f"Unpopular opinion: {brief} is the best business decision you'll make this quarter.",
                    "body": f"Hear me out. We obsessed over every detail of {brief} so you don't have to. The result? Something that actually works as hard as your Monday morning coffee. Sometimes the best ROI comes from the most unexpected places.",
                    "cta": "Agree or disagree? Drop your take below 👇",
                    "hashtags": ["#HotTake", "#Innovation", "#WorkSmart"],
                },
                "twitter": {
                    "tweet": f"Me before {brief}: struggling. Me after: still struggling but make it fashion. 😂 Seriously though — this thing slaps. #GameChanger #TrustMe",
                    "hashtags": ["#GameChanger", "#TrustMe"],
                },
                "facebook": {
                    "post": f"Warning: {brief} may cause excessive confidence, unsolicited compliments, and the sudden urge to show everyone. Side effects include peak performance. You've been warned. 😄",
                    "cta": "Tag someone who needs this warning label in their life!",
                    "hashtags": ["#JustSaying", "#TreatYourself"],
                },
            },
            "urgent": {
                "instagram": {
                    "caption": f"⚠️ LIMITED DROP: {brief.title()} — only 50 units left. Once they're gone, they're GONE. Don't be the person who missed out.",
                    "hashtags": ["#LimitedEdition", "#ActFast", "#LastChance", "#FOMO", "#DontMissOut", "#ExclusiveDrop"],
                    "cta": "🔥 SHOP NOW — link in bio. Clock is ticking.",
                },
                "linkedin": {
                    "hook": f"⏰ Last chance: {brief} pricing increases in 48 hours.",
                    "body": f"We're closing our early access window for {brief} this Friday. Over 2,000 professionals have already secured their spot. The question isn't whether you need this — it's whether you'll act before the deadline.",
                    "cta": "Secure your access now before prices increase →",
                    "hashtags": ["#LimitedTime", "#ActNow", "#Exclusive"],
                },
                "twitter": {
                    "tweet": f"🚨 FLASH SALE: {brief.title()} — 40% OFF next 3 hours ONLY. No extensions. No exceptions. Link below. GO. #FlashSale #ActFast",
                    "hashtags": ["#FlashSale", "#ActFast"],
                },
                "facebook": {
                    "post": f"🔴 URGENT: {brief.title()} flash sale ends at midnight tonight. We will NOT be restocking at this price. 847 people are viewing this right now.",
                    "cta": "👉 CLAIM YOUR DISCOUNT NOW before it expires!",
                    "hashtags": ["#FlashSale", "#LimitedTime", "#ActNow"],
                },
            },
            "inspirational": {
                "instagram": {
                    "caption": f"Every champion started somewhere. {brief.title()} is where your story begins. ✨ The journey of a thousand miles starts with one powerful step.",
                    "hashtags": ["#Motivation", "#Champion", "#YourJourney", "#Believe", "#Inspire", "#NoLimits", "#Unstoppable"],
                    "cta": "Start your journey today — link in bio. 🌟",
                },
                "linkedin": {
                    "hook": f"The difference between where you are and where you want to be? {brief}.",
                    "body": f"Every breakthrough begins with a decision to invest in yourself. {brief.title()} isn't just a product — it's a commitment to your potential. The professionals who reach the top don't wait for perfect conditions. They create them.",
                    "cta": "What one investment would most transform your performance this year?",
                    "hashtags": ["#Growth", "#Potential", "#Success", "#Mindset"],
                },
                "twitter": {
                    "tweet": f"Your future self is thanking you for choosing {brief} today. 🌟 Invest in what moves you forward. The best version of you is waiting. #Inspire #Believe",
                    "hashtags": ["#Inspire", "#Believe"],
                },
                "facebook": {
                    "post": f"To everyone chasing their dreams with everything they've got — {brief.title()} was made for you. Because greatness doesn't happen by accident. It happens with the right tools and an unbreakable spirit. 💪",
                    "cta": "Share this with someone who needs to hear it today. ❤️",
                    "hashtags": ["#Inspire", "#Motivation", "#Believe"],
                },
            },
            "luxury": {
                "instagram": {
                    "caption": f"Some things simply cannot be rushed. {brief.title()} — crafted for those who understand that true quality is felt, not explained.",
                    "hashtags": ["#Luxury", "#Craftsmanship", "#Exclusive", "#Premium", "#Refined", "#Timeless"],
                    "cta": "Discover the collection.",
                },
                "linkedin": {
                    "hook": f"Excellence is not a feature. It is the foundation. Introducing {brief}.",
                    "body": f"At the highest level, {brief} represents our uncompromising commitment to craft. Each detail considered. Each material selected with purpose. For those who have earned the right to expect nothing less than extraordinary.",
                    "cta": "For exclusive access, connect with our private client team.",
                    "hashtags": ["#Luxury", "#Excellence", "#Premium", "#Exclusive"],
                },
                "twitter": {
                    "tweet": f"Not for everyone. Designed for the discerning few who know the difference. {brief.title()} — where luxury meets legacy. #Luxury #Exclusive",
                    "hashtags": ["#Luxury", "#Exclusive"],
                },
                "facebook": {
                    "post": f"True luxury is never loud. {brief.title()} speaks through quality, precision, and an unwavering standard that those who matter will immediately recognise.",
                    "cta": "Request your private consultation.",
                    "hashtags": ["#Luxury", "#Premium", "#Exclusive"],
                },
            },
        }

        # Get copy for persona, fallback to professional
        persona_data = persona_copy.get(persona_key, persona_copy["professional"])
        copy_data = persona_data.get(platform, persona_data.get("instagram", {}))
        copy_data["persona"] = persona["name"]
        copy_data["platform"] = platform.capitalize()

        logger.info(f"Mock copy generated for {platform}/{persona_key}")
        return {"success": True, "copy": copy_data}


class ImageGeneratorAgent:
    """
    Week 2: Handles image generation via Stability AI or DALL-E 3.
    Integrates with async Celery pipeline (Week 3).
    """

    def generate(self, enhanced_prompt: str, job_id: str) -> dict:
        """Generate image and save to disk. Returns file path."""
        provider = settings.IMAGE_PROVIDER

        if provider == "stability":
            return self._generate_stability(enhanced_prompt, job_id)
        elif provider == "dalle":
            return self._generate_dalle(enhanced_prompt, job_id)
        else:
            return self._generate_placeholder(enhanced_prompt, job_id)

    def _generate_stability(self, prompt: str, job_id: str) -> dict:
        """Generate via Stability AI API."""
        import requests

        api_key = getattr(settings, 'STABILITY_API_KEY', '')
        if not api_key or api_key == 'your-key-here':
            logger.warning("No Stability API key, using placeholder")
            return self._generate_placeholder(prompt, job_id)

        try:
            url = "https://api.stability.ai/v1/generation/stable-diffusion-xl-1024-v1-0/text-to-image"
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "Accept": "application/json",
            }
            body = {
                "text_prompts": [
                    {"text": prompt, "weight": 1},
                    {"text": "blurry, low quality, distorted, watermark, text", "weight": -1}
                ],
                "cfg_scale": 7,
                "height": 1024,
                "width": 1024,
                "steps": 30,
                "samples": 1,
            }

            response = requests.post(url, headers=headers, json=body, timeout=120)
            response.raise_for_status()
            data = response.json()

            import base64
            img_data = base64.b64decode(data["artifacts"][0]["base64"])
            output_dir = settings.IMAGE_OUTPUT_DIR
            os.makedirs(output_dir, exist_ok=True)
            filename = f"{job_id}.png"
            filepath = os.path.join(output_dir, filename)
            with open(filepath, 'wb') as f:
                f.write(img_data)

            return {"success": True, "filename": filename, "provider": "stability"}

        except Exception as e:
            logger.error(f"Stability AI error: {e}")
            return self._generate_placeholder(prompt, job_id)

    def _generate_dalle(self, prompt: str, job_id: str) -> dict:
        """Generate via DALL-E 3."""
        import requests

        api_key = getattr(settings, 'OPENAI_API_KEY', '')
        if not api_key:
            return self._generate_placeholder(prompt, job_id)

        try:
            import openai
            client = openai.OpenAI(api_key=api_key)
            response = client.images.generate(
                model="dall-e-3",
                prompt=prompt,
                size="1024x1024",
                quality="standard",
                n=1,
            )
            img_url = response.data[0].url
            img_response = requests.get(img_url, timeout=60)
            img_response.raise_for_status()

            output_dir = settings.IMAGE_OUTPUT_DIR
            os.makedirs(output_dir, exist_ok=True)
            filename = f"{job_id}.png"
            filepath = os.path.join(output_dir, filename)
            with open(filepath, 'wb') as f:
                f.write(img_response.content)

            return {"success": True, "filename": filename, "provider": "dalle"}

        except Exception as e:
            logger.error(f"DALL-E error: {e}")
            return self._generate_placeholder(prompt, job_id)

    def _generate_placeholder(self, prompt: str, job_id: str) -> dict:
        """Generate a styled placeholder image."""
        from PIL import Image, ImageDraw
        import textwrap

        output_dir = settings.IMAGE_OUTPUT_DIR
        os.makedirs(output_dir, exist_ok=True)
        filename = f"{job_id}.png"
        filepath = os.path.join(output_dir, filename)

        img = Image.new('RGB', (1024, 1024))
        draw = ImageDraw.Draw(img)

        # Dark gradient background
        for y in range(1024):
            r = int(15 + (y / 1024) * 25)
            g = int(8 + (y / 1024) * 15)
            b = int(50 + (y / 1024) * 70)
            draw.line([(0, y), (1024, y)], fill=(r, g, b))

        # Decorative border
        for i in range(3):
            offset = i * 8
            draw.rectangle(
                [30 + offset, 30 + offset, 993 - offset, 993 - offset],
                outline=(0, 180 + i * 20, 220 + i * 10)
            )

        # Center box
        draw.rectangle([100, 380, 924, 644], fill=(20, 25, 60))
        draw.rectangle([100, 380, 924, 644], outline=(0, 212, 255))

        # Title text
        draw.text((512, 430), "ViralGen AI", fill=(0, 212, 255), anchor="mm")
        draw.text((512, 480), "Generated Visual Placeholder", fill=(200, 200, 200), anchor="mm")

        # Brief text
        wrapped = textwrap.wrap(prompt[:100], width=48)
        y_pos = 540
        for line in wrapped[:2]:
            draw.text((512, y_pos), line, fill=(140, 160, 200), anchor="mm")
            y_pos += 30

        draw.text((512, 980), "Configure IMAGE_PROVIDER in .env for real images", fill=(60, 80, 100), anchor="mm")

        img.save(filepath, 'PNG')
        logger.info(f"Placeholder image saved: {filepath}")
        return {"success": True, "filename": filename, "provider": "placeholder"}