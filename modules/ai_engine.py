import os
from PIL import Image
import streamlit as st

from config import GEMINI_MODEL, ISSUE_CATEGORIES


def get_api_key():
    try:
        key = st.secrets.get("GEMINI_API_KEY")
        if key:
            return str(key).strip()
    except Exception:
        pass
    key = os.getenv("GEMINI_API_KEY")
    return str(key).strip() if key else None


def ai_status():
    return "AI MODE" if get_api_key() else "DEMO MODE"


def _client():
    key = get_api_key()
    if not key:
        return None
    try:
        from google import genai
        return genai.Client(api_key=key)
    except Exception:
        return None


def generate_text(prompt):
    client = _client()
    if client is None:
        return None
    try:
        response = client.models.generate_content(model=GEMINI_MODEL, contents=prompt)
        return (response.text or "").strip() or None
    except Exception:
        return None


def answer_civic_question(question, history=None):
    prompt = (
        "You are a friendly civic etiquette assistant for CIVORA. Answer accurately and briefly. "
        "Distinguish general etiquette from legally enforceable rules. Do not invent laws, penalties, "
        "or official policies. Say that local rules need verification by the relevant authority. "
        "Answer in the same language as the question and include practical examples.\n\n"
        f"Question: {question}"
    )
    answer = generate_text(prompt)
    if answer:
        return answer
    q = question.lower()
    if "priority" in q or "प्राथमिकता" in q:
        return (
            "Priority seating is generally reserved for people who need it most, such as older adults, "
            "pregnant people, people with disabilities, and those travelling with infants or visible mobility needs. "
            "It is considerate to offer the seat and follow any signs. Exact rules vary by service and should be "
            "verified with the transport operator."
        )
    if "filming" in q or "reel" in q:
        return (
            "Avoid filming or live-streaming in a way that disturbs passengers, blocks pathways, or captures others "
            "without consent. Operator notices and local rules control specific restrictions. Ask permission before "
            "filming others and stop immediately if it creates concern."
        )
    if "eating" in q or "food" in q:
        return (
            "Many transport systems and public venues prohibit eating or drinking. Follow posted signs and operator "
            "instructions. If it is unclear, ask staff or check the official site before eating."
        )
    if "door" in q or "blocking" in q:
        return (
            "Keep entrances and exits clear so passengers can alight safely and people using mobility aids or "
            "practical assistance can pass. Stand aside, let passengers exit first, then board."
        )
    return (
        "Practise calm, considerate behaviour: follow posted rules, keep shared spaces clear, avoid disturbing "
        "others, and offer help when appropriate. General etiquette is different from legally enforceable rules; "
        "check the relevant authority or official notice for specific local regulations."
    )


def categorise_report(description):
    prompt = (
        "Return only the best matching category from this exact list: "
        f"{', '.join(ISSUE_CATEGORIES)}. "
        "This is a neutral observation, not an accusation. Description: " + description
    )
    result = generate_text(prompt)
    if result:
        match = next((category for category in ISSUE_CATEGORIES if category.lower() in result.lower()), None)
        if match:
            return match
    text = description.lower()
    mapping = {
        "film": "Disruptive Filming", "reel": "Disruptive Filming",
        "eat": "Eating Where Prohibited", "food": "Eating Where Prohibited",
        "seat": "Priority Seating Concern", "priority": "Priority Seating Concern",
        "litter": "Littering", "trash": "Littering", "garbage": "Littering",
        "queue": "Queue Violations", "line": "Queue Violations",
        "door": "Blocking Entrances or Doors", "entrance": "Blocking Entrances or Doors",
        "noise": "Public Disturbance", "disturb": "Public Disturbance",
        "wheelchair": "Accessibility Concern", "accessible": "Accessibility Concern",
        "ramp": "Accessibility Concern",
    }
    for word, category in mapping.items():
        if word in text:
            return category
    return "Other"


def summarise_and_suggest(description):
    prompt = (
        "Summarise this civic observation neutrally in one sentence, then provide one practical awareness "
        "suggestion. Do not identify or accuse any person. Format: Summary: ... Awareness: ...\n\n" + description
    )
    result = generate_text(prompt)
    if result:
        return result
    return (
        "Summary: A public-space concern was observed. "
        "Awareness: Share the location and context clearly; avoid personal details or accusations."
    )


def scan_image(image, language="English"):
    client = _client()
    if client:
        try:
            response = client.models.generate_content(
                model=GEMINI_MODEL,
                contents=[
                    (
                        "Read visible text in this photograph. Then extract restrictions, explain the sign in "
                        f"simple {language}, and add a brief safety disclaimer. Clearly label detected text versus "
                        "possible meaning. Do not claim the text is an independently verified official rule.\n"
                        "Format sections: DETECTED TEXT, SIMPLE EXPLANATION, IMPORTANT RESTRICTIONS, "
                        "VERIFICATION NEEDED."
                    ),
                    image,
                ],
            )
            if response.text:
                return response.text.strip()
        except Exception:
            pass
    return (
        "DETECTED TEXT\nA clear photograph is required to extract text.\n\n"
        "SIMPLE EXPLANATION\nThe image could not be read in demo mode. Review the sign directly for instructions.\n\n"
        "IMPORTANT RESTRICTIONS\nNo restriction can be confirmed without a visible, legible sign.\n\n"
        "VERIFICATION NEEDED\nAsk the relevant venue or transport authority for an official copy."
    )


def generate_insights(stats):
    prompt = (
        "Using only this aggregated, non-identifying application data, write 3 short civic insights "
        "and one recommendation. Do not present them as real-world statistics.\n" + str(stats)
    )
    result = generate_text(prompt)
    if result:
        return result
    return (
        "1. Reports are concentrated in a few categories, showing where education may help most.\n"
        "2. Resolution status shows progress toward follow-up.\n"
        "3. Recent submissions provide learning opportunities rather than proof of individual conduct.\n"
        "Recommendation: Prioritise clear, respectful public guidance."
    )
