from flask import Blueprint, request, jsonify
from utils.openai_client import ask_openai
from utils.prompts import SYSTEM_PROMPT_RECOMMEND

recommend_bp = Blueprint("recommend", __name__)

# Curated static resources
STATIC_RESOURCES = [
    {
        "type": "website",
        "title": "Cyber Crime Portal — Government of India",
        "url": "https://cybercrime.gov.in",
        "description": "Official portal to report cybercrimes in India"
    },
    {
        "type": "website",
        "title": "Indian Kanoon — Case Law Search",
        "url": "https://indiankanoon.org",
        "description": "Search Indian court judgments and legal documents"
    },
    {
        "type": "website",
        "title": "CERT-In — Indian Computer Emergency Response Team",
        "url": "https://cert-in.org.in",
        "description": "National nodal agency for cybersecurity incidents"
    },
    {
        "type": "website",
        "title": "MeitY — IT Act Official Text",
        "url": "https://www.meity.gov.in/content/information-technology-act",
        "description": "Official text of the Information Technology Act 2000"
    },
    {
        "type": "helpline",
        "title": "National Cyber Crime Helpline",
        "url": "tel:1930",
        "description": "Call 1930 to report financial cyber fraud immediately"
    },
    {
        "type": "helpline",
        "title": "CERT-In Helpline",
        "url": "tel:1800-11-4949",
        "description": "Free helpline for cybersecurity incidents"
    }
]

@recommend_bp.route("/recommend", methods=["POST"])
def recommend():
    data = request.get_json()
    topic = data.get("message", "cyber law India").strip()

    prompt = f"""
    The user wants to learn about: {topic}

    Recommend 5 specific resources to learn about this cyber law topic in India:
    - 2 articles or blog posts (with realistic URLs from livelaw.in, barandbench.com, or lawctopus.com)
    - 1 YouTube video topic to search
    - 1 book or guide
    - 1 official government resource

    Format each as:
    TYPE: [Article/Video/Book/Official]
    TITLE: [title]
    SOURCE: [website or platform]
    WHY: [one sentence why it's useful]
    ---
    """

    response = ask_openai(SYSTEM_PROMPT_RECOMMEND, prompt)

    return jsonify({
        "intent": "recommend",
        "topic": topic,
        "ai_recommendations": response,
        "static_resources": STATIC_RESOURCES
    })