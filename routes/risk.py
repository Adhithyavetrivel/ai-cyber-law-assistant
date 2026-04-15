from flask import Blueprint, request, jsonify
from utils.openai_client import ask_openai
from utils.prompts import SYSTEM_PROMPT_RISK
import re

risk_bp = Blueprint("risk", __name__)

def extract_risk_level(text: str) -> str:
    text_upper = text.upper()
    if "CRITICAL" in text_upper:
        return "CRITICAL"
    elif "HIGH" in text_upper:
        return "HIGH"
    elif "MEDIUM" in text_upper:
        return "MEDIUM"
    elif "LOW" in text_upper:
        return "LOW"
    return "UNKNOWN"

@risk_bp.route("/risk", methods=["POST"])
def assess_risk():
    data = request.get_json()
    message = data.get("message", "").strip()

    if not message:
        return jsonify({"error": "Please describe your situation"}), 400

    enhanced_prompt = f"""
    Analyze this cyber situation for risk under Indian law:
    {message}

    Respond in EXACTLY this format:
    RISK LEVEL: [Low/Medium/High/Critical]

    APPLICABLE LAWS:
    - [List each law and section]

    POTENTIAL PENALTY:
    - [Jail term and/or fine]

    WHAT YOU SHOULD DO:
    1. [Step 1]
    2. [Step 2]
    3. [Step 3]

    WHAT YOU SHOULD NOT DO:
    1. [Step 1]
    2. [Step 2]
    """

    response = ask_openai(SYSTEM_PROMPT_RISK, enhanced_prompt)
    risk_level = extract_risk_level(response)

    return jsonify({
        "intent": "risk",
        "situation": message,
        "risk_level": risk_level,
        "assessment": response
    })
