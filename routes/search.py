from flask import Blueprint, request, jsonify
from utils.openai_client import ask_openai
from utils.prompts import SYSTEM_PROMPT_QA
import requests
from bs4 import BeautifulSoup
import urllib.parse

search_bp = Blueprint("search", __name__)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/120.0.0.0 Safari/537.36"
}

def scrape_google(query: str, num_results: int = 5) -> list:
    """Scrape Google search results"""
    results = []
    try:
        encoded = urllib.parse.quote(query)
        url = f"https://www.google.com/search?q={encoded}&num={num_results}"
        res = requests.get(url, headers=HEADERS, timeout=8)
        soup = BeautifulSoup(res.text, "html.parser")

        for g in soup.find_all('div', class_='BNeawe'):
            text = g.get_text()
            if len(text) > 50:
                results.append(text)
            if len(results) >= 5:
                break
    except Exception as e:
        results.append(f"Search error: {str(e)}")
    return results

def scrape_livelaw(query: str) -> list:
    """Scrape LiveLaw for Indian case law"""
    results = []
    try:
        encoded = urllib.parse.quote(query)
        url = f"https://www.livelaw.in/?s={encoded}"
        res = requests.get(url, headers=HEADERS, timeout=8)
        soup = BeautifulSoup(res.text, "html.parser")

        for article in soup.find_all('h2', class_='entry-title')[:5]:
            text = article.get_text(strip=True)
            if text:
                results.append(text)
    except Exception as e:
        results.append(f"LiveLaw error: {str(e)}")
    return results

def scrape_indiacode(query: str) -> list:
    """Scrape India Code for legal sections"""
    results = []
    try:
        encoded = urllib.parse.quote(query)
        url = f"https://indiankanoon.org/search/?formInput={encoded}"
        res = requests.get(url, headers=HEADERS, timeout=8)
        soup = BeautifulSoup(res.text, "html.parser")

        for doc in soup.find_all('div', class_='result_title')[:5]:
            text = doc.get_text(strip=True)
            if text:
                results.append(text)
    except Exception as e:
        results.append(f"India Kanoon error: {str(e)}")
    return results

@search_bp.route("/search", methods=["POST"])
def search():
    data = request.get_json()
    query = data.get("message", "").strip()

    if not query:
        return jsonify({"error": "Search query required"}), 400

    # Enhance query for Indian cyber law context
    enhanced_query = f"India cyber law {query} IT Act"

    # Scrape multiple sources
    google_results  = scrape_google(enhanced_query)
    livelaw_results = scrape_livelaw(query)
    kanoon_results  = scrape_indiacode(query)

    # Combine all results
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

    # Ask AI to summarize
    summary_prompt = f"""
    The user asked: "{query}"

    Here is raw web data about this topic:
    {context}

    Based on this data and your knowledge of Indian cyber law:
    1. Summarize the most relevant information
    2. Mention any recent cases or judgments if found
    3. Cite relevant IT Act / IPC sections
    4. Keep response concise and useful

    If web data is limited, use your training knowledge about Indian cyber law.
    """

    summary = ask_openai(SYSTEM_PROMPT_QA, summary_prompt)

    return jsonify({
        "intent": "search",
        "query": query,
        "sources": {
            "google": google_results[:3],
            "livelaw": livelaw_results[:3],
            "kanoon": kanoon_results[:3]
        },
        "summary": summary
    })