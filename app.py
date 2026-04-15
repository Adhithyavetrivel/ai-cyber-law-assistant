from flask import Flask, jsonify, request, render_template
from flask_cors import CORS
from dotenv import load_dotenv
from utils.intent import detect_intent
from utils.openai_client import ask_openai
from utils.prompts import (
    SYSTEM_PROMPT_QA,
    SYSTEM_PROMPT_FIR,
    SYSTEM_PROMPT_RISK,
    SYSTEM_PROMPT_QUIZ,
    SYSTEM_PROMPT_CHECKLIST,
    SYSTEM_PROMPT_RECOMMEND
)
from routes.qa import qa_bp
from routes.fir import fir_bp
from routes.risk import risk_bp
from routes.quiz import quiz_bp
from routes.checklist import checklist_bp
from routes.search import search_bp
from routes.recommend import recommend_bp
import os

load_dotenv()

app = Flask(__name__)
CORS(app)

# Register all blueprints
app.register_blueprint(qa_bp)
app.register_blueprint(fir_bp)
app.register_blueprint(risk_bp)
app.register_blueprint(quiz_bp)
app.register_blueprint(checklist_bp)
app.register_blueprint(search_bp)
app.register_blueprint(recommend_bp)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/ping", methods=["GET"])
def ping():
    return jsonify({"status": "ok", "message": "Cyber Law Assistant is live"})

@app.route("/detect-intent", methods=["POST"])
def intent_route():
    data = request.get_json()
    message = data.get("message", "")
    intent = detect_intent(message)
    return jsonify({"message": message, "intent": intent})

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    message = data.get("message", "").strip()

    if not message:
        return jsonify({"error": "Message is required"}), 400

    intent = detect_intent(message)

    # Quiz intent
    if intent == "quiz":
        from routes.quiz import parse_quiz_batch
        prompt = f"""
Generate exactly 5 different multiple choice questions about: {message}
Cover IT Act sections, IPC cyber sections, cybercrime types, Indian cases.

Use this format for each:
Q1: <question>
A) <option>
B) <option>
C) <option>
D) <option>
Answer: <A/B/C/D>
Explanation: <brief explanation>

Q2: <question>
A) <option>
B) <option>
C) <option>
D) <option>
Answer: <A/B/C/D>
Explanation: <brief explanation>

Q3: <question>
A) <option>
B) <option>
C) <option>
D) <option>
Answer: <A/B/C/D>
Explanation: <brief explanation>

Q4: <question>
A) <option>
B) <option>
C) <option>
D) <option>
Answer: <A/B/C/D>
Explanation: <brief explanation>

Q5: <question>
A) <option>
B) <option>
C) <option>
D) <option>
Answer: <A/B/C/D>
Explanation: <brief explanation>

Make all 5 different. Do not repeat.
"""
        answer    = ask_openai(SYSTEM_PROMPT_QUIZ, prompt)
        questions = parse_quiz_batch(answer)
        return jsonify({
            "intent":    "quiz",
            "question":  message,
            "answer":    answer,
            "questions": questions,
            "total":     len(questions)
        })

    # Checklist intent
    if intent == "checklist":
        from routes.checklist import parse_checklist
        enhanced = f"Generate evidence checklist for: {message}"
        answer   = ask_openai(SYSTEM_PROMPT_CHECKLIST, enhanced)
        items    = parse_checklist(answer)
        return jsonify({
            "intent":   "checklist",
            "question": message,
            "answer":   answer,
            "items":    items
        })

    # Search intent
    if intent == "search":
        from routes.search import (
            scrape_google,
            scrape_livelaw,
            scrape_indiacode
        )
        enhanced_query  = f"India cyber law {message} IT Act"
        google_results  = scrape_google(enhanced_query)
        livelaw_results = scrape_livelaw(message)
        kanoon_results  = scrape_indiacode(message)

        all_results = []
        if google_results:
            all_results.append("=== Web Results ===")
            all_results.extend(google_results[:3])
        if livelaw_results:
            all_results.append("=== LiveLaw Cases ===")
            all_results.extend(livelaw_results[:3])
        if kanoon_results:
            all_results.append("=== Indian Kanoon ===")
            all_results.extend(kanoon_results[:3])

        context = "\n".join(all_results) if all_results else "No results found."
        summary_prompt = f"""
        User asked: "{message}"
        Web data: {context}
        Summarize with relevant Indian cyber law sections.
        """
        answer = ask_openai(SYSTEM_PROMPT_QA, summary_prompt)
        return jsonify({
            "intent":   "search",
            "question": message,
            "answer":   answer,
            "sources": {
                "google":  google_results[:3],
                "livelaw": livelaw_results[:3],
                "kanoon":  kanoon_results[:3]
            }
        })

    # Recommend intent
    if intent == "recommend":
        from routes.recommend import STATIC_RESOURCES
        prompt = f"Recommend resources to learn about: {message}"
        answer = ask_openai(SYSTEM_PROMPT_RECOMMEND, prompt)
        return jsonify({
            "intent":           "recommend",
            "question":         message,
            "answer":           answer,
            "static_resources": STATIC_RESOURCES
        })

    # Default intents — QA, FIR, Risk
    prompt_map = {
        "qa":   SYSTEM_PROMPT_QA,
        "fir":  SYSTEM_PROMPT_FIR,
        "risk": SYSTEM_PROMPT_RISK
    }

    system_prompt = prompt_map.get(intent, SYSTEM_PROMPT_QA)
    answer        = ask_openai(system_prompt, message)

    risk_level = None
    if intent == "risk":
        from routes.risk import extract_risk_level
        risk_level = extract_risk_level(answer)

    return jsonify({
        "intent":     intent,
        "question":   message,
        "answer":     answer,
        "risk_level": risk_level
    })

if __name__ == "__main__":
    app.run(debug=True, port=5000)
    