# Task 3: labelling scheme

Built from what the meetings actually contain: the precision check on 60 random hits, and the screen captures reviewed in Task 2. Each category lists real examples from the data.

## Categories: what a pointing phrase can refer to

### Visible: the phrase points at something people can see

| Category | Definition | Examples from the data |
|---|---|---|
| `screen_whole` | The capture on screen as a whole: a slide, window, document or picture. | "can we close **that**?" (a window, ES2002d_0114); "in **this** slide" |
| `screen_item` | One part of what is on screen: a bullet, number, item in a picture, box in a diagram, or region. | "**there**'s the band at the bottom" (a website on screen, ES2002c_0126); "the receiver **here**" (a box in A's diagram, ES2002b) |
| `physical_object` | A thing in the room that isn't on the screen: a prototype, remote, pen, notes, laptop. | "where did you find **this**? Just down here?" (ES2002a_0034); "from your thing **there**" (ES2002d_0042) |
| `whiteboard` | Something drawn or written on the whiteboard. | the animal-drawing exercise in ES2002a |
| `room_or_people` | The room itself, or the people in it. | "record who's **here**" (ES2002a_0004) |

### Not visible: the phrase points at something you can't see

| Category | Definition | Examples from the data |
|---|---|---|
| `spoken` | Something said, or an idea, plan or action from the conversation, with nothing visible to point at. | "build on **that**" (ES2002c_0102); "disagree with **that**" (ES2002c_0235); "haven't done **that** since" (ES2002d_0262) |
| `no_referent` | Grammar or an idiom: the word doesn't point at anything. | "the ones **that** should be…" (ES2002b_0060); "what you're doing **there**" (ES2002a_0075) |
| `unclear` | Still can't decide after listening and looking at the screen. | |

## What to record for each example

| Field | What to write |
|---|---|
| `category` | One of the eight above |
| `referent` | A few words on what it refers to, e.g. "number pad in the remotes picture" |
| `target_capture` | If the referent is on a capture: that capture's `slide_id`. It can differ from the one on screen at the time, e.g. "the one we saw before". |
| `shown_not_captured` | `yes` if the referent was on screen but no capture exists (like ES2002b 1422–1648 s), otherwise `no` |
| `confidence` | `high`: the audio and screen make it clear. `medium`: most likely, but one other reading is plausible. `low`: a best guess. |
| `notes` | The alternative reading if you weren't sure, or anything odd |

## How to label each example

1. Read the context, then **listen to about 10 s of audio** either side of the word.
2. **Look at the capture on screen** at that time (its file is in the candidate row).
3. Choose the category the speaker **most likely meant at that moment**.
4. If two readings are possible, choose the more likely one, lower the confidence, and put the other in `notes`. Use `unclear` only when neither reading is more likely.
5. If something is both on screen and in the room (e.g. a picture of a remote, and a real remote), decide from the evidence: words like "on the screen", or someone holding something. Note the call you made.
6. **Label a phrase once.** "**this** one **here**" is one example: label the first word.

## Handling ambiguity

- An example labelled `unclear` or `low` stays in the results; it isn't dropped. The results are reported both with and without low-confidence labels.
- If a new kind of referent turns up that doesn't fit any category, add a category **only during the first 10 labels**. Record the change and re-check the earlier labels. After that, the scheme is fixed.
- **Self-consistency:** a day later, re-label 10 random examples without looking at the first labels. Report how often the category matches.
