from flask import Blueprint, request, jsonify
from utils.openai_client import ask_openai
from utils.prompts import SYSTEM_PROMPT_QA

qa_bp = Blueprint("qa", __name__)

@qa_bp.route("/ask", methods=["POST"])
def ask():
    data = request.get_json()
    message = data.get("message", "").strip()

    if not message:
        return jsonify({"error": "Message is required"}), 400

    response = ask_openai(SYSTEM_PROMPT_QA, message)
    return jsonify({
        "intent": "qa",
        "question": message,
        "answer": response
    })
