import re

INTENT_PATTERNS = {
    "fir": [
        r"fir", r"complaint", r"draft", r"file a case", r"report a crime",
        r"register case", r"police complaint", r"write complaint"
    ],
    "risk": [
        r"risk", r"how dangerous", r"is it safe", r"penalty", r"punishment",
        r"what happens if", r"consequence", r"liable", r"jail", r"fine"
    ],
    "quiz": [
        r"quiz", r"test me", r"question", r"ask me", r"practice",
        r"mcq", r"trivia", r"challenge"
    ],
    "checklist": [
        r"checklist", r"evidence", r"preserve", r"screenshot", r"proof",
        r"document", r"what to save", r"steps to take"
    ],
    "search": [
        r"latest", r"recent", r"news", r"case law", r"judgment",
        r"2023", r"2024", r"current", r"update"
    ],
    "recommend": [
        r"recommend", r"article", r"video", r"resource", r"learn",
        r"read", r"watch", r"suggest"
    ]
}

def detect_intent(user_message: str) -> str:
    msg = user_message.lower()

    for intent, patterns in INTENT_PATTERNS.items():
        for pattern in patterns:
            if re.search(pattern, msg):
                return intent

    return "qa"  # default fallback