# ES2002 AMI meeting data

Conversation exported from Claude.ai. Started 2026-11-25 14:59 UTC, last message 2026-11-25 15:46 UTC.

Tool calls are shown as one-line notes; tool outputs and Claude's internal reasoning are omitted. Text is verbatim.

---

### **Tanwir** · 2026-11-25 14:59

*[image attached]*

First I'm downloading the data, the ES2002a-d. So if i'm correct these are 4 different 1 hour meetings for a team? what media streams do i select, what does each one mean?

---

### **Claude** · 2026-11-25 15:00

*[Claude used tool `Projects`: project_read AI_Aero_Technical_Exercise.docx]*

Yes, mostly. ES2002a–d are four meetings held by the same four-person team on the same day. The AMI scenario has the team role-play designing a new TV remote control. Each person has a role: project manager, industrial designer, user-interface designer and marketing. The four meetings follow the design process in order:

- **a**: kickoff. It's shorter than the others and has an icebreaker.
- **b**: functional design.
- **c**: conceptual design.
- **d**: detailed design and the final decision.

"1-hour" is a rough figure, so check the real lengths yourself once you have the audio. That's an early "look at the data" point for your write-up.

## What each stream is

**Video**
- **Low-size DivX AVI**: low-resolution video from the room cameras. These are the corner and overhead views mentioned in the brief.
- **RealMedia videos / SMIL / RealMedia audio mix**: older formats for streaming playback. You can skip all three.

**Audio**
- **Headset mix**: every person's headset microphone mixed into one WAV file. This is the file the brief names for Task 1 (`Mix-Headset.wav`).
- **Lapel mix**: the same idea using clip-on mics. It sounds a bit more distant and adds little next to the headset mix.
- **Individual headsets**: four WAV files, one per person. Each mostly holds one speaker, so speaker labels come almost for free. Quieter speakers still bleed into each other's mics.
- **Microphone array**: 16 channels from two microphone arrays on the table. This is the far-field "realistic room" audio. It's large and harder to work with.

**Other**
- **Slides**: captures of the projected screen, which you need for Task 2. Watch out: the brief says the `slides/` folder is empty and the useful images are in `slidesBackUp/` on the file mirror. Check what this checkbox actually gives you, and if it doesn't include the backup images, get them from the mirror.
- **Shared Docs**: the team's presentations, documents and minutes. Useful as a "ground truth" to compare against your slide OCR.
- **Pen files**: strokes from the digital pens people wrote with.
- **Whiteboard files**: what was drawn on the electronic whiteboard. People also point at this, so phrases like "that one up there" may refer to it rather than the slides.

## What I'd tick

| Stream | Why |
|---|---|
| **Headset mix** | Required for Task 1. |
| **Slides** (and confirm you have `slidesBackUp/`) | Required for Task 2. |
| **Whiteboard, Pen files, Shared Docs** | All small. The whiteboard matters for Task 3 because it's a second thing people can be pointing at besides the slides. |
| **Low-size video** | Optional, but I'd get it. When you hand-label "this" and "that" in Task 3, seeing who is pointing at what will often settle cases the audio can't. You also need it for the optional slide-change detector. It's about 400 MB per meeting, so you could get just one meeting to start. |

The choice I'd leave to you is **individual headsets**. With the mix file, speaker labelling (diarisation) is a real problem you have to solve and measure. With the per-person tracks, it's mostly solved for you. You could download both and use the individual tracks as a comparison ("how much does diarisation cost us?"). Just know which one you're treating as the main pipeline and why. You'll probably get asked about it at interview.

Skip the RealMedia files, SMIL and lapel mix. Skip the microphone array too, unless you want to argue that real F1 meeting rooms won't have headsets and test on far-field audio.

One more thing: the **reference transcripts** aren't on this page. They're the separate "AMI manual annotations v1.6.2" zip on the download page, and the word timings are in its `words/` folder. You'll need it to calculate WER for Task 1.

---

### **Tanwir** · 2026-11-25 15:37

create a table of the media streams, and data that we will use for task 1

---

### **Claude** · 2026-11-25 15:37

Here's what Task 1 needs, and what you can leave for later tasks.

## Task 1: data to download

