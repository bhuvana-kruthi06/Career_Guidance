"""Small stdin/stdout adapter for VADER; never logs user text."""
import json
import sys
import unicodedata

from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer


def main() -> int:
    try:
        payload = json.load(sys.stdin)
        text = str(payload.get("text", ""))[:3000]
        # VADER is English-focused. Avoid presenting scores for other scripts as valid.
        letters = [char for char in text if char.isalpha()]
        latin = sum("LATIN" in unicodedata.name(char, "") for char in letters)
        if not letters or latin / len(letters) < 0.7:
            json.dump({"available": False, "languageSupported": False, "label": "not_analyzed"}, sys.stdout)
            return 0
        scores = SentimentIntensityAnalyzer().polarity_scores(text)
        compound = float(scores["compound"])
        label = "positive" if compound >= 0.05 else "negative" if compound <= -0.05 else "neutral"
        json.dump({"available": True, "languageSupported": True, "model": "VADER", "label": label,
                   "compound": compound, "positive": scores["pos"], "neutral": scores["neu"],
                   "negative": scores["neg"]}, sys.stdout)
        return 0
    except Exception:
        # Keep stderr and API output free of the submitted answer and provider details.
        json.dump({"available": False, "languageSupported": False, "label": "not_analyzed"}, sys.stdout)
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
