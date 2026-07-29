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
    SYSTEM_PROMPT_RECOMMEND,
    SYSTEM_PROMPT_SUMMARY
)

from routes.qa import qa_bp
from routes.fir import fir_bp
from routes.risk import risk_bp
from routes.quiz import quiz_bp
from routes.checklist import checklist_bp
from routes.search import search_bp
from routes.recommend import recommend_bp

load_dotenv()

app = Flask(__name__)
CORS(app)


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
    return jsonify({
        "status": "ok",
        "message": "Cyber Law Assistant is live"
    })


@app.route("/detect-intent", methods=["POST"])
def intent_route():
    data = request.get_json(silent=True) or {}
    message = data.get("message", "").strip()

    intent = detect_intent(message)

    return jsonify({
        "message": message,
        "intent": intent
    })


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    message = data.get("message", "").strip()

    if not message:
        return jsonify({
            "error": "Message is required"
        }), 400


    summary_keywords = [
        "summarize this case",
        "summarise this case",
        "summarize my case",
        "summarise my case",
        "case summary",
        "incident summary",
        "summarize this incident",
        "summarise this incident",
        "summarize my incident",
        "summarise my incident"
    ]

    if any(keyword in message.lower() for keyword in summary_keywords):
        answer = ask_openai(
            SYSTEM_PROMPT_SUMMARY,
            message
        )

        return jsonify({
            "intent": "summary",
            "question": message,
            "answer": answer
        })

    # Detect existing intents
    intent = detect_intent(message)



    if intent == "quiz":
        from routes.quiz import parse_quiz_batch

        prompt = f"""
Generate exactly 5 different multiple choice questions about: {message}

Cover:
- IT Act sections
- Indian cyber laws
- Cybercrime types
- Important Indian cybercrime cases

Use this exact format:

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

Make all five questions different.
Do not repeat questions.
"""

        answer = ask_openai(
            SYSTEM_PROMPT_QUIZ,
            prompt
        )

        questions = parse_quiz_batch(answer)

        return jsonify({
            "intent": "quiz",
            "question": message,
            "answer": answer,
            "questions": questions,
            "total": len(questions)
        })


    if intent == "checklist":
        from routes.checklist import parse_checklist

        enhanced_prompt = (
            f"Generate an evidence checklist for this incident: {message}"
        )

        answer = ask_openai(
            SYSTEM_PROMPT_CHECKLIST,
            enhanced_prompt
        )

        items = parse_checklist(answer)

        return jsonify({
            "intent": "checklist",
            "question": message,
            "answer": answer,
            "items": items
        })


    if intent == "search":
        from routes.search import (
            scrape_google,
            scrape_livelaw,
            scrape_indiacode
        )

        enhanced_query = f"India cyber law {message} IT Act"

        google_results = scrape_google(enhanced_query)
        livelaw_results = scrape_livelaw(message)
        kanoon_results = scrape_indiacode(message)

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

        context = (
            "\n".join(all_results)
            if all_results
            else "No results found."
        )

        summary_prompt = f"""
User asked:

{message}

Search results:

{context}

Summarize the results and mention relevant Indian cyber-law provisions.
"""

        answer = ask_openai(
            SYSTEM_PROMPT_QA,
            summary_prompt
        )

        return jsonify({
            "intent": "search",
            "question": message,
            "answer": answer,
            "sources": {
                "google": google_results[:3],
                "livelaw": livelaw_results[:3],
                "kanoon": kanoon_results[:3]
            }
        })


    if intent == "recommend":
        from routes.recommend import STATIC_RESOURCES

        prompt = (
            f"Recommend useful resources to learn about: {message}"
        )

        answer = ask_openai(
            SYSTEM_PROMPT_RECOMMEND,
            prompt
        )

        return jsonify({
            "intent": "recommend",
            "question": message,
            "answer": answer,
            "static_resources": STATIC_RESOURCES
        })

    prompt_map = {
        "qa": SYSTEM_PROMPT_QA,
        "fir": SYSTEM_PROMPT_FIR,
        "risk": SYSTEM_PROMPT_RISK
    }

    system_prompt = prompt_map.get(
        intent,
        SYSTEM_PROMPT_QA
    )

    answer = ask_openai(
        system_prompt,
        message
    )

    risk_level = None

    if intent == "risk":
        from routes.risk import extract_risk_level

        risk_level = extract_risk_level(answer)

    return jsonify({
        "intent": intent,
        "question": message,
        "answer": answer,
        "risk_level": risk_level
    })


if __name__ == "__main__":
    app.run(
        debug=True,
        port=5000
    )