| Data | Source | Files (per meeting, ES2002a–d) | What it's used for in Task 1 | Status |
|---|---|---|---|---|
| **Headset mix** | Download page form / file mirror `audio/` | `ES2002a.Mix-Headset.wav` | The main input. Your speech recognition (ASR) and speaker-labelling (diarisation) pipeline runs on this file. | **Required** |
| **Reference word transcripts** | "AMI manual annotations v1.6.2" zip → `words/` | `ES2002a.A.words.xml` … `ES2002a.D.words.xml` (one per speaker) | The ground truth for word error rate (WER). Each word has start and end times and a speaker. | **Required** |
| **Reference segments** | Same zip → `segments/` | `ES2002a.A.segments.xml` … `.D` | The reference speaker turns: who spoke from when to when. You'd build your diarisation reference from these. | **Required** if you report a diarisation score |
| **Meeting/speaker metadata** | Same zip → `corpusResources/meetings.xml` (and `participants.xml`) | One file for the whole corpus | Links speaker letters A–D to participants, roles and headset channels. | **Required** (it's small) |
| **Individual headsets** | Download page form / file mirror `audio/` | `ES2002a.Headset-0.wav` … `Headset-3.wav` | Optional comparison: run ASR on each person's own track to see how much the mix and the diarisation step cost you. | **Optional** (your decision) |

## Not needed for Task 1

| Data | Needed for |
|---|---|
| Slides (`slidesBackUp/`) | Task 2 |
| Low-size video | Task 2 (optional slide-change detector), Task 3 (checking what people point at while you label) |
| Whiteboard, pen files, shared docs | Tasks 2 and 3 |
| Lapel mix, mic array, RealMedia, SMIL | Not used |

## Things to watch in the reference data

These will affect your WER numbers, so they're worth deciding on deliberately and writing up:

- **The reference is split into four files, one per speaker.** To compare it with your single transcript, you have to merge the four `words.xml` files and sort them by start time.
- **The word files contain more than words.** There are tags for non-speech events such as `<vocalsound>`, `<disfmarker>` and `<pause>`, plus punctuation entries. You have to decide what to strip and how to normalise the text (case, numbers, hesitations like "um" and "uh") before scoring. Apply the same rules to the reference and your output.
- **Check that speaker letters match audio channels before relying on it.** Look in `meetings.xml` rather than assuming A = Headset-0.
- **Overlapping speech.** When two people talk at once, one mixed track and one merged reference can disagree about word order. This is a known source of extra WER, and a good thing to measure rather than just put up with.

Want me to save this to the project as a Task 1 data checklist?

---

### **Tanwir** · 2026-11-25 15:42

where do ithe AMI manual annotation zip

---

### **Claude** · 2026-11-25 15:42

*[Claude used tool `WebFetch`: https://groups.inf.ed.ac.uk/ami/download/]*

It's on the same download page you're on, in the section at the top called **"Annotations, including transcription"**, above the meeting selection form. Look for the first link, **AMI manual annotations v1.6.2**. The direct link is:

https://groups.inf.ed.ac.uk/ami/AMICorpusAnnotations/ami_public_manual_1.6.2.zip

The file is 22MB (dated 10-Apr-2017). It covers every meeting in the corpus, so after you unzip it, take only the `ES2002*` files from `words/` and `segments/`, plus `corpusResources/meetings.xml`.

---

### **Tanwir** · 2026-11-25 15:46

*[attached: excerpt_from_previous_claude_message.txt]*

what actually is a diarisation score

*[attached: excerpt_from_previous_claude_message.txt]*

---

### **Claude** · 2026-11-25 15:46

A diarisation score measures how well your pipeline answered **"who spoke when"**. It ignores *what* was said; that part is word error rate's job. The standard measure is **Diarisation Error Rate (DER)**.

## How DER works

Line up your speaker timeline against the reference timeline and check each moment of the meeting. Every second of error falls into one of three types:

| Error type | What happened | Example |
|---|---|---|
| **Missed speech** | Someone was talking, but your system said nobody was | You dropped a quiet "yeah" |
| **False alarm** | Your system said someone was talking, but nobody was | A cough or chair scrape counted as speech |
| **Speaker confusion** | Speech was detected, but given to the wrong person | You labelled 2 seconds of Speaker B as Speaker A |

DER = (missed + false alarm + confusion) ÷ total reference speech time

So a DER of 15% means 15% of the speech time was wrong in one of those three ways. Lower is better, and 0% is perfect.

## The part people trip on: the labels are anonymous

Your diariser doesn't know who anyone is. It outputs labels like `SPEAKER_00`, `SPEAKER_01`, while the reference uses A, B, C, D. Before scoring, the tool finds the **best one-to-one match** between your labels and the reference speakers. For example, it might decide SPEAKER_00 = C because that pairing gives the fewest errors. Only then does it count confusion. If your system finds 5 speakers when there are 4, the extra one can't be matched, so all of its time counts as error.

## Choices that change the number (report them)

- **Collar**: a small tolerance, often 0.25 s, around each speaker change, where errors aren't counted. Human reference boundaries aren't exact to the millisecond either. A collar makes DER look better, so say whether you used one.
- **Overlap**: whether you score the moments when two people talk at once. AMI meetings have plenty of overlap, and it's where most systems struggle. Leaving it out lowers DER noticeably.
- **Reference source**: you build the reference timeline yourself from the `segments/` files (or word timings). How you do that is a decision too.

Two DER numbers are only comparable if they used the same settings, so it's normal to report something like "DER 22% (collar 0.25 s, overlap included)".

## Tools

You don't need to write this yourself. `pyannote.metrics` (Python) calculates DER, along with each of the three parts separately. Reporting the parts is more useful than the total, because it tells you *why* you're wrong. Mostly missed speech suggests a voice-activity detection problem; mostly confusion suggests a speaker-clustering problem. The usual file format for timelines is **RTTM**: one line per speech segment, giving the speaker, start time and duration.
