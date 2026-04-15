from flask import Blueprint, request, jsonify
from utils.openai_client import ask_openai
from utils.prompts import SYSTEM_PROMPT_FIR

fir_bp = Blueprint("fir", __name__)

@fir_bp.route("/fir", methods=["POST"])
def generate_fir():
    data = request.get_json()
    message = data.get("message", "").strip()

    if not message:
        return jsonify({"error": "Please describe your complaint"}), 400

    # Enhanced prompt with user's description
    enhanced_prompt = f"""
    The user wants to file a cybercrime complaint about:
    {message}

    Generate a complete FIR draft with:
    1. TO: (Cyber Crime Cell / Police Station)
    2. SUBJECT: (one line)
    3. COMPLAINANT DETAILS: (placeholders)
    4. DATE & PLACE OF INCIDENT:
    5. DESCRIPTION OF OFFENSE:
    6. APPLICABLE SECTIONS: (IT Act + IPC)
    7. RELIEF SOUGHT:
    8. DECLARATION
    9. Signature placeholder

    Make it formal and ready to print.
    """

    response = ask_openai(SYSTEM_PROMPT_FIR, enhanced_prompt)
    return jsonify({
        "intent": "fir",
        "draft": response
    })