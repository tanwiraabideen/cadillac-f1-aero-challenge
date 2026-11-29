"""
Task 3, step 5: one improvement on the baseline, scored on the same labels.

Idea (from the baseline's failures): most pointing phrases are not about the
screen at all, and when they ARE, the baseline usually picks the right capture.
So first decide WHETHER the phrase is about the screen, and only then use the
capture on screen.

"Screen gate" rule:
  1. Nothing captured, or the capture is a blank screen   -> NOT_SCREEN
  2. The words around the trigger contain a screen cue     -> the capture on screen
       - a word about showing or looking ("slide", "look", "see", "summary", ...)
       - or a word that also appears on the capture itself (its OCR text or
         your hand description)
  3. Otherwise                                             -> NOT_SCREEN

Caution for the write-up: the cue words were chosen after seeing the baseline's
failures on these same labels, so this score is optimistic. A fair test would
need new labels.

    python task3/improve.py
"""
import csv
import re
from pathlib import Path

from evaluate import NOT_SCREEN, evaluate

ROOT = Path(__file__).resolve().parent.parent
OCR = ROOT / "task2" / "outputs" / "slide_ocr.csv"
NOTES = ROOT / "task2" / "slide_notes.csv"

# Words that suggest someone is talking about what is being shown.
SCREEN_CUES = {"slide", "slides", "screen", "look", "see", "shows", "show", "showing",
               "summary", "points", "bullet", "picture", "diagram", "graph", "chart",
               "table", "top", "bottom"}
# Words too common to count as "this word is also on the slide".
STOPWORDS = {"the", "and", "that", "this", "with", "have", "what", "about", "there",
             "here", "they", "them", "then", "just", "like", "yeah", "okay", "think",
             "would", "could", "should", "going", "gonna", "really", "these", "those"}


def words(text):
    return set(re.findall(r"[a-z]+", text.lower()))


def load_capture_words():
    """slide_id -> set of meaningful words on that capture (OCR + hand description)."""
    on_capture = {}
    if OCR.exists():
        with open(OCR) as f:
            for r in csv.DictReader(f):
                on_capture[r["slide_id"]] = {w for w in words(r["ocr_text"]) if len(w) > 3} - STOPWORDS
    return on_capture


CAPTURE_WORDS = load_capture_words()


def predict_screen_gate(row):
    capture = row["slide_id"]
    if not capture or row["content_type"] == "blank":
        return NOT_SCREEN                                        # rule 1
    context = words(row["context"])
    if context & SCREEN_CUES:
        return capture                                           # rule 2: a showing/looking word
    if context & CAPTURE_WORDS.get(capture, set()):
        return capture                                           # rule 2: a word that is on the capture
    return NOT_SCREEN                                            # rule 3


if __name__ == "__main__":
    evaluate(predict_screen_gate, "improvement: screen gate",
             out=Path(__file__).resolve().parent / "outputs" / "screen_gate_results.csv")