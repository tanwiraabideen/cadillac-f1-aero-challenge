# Capturing Engineering Context in Meetings

Technical exercise for the Cadillac F1 industrial placement. **Tanwir Aabideen**

The pipeline transcribes four AMI meetings with speaker labels (Task 1), links every spoken row to what was on the projector screen (Task 2), and tests how often "this" or "that" refers to whatever was on screen (Task 3). The Task 4 design and full results are in the write-up (`Tanwir_Aabideen_writeup.pdf`).

| Task | What it does | Main outputs |
|---|---|---|
| **1** Baseline transcript | ElevenLabs Scribe transcription + diarisation, scored against the AMI reference (WER, DER) | `task1/outputs/transcripts/`, `task1/outputs/results.md` |
| **2** What was on screen | Slide-capture timeline: trust checks, OCR, joined to the transcript | `task2/outputs/ES2002x_timeline.csv`, `task2/outputs/ES2002x_transcript_with_screen.csv` |
| **3** Resolving "this" / "that" | Detection rule, hand-labelled sample, baseline and one improvement | `task3/labels.csv`, `task3/outputs/*_results.csv` |
| **4** What tools should record | Event schema (design only, no code) | In the write-up, Section 6 |

---

## 1. Setup

Tested with Python 3.12 on macOS.

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
brew install tesseract sox      # OCR (Task 2) and audio playback for labelling (Task 3)
```

**ElevenLabs API key** (only needed to re-transcribe; the saved responses are in the repo):

```bash
export ELEVENLABS_API_KEY=...   # never commit this
```

## 2. Data

The data is **not** in the repo (see `.gitignore`). Download these files for meetings **ES2002a, ES2002b, ES2002c and ES2002d** and place them like this:

```
data/
├── ami_public_manual_1/words/ES2002a.A.words.xml ...   # "AMI manual annotations v1.6.2" zip, words/ folder
└── amicorpus/
    └── ES2002a/
        ├── audio/ES2002a.Mix-Headset.wav               # AMI mirror: <meeting>/audio/
        └── slidesBackUp/808.31__911.94.jpg ...         # AMI mirror: <meeting>/slidesBackUp/
```

- Annotations: https://groups.inf.ed.ac.uk/ami/download/
- Audio and slides: https://groups.inf.ed.ac.uk/ami/AMICorpusMirror/amicorpus/

From inside `data/amicorpus/`, the audio and slides can be fetched with:

```bash
for m in ES2002a ES2002b ES2002c ES2002d; do
  wget -r -np -nH --cut-dirs=3 -R "index.html*" --tries=5 --waitretry=30 --retry-on-http-error=503 \
    https://groups.inf.ed.ac.uk/ami/AMICorpusMirror/amicorpus/$m/audio/ \
    https://groups.inf.ed.ac.uk/ami/AMICorpusMirror/amicorpus/$m/slidesBackUp/
done
```

The AMI server sometimes returns HTTP 503; the retry options handle that.

All paths and settings are in `task1/config.py`. Every script works out paths from there, so **run commands from the repo root**.

## 3. How to run

### Task 1: baseline transcript

```bash
python -m pytest task1/tests -q                     # check the scoring code on toy data
python task1/run_task1.py --no-transcribe           # score the saved ElevenLabs responses (free, no API key)
python task1/run_task1.py                           # re-transcribe with ElevenLabs (8 API calls) and score
python task1/analyse_gaps.py                        # pause analysis used to choose the gap settings
```

### Task 2: screen timeline

Run in this order. Each step uses the previous one's output.

```bash
python task2/inspect_slides.py      # 1. how far can the file-name timeline be trusted?
python task2/build_timeline.py      # 2. merge repeats, fill gaps, clean timeline
python task2/ocr_slides.py          # 3. OCR every distinct capture
python task2/join_transcript.py     # 4. attach what was on screen to every transcript row
```

### Task 3: resolving "this" and "that"

```bash
python task3/detect_deixis.py       # 1. detection rule -> task3/outputs/candidates.csv
python task3/make_label_sheet.py    # 2. draw the 50-row sample -> task3/labels.csv (won't overwrite)
python task3/label_helper.py        # 3. hand-labelling helper (plays audio, opens the capture)
python task3/evaluate.py            # 4. baseline + trivial "always not on screen" rule
python task3/improve.py             # 5. the "screen gate" improvement
python task3/relabel.py compare     #    self-consistency check (relabel.csv vs labels.csv)
```

`labels.csv` is already complete, so steps 2–3 are only needed to redo the labelling. Steps 4–5 reproduce the results in the write-up.

## 4. Hand-made files

These were written by hand, not generated. The scripts read them, but never overwrite them.

| File | What it is |
|---|---|
| `task2/slide_notes.csv` | My descriptions of captures that OCR can't read: pictures, diagrams, spreadsheet, email, blank screen, plus `same_as` links between captures of the same content |
| `task3/labels.csv` | The 50 hand-labelled examples (category, referent, target capture, confidence, what would have settled it) |
| `task3/relabel.csv` | A blind re-label of 10 examples, a day later, for the self-consistency check |

`task3/outputs/precision_check.csv` holds the 60-row check of the detection rule. Claude proposed a first-pass mark for each row and I reviewed them. It measures the detection rule only; it is not part of the hand labels.

## 5. Repository layout

```
task1/   config.py (all settings), ami_reference.py, elevenlabs_client.py, normalise.py,
         scoring.py, run_task1.py, analyse_gaps.py, tests/
         outputs/raw/          saved ElevenLabs responses (re-score without an API key)
         outputs/transcripts/  timestamped, speaker-labelled transcripts (deliverable)
         outputs/errors/       most common substitutions / deletions / insertions
         outputs/results.md    results table
task2/   inspect_slides.py, build_timeline.py, ocr_slides.py, join_transcript.py, slide_notes.csv
         outputs/              timelines, timeline plots, OCR, transcript joined to the screen
task3/   detect_deixis.py, make_label_sheet.py, label_helper.py, evaluate.py, improve.py,
         relabel.py, labels.csv, relabel.csv
         outputs/              candidates, precision check, per-example results
```

## 6. AI use, data and licences

- I used Claude (Anthropic) as an assistant for explanations and code drafts. Design decisions and all Task 3 hand labels are my own. The session logs are submitted with this work.
- **Data:** AMI Meeting Corpus (Carletta et al., 2005), CC BY 4.0. Only ES2002a–d were used.
- **Tools:** ElevenLabs Scribe, jiwer, pyannote.metrics, Tesseract OCR, SoX.
- **Session** logs: ai_logs/
