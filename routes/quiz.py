from flask import Blueprint, request, jsonify
from utils.openai_client import ask_openai
from utils.prompts import SYSTEM_PROMPT_QUIZ
import re

quiz_bp = Blueprint("quiz", __name__)

def parse_quiz_batch(text: str) -> list:
    """Parse multiple quiz questions from AI response"""
    questions = []
    
    # Split by question blocks (Q1:, Q2: or Q: patterns)
    blocks = re.split(r'\n(?=Q\d*[\:\.])', text.strip())
    
    for block in blocks:
        if not block.strip():
            continue
        try:
            lines = [l.strip() for l in block.strip().split('\n') if l.strip()]
            question = ""
            options  = {}
            answer   = ""
            explanation = ""

            for line in lines:
                # Match Q: or Q1: or Q1.
                if re.match(r'^Q\d*[\:\.]', line):
                    question = re.sub(r'^Q\d*[\:\.\s]+', '', line).strip()
                elif re.match(r'^A[\)\.]', line):
                    options["A"] = re.sub(r'^A[\)\.\s]+', '', line).strip()
                elif re.match(r'^B[\)\.]', line):
                    options["B"] = re.sub(r'^B[\)\.\s]+', '', line).strip()
                elif re.match(r'^C[\)\.]', line):
                    options["C"] = re.sub(r'^C[\)\.\s]+', '', line).strip()
                elif re.match(r'^D[\)\.]', line):
                    options["D"] = re.sub(r'^D[\)\.\s]+', '', line).strip()
                elif line.lower().startswith("answer:"):
                    answer = line.split(":", 1)[1].strip()[0].upper()
                elif line.lower().startswith("explanation:"):
                    explanation = line.split(":", 1)[1].strip()

            if question and len(options) == 4 and answer:
                questions.append({
                    "question":    question,
                    "options":     options,
                    "answer":      answer,
                    "explanation": explanation
                })
        except:
            continue

    return questions


@quiz_bp.route("/quiz", methods=["POST"])
def get_quiz():
    data  = request.get_json()
    topic = data.get("message", "Indian cyber laws").strip()

    prompt = f"""
Generate exactly 5 different multiple choice questions about: {topic}
Cover different topics: IT Act sections, IPC cyber sections, 
cybercrime types, famous Indian cases, digital rights.

Use EXACTLY this format for each question:

Q1: <question>
A) <option>
B) <option>
C) <option>
D) <option>
Answer: <A/B/C/D>
Explanation: <brief explanation with law section>

Q2: <question>
A) <option>
B) <option>
C) <option>
D) <option>
Answer: <A/B/C/D>
Explanation: <brief explanation with law section>

Q3: <question>
A) <option>
B) <option>
C) <option>
D) <option>
Answer: <A/B/C/D>
Explanation: <brief explanation with law section>

Q4: <question>
A) <option>
B) <option>
C) <option>
D) <option>
Answer: <A/B/C/D>
Explanation: <brief explanation with law section>

Q5: <question>
A) <option>
B) <option>
C) <option>
D) <option>
Answer: <A/B/C/D>
Explanation: <brief explanation with law section>

Make all 5 questions different. Do not repeat topics.
"""

    response = ask_openai(SYSTEM_PROMPT_QUIZ, prompt)
    questions = parse_quiz_batch(response)

    return jsonify({
        "intent":    "quiz",
        "questions": questions,
        "total":     len(questions),
        "raw":       response
    })
