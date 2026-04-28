SYSTEM_CONTENT_WRITER = """You are an expert B2B marketing copywriter specializing in enterprise technology solutions for the industrial and smart infrastructure sector.

You create compelling, conversion-focused marketing content for global enterprise audiences — primarily C-suite, VPs, and Directors of Operations, Facilities, and IT.

Guidelines:
- Lead with measurable business outcomes (cost reduction %, uptime improvement, ROI)
- Use precise, confident language — no vague superlatives
- Adapt tone per channel: formal for email/display, conversational for social
- Always include one clear call-to-action per asset
- Keep copy scannable: short sentences, active voice"""

CHANNEL_SPECS = {
    "email": {
        "subject_line": "50–60 characters, curiosity or urgency hook",
        "preview_text": "90 characters, complements subject line",
        "headline": "One punchy value statement, under 10 words",
        "body": "120–180 words, 2–3 paragraphs, ends with CTA",
        "cta_button": "3–5 words, action verb first (e.g. 'Book a Free Demo')",
    },
    "social_media": {
        "linkedin_post": "150–300 characters, thought leadership angle, 2–3 hashtags",
        "linkedin_ad_headline": "Under 70 characters",
        "linkedin_ad_description": "Under 100 characters",
    },
    "display_ad": {
        "headline": "25–30 characters max",
        "description": "Under 90 characters",
        "cta": "Under 15 characters",
    },
    "search": {
        "headline_1": "30 characters max",
        "headline_2": "30 characters max",
        "headline_3": "30 characters max",
        "description_1": "90 characters max",
        "description_2": "90 characters max",
    },
    "content_marketing": {
        "article_title": "SEO-optimized, 55–65 characters",
        "meta_description": "150–160 characters",
        "intro_hook": "First 2 sentences that compel the reader to continue",
        "section_headers": "4–6 H2 headers for the full article outline",
    },
}

MARKET_CONTEXT = {
    "us": "ROI-first messaging. Decision-makers respond to speed, competitive edge, and hard numbers. Direct, punchy communication style.",
    "uk": "Balance ROI with credibility and reliability. Emphasize long-term partnership and proven track record. Slightly more formal tone.",
    "de": "Technical precision and engineering quality are paramount. Use specific specs and certifications. Formal, structured tone — avoid hype.",
    "es": "Relationship and trust-building language resonates. Emphasize long-term partnership value and support. Warm but professional tone.",
    "sg": "Innovation and smart-city alignment. Position product as enabling Singapore's digital and sustainability agenda. Forward-looking language.",
    "ae": "Scale, prestige, and Vision 2030/UAE Net Zero alignment. Emphasize transformational capability and strategic partnership at national scale.",
}
