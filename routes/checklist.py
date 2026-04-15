from flask import Blueprint, request, jsonify
from utils.openai_client import ask_openai
from utils.prompts import SYSTEM_PROMPT_CHECKLIST
import re

checklist_bp = Blueprint("checklist", __name__)

def parse_checklist(text: str) -> list:
    """Extract numbered or bulleted items from AI response"""
    lines = text.strip().split('\n')
    items = []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        # Match numbered (1. item) or bulleted (- item or * item)
        match = re.match(r'^[\d\-\*\•]+[\.\)]\s*(.+)', line)
        if match:
            items.append(match.group(1).strip())
        elif line.startswith('-') or line.startswith('*') or line.startswith('•'):
            items.append(line[1:].strip())
        elif re.match(r'^\d+\.', line):
            items.append(re.sub(r'^\d+\.\s*', '', line))
        elif len(line) > 10 and not line.endswith(':'):
            items.append(line)
    return items

@checklist_bp.route("/checklist", methods=["POST"])
def get_checklist():
    data = request.get_json()
    message = data.get("message", "").strip()

    if not message:
        return jsonify({"error": "Please describe the cybercrime"}), 400

    enhanced_prompt = f"""
    Generate an evidence preservation checklist for this cybercrime situation:
    {message}

    Provide 10-12 specific actionable steps.
    Format as a numbered list.
    Include:
    - Immediate actions (first 5 minutes)
    - Screenshot/recording steps
    - What metadata to preserve
    - Who to contact (cyber cell number, CERT-In)
    - What NOT to do
    Keep each item to 1-2 sentences max.
    """

    response = ask_openai(SYSTEM_PROMPT_CHECKLIST, enhanced_prompt)
    items = parse_checklist(response)

    return jsonify({
        "intent": "checklist",
        "situation": message,
        "items": items,
        "raw": response
    })