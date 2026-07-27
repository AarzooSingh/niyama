from google import genai
import json
import os
from dotenv import load_dotenv

load_dotenv()
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

def read_circular(circular_text):
    """Takes circular text, returns a list of rules the AI found — each with a confidence score."""
    prompt = f"""You are reading a SEBI circular for stock brokers. For EACH rule, extract:
- clause (the exact clause number from the text, e.g. "17.4.i")
- who (who must follow it)
- what (short description of the obligation)
- how_often (Annual, Half-yearly, Quarterly, Monthly, Weekly, Daily, Continuous, or Unspecified)
- confidence (0 to 100: how sure you are this is correct)

IMPORTANT rules for confidence:
- If the text does NOT clearly state how often, set how_often to "Unspecified" and confidence below 60.
- If the obligation is vague or you had to guess, use a low confidence.
- Only use high confidence (85+) when the rule is clearly and explicitly stated.

Reply with ONLY a JSON list, no extra text. Example:
[
  {{"clause": "4.2", "who": "Stock brokers", "what": "Submit net-worth certificate", "how_often": "Annual", "confidence": 95}}
]

Circular:
{circular_text}"""

    response = client.models.generate_content(
        model="gemini-flash-latest",
        contents=prompt
    )

    text = response.text.replace("```json", "").replace("```", "").strip()
    rules = json.loads(text)

    # Safety net: if the AI was vague, force the confidence down (don't trust a high score on unclear rules)
    for r in rules:
        if "unspecified" in str(r.get("how_often", "")).lower():
            r["confidence"] = min(r.get("confidence", 50), 55)

    return rules


def needs_human_review(rule):
    """Decide if a human must check this rule before it goes live.
    True if the AI was unsure, or couldn't work out how often the rule applies."""
    if rule.get("confidence", 0) < 85:
        return True
    if "unspecified" in str(rule.get("how_often", "")).lower():
        return True
    return False


# ---- test it ----
if __name__ == "__main__":
    sample = """
4.2 Stock brokers shall submit a net-worth certificate to the stock exchange on an annual basis.
9.2 Adequate arrangements shall be made for the safekeeping of client securities.
7.4 Brokers shall report client complaints to the exchange on a monthly basis.
"""
    rules = read_circular(sample)
    print(f"Found {len(rules)} rules:\n")
    for r in rules:
        flag = "  ⚠️  NEEDS HUMAN REVIEW" if needs_human_review(r) else "  ✓ clear"
        print(f"Clause {r['clause']}: {r['what']} — {r['how_often']} (AI {r['confidence']}% sure){flag}")