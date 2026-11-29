# AMI corpus download script

Conversation exported from Claude.ai. Started 2026-11-25 15:50 UTC, last message 2026-11-25 17:15 UTC.

Tool calls are shown as one-line notes; tool outputs and Claude's internal reasoning are omitted. Text is verbatim.

---

### **Tanwir** · 2026-11-25 15:50

For the data, I have an option to download via shell script, batch script or manifest file. Whats the easiest way to get this data into my repo

---

### **Claude** · 2026-11-25 15:51

*[Claude used tool `Projects`: project_search]*

I'd use the **shell script**, with one change: keep the data out of your Git history and commit only the script.

**What the three options are.** They all download the same files and differ only in how:
- **Shell script (.sh):** a list of `wget` commands. It runs on macOS, Linux, or Git Bash/WSL on Windows. You run `bash amiBuild-xxxx.sh` and it fetches everything into a folder tree like `amicorpus/ES2002a/audio/...`.
- **Batch script (.bat):** the same idea for plain Windows Command Prompt. Only pick this if you're on Windows without Git Bash or WSL.
- **Manifest:** a plain list of URLs, with no download logic. You'd feed it to something like `wget -i manifest.txt` or write your own downloader. That's more flexible but more work.

**Why not commit the data itself.** The brief says not to send large data files and to tell them which files you used. The audio alone is about 40–80 MB per meeting, which is a poor fit for Git. A reviewer can rebuild your setup from a small, checked-in script, and that counts towards the "reproducible code" criterion they assess.

**A layout that works:**
```
your-repo/
  scripts/download_ami.sh   ← the generated script, committed
  data/                     ← gitignored; the script downloads into here
  .gitignore                ← contains: data/
  README.md                 ← "run scripts/download_ami.sh first"
```

When you generate the script on the AMI download page, select only ES2002a–d and the **Mix-Headset** audio stream. The slides (`slidesBackUp/`) and video come from the file mirror, not that page. You might need to add those `wget` lines to the script yourself, or download them by hand and note the URLs in your README.

The transcripts are a separate download: the "AMI manual annotations v1.6.2" zip. Add a `wget` + `unzip` step for it to the same script, so one command gets everything.

**A choice for you:** whether to keep the generated script as it is or wrap it in a small script of your own that also handles the annotations zip and slides. Wrapping it is cleaner, and it's an easy thing to point to at interview as a reproducibility decision.

If you tell me your OS I can confirm the exact command to run it.

---

### **Tanwir** · 2026-11-25 15:56

im on mac, so do i just run the shell commands in terminal

---

### **Claude** · 2026-11-25 15:56

Yes, with one catch: macOS doesn't come with `wget`, which the AMI script uses. Fix that first.

**1. Install wget** (if you have Homebrew):
```bash
brew install wget
```
To check whether it's already there, run `which wget`. If it prints a path, skip this step.

If you don't have Homebrew, install it from brew.sh first. It's worth having for this project anyway (you'll probably want `ffmpeg` later for audio and video).

**2. Move the script into your repo and run it from there:**
```bash
cd path/to/your-repo
mkdir -p scripts data
mv ~/Downloads/amiBuild-*.sh scripts/download_ami.sh
cd data
bash ../scripts/download_ami.sh
```
Running it from inside `data/` matters. The script downloads into the folder you're in, so the files end up in `data/amicorpus/...` rather than scattered around your repo.

**3. Gitignore the data before your first commit:**
```bash
cd ..
echo "data/" >> .gitignore
```

**Two things that might trip you up:**
- **Permissions:** `bash script.sh` works without changing anything. If you want to run it as `./download_ami.sh` instead, you'd first need `chmod +x`.
- **Downloads failing partway:** the files come from a university server, so this can happen. You can usually just rerun the script. If you see duplicate files like `ES2002a.Mix-Headset.wav.1`, add `-c` (continue) to the `wget` lines so it resumes the file instead of downloading it again.

Once it's done, `ls data/amicorpus/ES2002a/audio` should show the Mix-Headset `.wav` file. If you paste me the first few lines of the script, I can check it's fetching what you expect before you run it.

---

### **Tanwir** · 2026-11-25 16:08

#!/bin/sh
wget    -P amicorpus/ES2002a/audio https://groups.inf.ed.ac.uk/ami/AMICorpusMirror//amicorpus/ES2002a/audio/ES2002a.Mix-Headset.wav
wget    -P amicorpus/ES2002b/audio https://groups.inf.ed.ac.uk/ami/AMICorpusMirror//amicorpus/ES2002b/audio/ES2002b.Mix-Headset.wav
wget    -P amicorpus/ES2002c/audio https://groups.inf.ed.ac.uk/ami/AMICorpusMirror//amicorpus/ES2002c/audio/ES2002c.Mix-Headset.wav
wget    -P amicorpus/ES2002d/audio https://groups.inf.ed.ac.uk/ami/AMICorpusMirror//amicorpus/ES2002d/audio/ES2002d.Mix-Headset.wav
wget https://groups.inf.ed.ac.uk/ami/download/temp/../CCBY4.0.txt


this is the script they gave

---

### **Claude** · 2026-11-25 16:08

That script is correct, but it only gets the **audio** (the four Mix-Headset files) plus the licence. You'll also need two things it doesn't fetch:

1. **The reference transcripts** (the annotations zip). Task 1 needs these to compute WER.
2. **The slide images** (`slidesBackUp/`), for Task 2.

**What each part of a line does:**
- `-P amicorpus/ES2002a/audio` is the folder to save into. wget creates it if needed.
- The URL is the file. The `//` in it is harmless.
- The last line downloads the CC BY 4.0 licence text. Keep it, because the brief asks you to respect and cite the licence.

**An extended version you could use:**
```bash
#!/bin/sh
set -e   # stop on the first error instead of carrying on silently

BASE=https://groups.inf.ed.ac.uk/ami/AMICorpusMirror/amicorpus

for m in ES2002a ES2002b ES2002c ES2002d; do
  # Audio: headset mix
  wget -c -P amicorpus/$m/audio $BASE/$m/audio/$m.Mix-Headset.wav

  # Slides: grab every .jpg in the slidesBackUp folder
  wget -c -r -np -nH --cut-dirs=3 -A jpg $BASE/$m/slidesBackUp/
done

# Reference transcripts + annotations (all meetings, ~22 MB)
wget -c https://groups.inf.ed.ac.uk/ami/AMICorpusAnnotations/ami_public_manual_1.6.2.zip
unzip -o ami_public_manual_1.6.2.zip -d annotations

# Licence
wget -c https://groups.inf.ed.ac.uk/ami/download/CCBY4.0.txt
```

**The new parts, so you can defend them at interview:**
- **The `for` loop** replaces four near-identical lines. If you switch to another meeting series, you only change one line.
- **`-c`** resumes a partial download instead of starting again.
- **The slides line** has extra flags because there's no single file to point at, only a folder listing. `-r -np` means "follow links, but never go up to the parent folder". `-A jpg` keeps only the images. `-nH --cut-dirs=3` removes the leading parts of the server path (the hostname and the `ami/AMICorpusMirror/amicorpus/` folders), so the slides land in `amicorpus/ES2002a/slidesBackUp/`, next to the audio.
- **`set -e`** makes the script stop at the first failure, so you notice it.

**One thing to check:** I wrote that annotations zip URL from memory, not from the download page. Before you run the script, find the "AMI manual annotations v1.6.2" link on the download page, copy its address, and replace mine if it's different.

After it runs, the word-level transcripts you need for WER will be in `annotations/words/`, named like `ES2002a.A.words.xml`. There's one file per speaker (A, B, C and D), which matters later when you compare against your diarisation.

---

### **Tanwir** · 2026-11-25 16:11

*[attached: excerpt_from_previous_claude_message.txt]*

where do i make this file, and what do i call it. Make it as simple as possible ideally

*[attached: excerpt_from_previous_claude_message.txt]*

---

### **Claude** · 2026-11-25 16:11

Call it `download_ami.sh` and put it in a `scripts` folder inside your repo. The quickest way to create it is from Terminal.

**1. Go to your repo and open a new file:**
```bash
cd path/to/your-repo
mkdir -p scripts
nano scripts/download_ami.sh
```

**2. Paste the script** with Cmd+V.

**3. Save and close nano:** press **Ctrl+O**, then **Enter** to save, then **Ctrl+X** to exit. That's Control, not Cmd.

**4. Run it from a `data` folder** so the downloads land there:
```bash
mkdir -p data
cd data
bash ../scripts/download_ami.sh
```

**5. Keep the data out of Git:**
```bash
cd ..
echo "data/" >> .gitignore
```

Don't make the file in TextEdit. By default it saves formatted text rather than plain text, and the script won't run.

Before step 4, check the annotations zip link on the AMI download page, as I mentioned last time. If it's different, run `nano scripts/download_ami.sh` again and edit that line.

---

### **Tanwir** · 2026-11-25 16:17

tanwiraabideen@Tanwirs-MacBook-Pro-2023 data % bash ./scripts/download_ami.sh
--2026-11-25 16:14:57--  https://groups.inf.ed.ac.uk/ami/AMICorpusMirror//amicorpus/ES2002a/audio/ES2002a.Mix-Headset.wav
Resolving groups.inf.ed.ac.uk (groups.inf.ed.ac.uk)... 129.215.202.26
Connecting to groups.inf.ed.ac.uk (groups.inf.ed.ac.uk)|129.215.202.26|:443... connected.
HTTP request sent, awaiting response... 503 Service Unavailable
2026-11-25 16:14:57 ERROR 503: Service Unavailable.

--2026-11-25 16:14:57--  https://groups.inf.ed.ac.uk/ami/AMICorpusMirror//amicorpus/ES2002b/audio/ES2002b.Mix-Headset.wav
Resolving groups.inf.ed.ac.uk (groups.inf.ed.ac.uk)... 129.215.202.26
Connecting to groups.inf.ed.ac.uk (groups.inf.ed.ac.uk)|129.215.202.26|:443... connected.
HTTP request sent, awaiting response... 503 Service Unavailable
2026-11-25 16:14:57 ERROR 503: Service Unavailable.

--2026-11-25 16:14:57--  https://groups.inf.ed.ac.uk/ami/AMICorpusMirror//amicorpus/ES2002c/audio/ES2002c.Mix-Headset.wav
Resolving groups.inf.ed.ac.uk (groups.inf.ed.ac.uk)... 129.215.202.26
Connecting to groups.inf.ed.ac.uk (groups.inf.ed.ac.uk)|129.215.202.26|:443... connected.
HTTP request sent, awaiting response... 503 Service Unavailable
2026-11-25 16:14:57 ERROR 503: Service Unavailable.

--2026-11-25 16:14:57--  https://groups.inf.ed.ac.uk/ami/AMICorpusMirror//amicorpus/ES2002d/audio/ES2002d.Mix-Headset.wav
Resolving groups.inf.ed.ac.uk (groups.inf.ed.ac.uk)... 129.215.202.26
Connecting to groups.inf.ed.ac.uk (groups.inf.ed.ac.uk)|129.215.202.26|:443... connected.
HTTP request sent, awaiting response... 503 Service Unavailable
2026-11-25 16:14:57 ERROR 503: Service Unavailable.

--2026-11-25 16:14:57--  https://groups.inf.ed.ac.uk/ami/download/CCBY4.0.txt
Resolving groups.inf.ed.ac.uk (groups.inf.ed.ac.uk)... 129.215.202.26
Connecting to groups.inf.ed.ac.uk (groups.inf.ed.ac.uk)|129.215.202.26|:443... connected.
HTTP request sent, awaiting response... 200 OK
Length: 17026 (17K) [text/plain]
Saving to: ‘CCBY4.0.txt’

CCBY4.0.txt             100%[===============================>]  16.63K  --.-KB/s    in 0.01s

---

### **Claude** · 2026-11-25 16:17

*[Claude used tool `WebFetch`: https://groups.inf.ed.ac.uk/ami/AMICorpusMirror/amicorpus/ES2002a/audio/]*

The mirror is up. I just loaded the `ES2002a/audio/` folder listing from here and the Mix-Headset `.wav` is there. A 503 usually means the server is temporarily refusing requests, not that the file is missing.

Two clues point to the server refusing `wget` specifically. All four requests failed in the same second, and the licence file from a different folder on the same server downloaded fine. Some university servers block download tools or rate-limit them. I can't confirm that from here, but it's quick to test.

**1. Test one file with curl:**
```bash
curl -L -O https://groups.inf.ed.ac.uk/ami/AMICorpusMirror/amicorpus/ES2002a/audio/ES2002a.Mix-Headset.wav
```
- If that works, it was wget's identity. Add a browser user agent to the wget lines, e.g. `wget -c --user-agent="Mozilla/5.0" -P ...`.
- If it also gives a 503, wait 10–15 minutes and try again. It's probably load or rate limiting.

**2. If it's still failing,** paste the URL into Safari. If it downloads there, the server is fine and only rejecting scripts. You can download the four files by hand and put them in `data/amicorpus/ES2002x/audio/`. That's fine for reproducibility as long as your README lists the URLs.

**Two other things from your output:**
- **You ran the original AMI script, not the extended one.** The URLs have the `//` and there's no annotations or slides download. If you want the transcripts and slides too, replace the file's contents with the extended version.
- **You ran `./scripts/...` from inside `data`.** That means `scripts/` is inside `data/`, so it'll be gitignored along with the data. Move it up a level so the script gets committed: from your repo root, run `mv data/scripts .`. Then run it from `data/` with `bash ../scripts/download_ami.sh`.

---

### **Tanwir** · 2026-11-25 16:18

the curl worked, so add the browser agent, and make sure i get only the data i need

---

### **Claude** · 2026-11-25 16:19

*[Claude used tool `WebFetch`: https://groups.inf.ed.ac.uk/ami/download/]*

Here's the updated script. I checked the annotations link against the AMI download page: it's https://groups.inf.ed.ac.uk/ami/AMICorpusAnnotations/ami_public_manual_1.6.2.zip, the same URL as in my earlier version.

Replace the contents of `scripts/download_ami.sh` with this:

```bash
#!/bin/sh
set -e

UA="Mozilla/5.0"
BASE=https://groups.inf.ed.ac.uk/ami/AMICorpusMirror/amicorpus

for m in ES2002a ES2002b ES2002c ES2002d; do
  # Audio: headset mix only
  wget -c --user-agent="$UA" -P amicorpus/$m/audio $BASE/$m/audio/$m.Mix-Headset.wav

  # Slides: only the .jpg files in slidesBackUp
  wget -c --user-agent="$UA" -r -np -nH --cut-dirs=3 -e robots=off -A jpg \
       -P amicorpus $BASE/$m/slidesBackUp/
done

# Transcripts + annotations: download, keep only ES2002 files, delete the zip
wget -c --user-agent="$UA" https://groups.inf.ed.ac.uk/ami/AMICorpusAnnotations/ami_public_manual_1.6.2.zip
unzip -o ami_public_manual_1.6.2.zip "*ES2002*" -d annotations
rm ami_public_manual_1.6.2.zip

# Licence
wget -c --user-agent="$UA" https://groups.inf.ed.ac.uk/ami/download/CCBY4.0.txt
```

Then run it from `data/` as before:
```bash
bash ../scripts/download_ami.sh
```

**What changed:**
- **`--user-agent="Mozilla/5.0"`** on every request makes wget identify itself as a browser, which is how curl got through. It's set once at the top as `UA`, so you can change it in one place.
- **`-e robots=off`** on the slides line: when wget follows a folder listing (`-r`), it checks the server's robots.txt first, and that can block it. Single-file downloads don't check, so the audio lines don't need it.
- **`-P amicorpus` on the slides line** fixes a bug in my earlier version. Without it, the slides would have landed in `data/ES2002a/` instead of next to the audio in `data/amicorpus/ES2002a/`.
- **`unzip ... "*ES2002*"`** extracts only the files for your four meetings from the zip, which covers all meetings. Afterwards the zip is deleted.

**What you'll end up with**, and nothing else:
```
data/
  amicorpus/ES2002a/audio/ES2002a.Mix-Headset.wav
  amicorpus/ES2002a/slidesBackUp/*.jpg
  ... (same for b, c, d)
  annotations/words/ES2002a.A.words.xml   (etc.)
  annotations/...   (dialogue acts, segments and other ES2002 annotation layers)
  CCBY4.0.txt
```

**A choice for you:** the `"*ES2002*"` filter also drops corpus-wide files that don't have the meeting name in them, such as the participant and meeting metadata in `corpusResources/`. You probably won't need those. If you later want them (for example to map speaker letters A–D to roles), change the unzip line to extract everything.

---

### **Tanwir** · 2026-11-25 16:22

tanwiraabideen@Tanwirs-MacBook-Pro-2023 data % bash ./scripts/download_ami.sh
--2026-11-25 16:22:26--  https://groups.inf.ed.ac.uk/ami/AMICorpusMirror/amicorpus/ES2002a/audio/ES2002a.Mix-Headset.wav
Resolving groups.inf.ed.ac.uk (groups.inf.ed.ac.uk)... 129.215.202.26
Connecting to groups.inf.ed.ac.uk (groups.inf.ed.ac.uk)|129.215.202.26|:443... connected.
HTTP request sent, awaiting response... 503 Service Unavailable
2026-11-25 16:22:26 ERROR 503: Service Unavailable.

---

### **Claude** · 2026-11-25 16:23

wget is still being refused even with the browser user agent. The server must be blocking it based on something other than the name it reports, and since curl works, the simplest fix is to switch the whole script to curl. Your `set -e` did its job: it stopped at the first failure instead of carrying on.

Replace `scripts/download_ami.sh` with this:

```bash
#!/bin/sh
set -e

BASE=https://groups.inf.ed.ac.uk/ami/AMICorpusMirror/amicorpus

# get URL OUTFILE: skip if already downloaded, fail loudly on HTTP errors
get() {
  [ -f "$2" ] && return 0
  mkdir -p "$(dirname "$2")"
  curl -fL --retry 3 -o "$2.part" "$1"
  mv "$2.part" "$2"
}

for m in ES2002a ES2002b ES2002c ES2002d; do
  # Audio: headset mix only
  get $BASE/$m/audio/$m.Mix-Headset.wav amicorpus/$m/audio/$m.Mix-Headset.wav

  # Slides: read the folder listing, pull out the .jpg names, download each
  for f in $(curl -fsL $BASE/$m/slidesBackUp/ | grep -o 'href="[^"]*\.jpg"' | sed 's/href="//; s/"$//'); do
    get $BASE/$m/slidesBackUp/$f amicorpus/$m/slidesBackUp/$f
  done
done

# Transcripts + annotations: keep only ES2002 files
get https://groups.inf.ed.ac.uk/ami/AMICorpusAnnotations/ami_public_manual_1.6.2.zip ami_annotations.zip
unzip -oq ami_annotations.zip "*ES2002*" -d annotations
rm ami_annotations.zip

# Licence
get https://groups.inf.ed.ac.uk/ami/download/CCBY4.0.txt CCBY4.0.txt
```

**What's new:**
- **The `get` helper** wraps every download, so the safety logic is in one place:
  - **`-f`** matters most. Without it, curl saves the server's error page as if it were the file, and you'd end up with a "wav" that's really an HTML 503 message. With it, curl fails and `set -e` stops the script.
  - **`.part` then `mv`:** each file only gets its real name once it has fully downloaded. If you rerun after a failure, the `[ -f ... ]` check skips files that are done, and a half-finished file is never mistaken for a complete one.
  - **`--retry 3`** retries brief server hiccups automatically.
- **Slides:** curl can't follow folder listings the way `wget -r` does. So the script fetches the listing page, pulls the `.jpg` filenames out of its links with `grep` and `sed`, and downloads each one. This is also a tidy thing to explain at interview.

**One thing to check:** you ran `./scripts/download_ami.sh` from inside `data/` again. That means `scripts/` is still inside `data/` and will be gitignored. From your repo root, run `mv data/scripts .`, then run the script from `data/` with:
```bash
bash ../scripts/download_ami.sh
```

---

### **Tanwir** · 2026-11-25 16:53

tanwiraabideen@Tanwirs-MacBook-Pro-2023 data % bash ./scripts/download_ami.sh
  % Total    % Received % Xferd  Average Speed   Time    Time     Time  Current
                                 Dload  Upload   Total   Spent    Left  Speed
  0   369    0     0    0     0      0      0 --:--:-- --:--:-- --:--:--     0
curl: (22) The requested URL returned error: 503
Warning: Problem : HTTP error. Will retry in 1 seconds. 3 retries left.
  0   369    0     0    0     0      0      0 --:--:-- --:--:-- --:--:--     0
curl: (22) The requested URL returned error: 503
Warning: Problem : HTTP error. Will retry in 2 seconds. 2 retries left.
  0   369    0     0    0     0      0      0 --:--:-- --:--:-- --:--:--     0
curl: (22) The requested URL returned error: 503
Warning: Problem : HTTP error. Will retry in 4 seconds. 1 retries left.
100 38.8M  100 38.8M    0     0  7120k      0  0:00:05  0:00:05 --:--:-- 6960k
  % Total    % Received % Xferd  Average Speed   Time    Time     Time  Current
                                 Dload  Upload   Total   Spent    Left  Speed
100 78424  100 78424    0     0   427k      0 --:--:-- --:--:-- --:--:--  427k
  % Total    % Received % Xferd  Average Speed   Time    Time     Time  Current
                                 Dload  Upload   Total   Spent    Left  Speed
100 76083  100 76083    0     0   525k      0 --:--:-- --:--:-- --:--:--  523k
  % Total    % Received % Xferd  Average Speed   Time    Time     Time  Current
                                 Dload  Upload   Total   Spent    Left  Speed
100  116k  100  116k    0     0   867k      0 --:--:-- --:--:-- --:--:--  867k
  % Total    % Received % Xferd  Average Speed   Time    Time     Time  Current
                                 Dload  Upload   Total   Spent    Left  Speed
100  115k  100  115k    0     0   617k      0 --:--:-- --:--:-- --:--:--  619k
  % Total    % Received % Xferd  Average Speed   Time    Time     Time  Current
                                 Dload  Upload   Total   Spent    Left  Speed
100  116k  100  116k    0     0   782k      0 --:--:-- --:--:-- --:--:--  784k
  % Total    % Received % Xferd  Average Speed   Time    Time     Time  Current
                                 Dload  Upload   Total   Spent    Left  Speed
  0   369    0     0    0     0      0      0 --:--:-- --:--:-- --:--:--     0
curl: (22) The requested URL returned error: 503
Warning: Problem : HTTP error. Will retry in 1 seconds. 3 retries left.
  0   369    0     0    0     0      0      0 --:--:-- --:--:-- --:--:--     0
curl: (22) The requested URL returned error: 503
Warning: Problem : HTTP error. Will retry in 2 seconds. 2 retries left.
  0   369    0     0    0     0      0      0 --:--:-- --:--:-- --:--:--     0
curl: (22) The requested URL returned error: 503
Warning: Problem : HTTP error. Will retry in 4 seconds. 1 retries left.
  0   369    0     0    0     0      0      0 --:--:-- --:--:-- --:--:--     0
curl: (22) The requested URL returned error: 503

---

### **Claude** · 2026-11-25 16:53

Good news: it's partly working. The first audio file (38.8 MB) came through on its last retry, and then a few slides downloaded before the server refused a request four times in a row and the script stopped.

That pattern means the server is **rate-limiting**: it lets some requests through and sends 503s when they come too fast. The fix is to slow down and be more patient. Because of the skip check in `get`, everything that finished is already saved, so rerunning won't download those files again.

Change the `curl` line inside `get` to this, and add a `sleep` after it:

```bash
get() {
  [ -f "$2" ] && return 0
  mkdir -p "$(dirname "$2")"
  curl -fL --retry 10 --retry-delay 10 -o "$2.part" "$1"
  mv "$2.part" "$2"
  sleep 2
}
```

- **`--retry 10 --retry-delay 10`** retries up to 10 times, waiting 10 seconds each time, instead of 3 quick retries (curl's default backoff was 1, 2 and 4 seconds). That's long enough for a rate limit to reset.
- **`sleep 2`** pauses after each successful file, so you trigger the limit less often in the first place. The full download is roughly 100 slides plus 4 audio files, so this adds a few minutes at most.

Then rerun from `data/`. Files that are already complete are skipped:
```bash
bash ../scripts/download_ami.sh
```

If it still stops partway, just run it again. Each run gets further, and in your README you can say the script is safe to rerun. When it finishes, check what arrived:
```bash
ls amicorpus/*/audio amicorpus/*/slidesBackUp | head -40
ls annotations
```

---

### **Tanwir** · 2026-11-25 16:56

this is a very annoying way to download, the point of the exercise isn't getting the data, would it be easier to use batch script or manifest file

---

### **Claude** · 2026-11-25 16:56

No, they'd hit the same problem. All three options download from the same Edinburgh server, and that server is what's sending the 503s, not your script.
- **Batch script:** Windows only, so it won't run on your Mac.
- **Manifest:** just a list of URLs for the same files. You'd still need curl or wget to fetch them, so you'd get the same 503s. It also wouldn't include the slides or the annotations zip.

You've already done the annoying part. The script you have is the easiest route now:

1. Make the two small edits from my last message (`--retry 10 --retry-delay 10` and `sleep 2`).
2. Run `bash ../scripts/download_ami.sh` and leave it running. If it stops, run it again. Finished files are skipped, so each run picks up where the last one stopped.

It should finish in a few minutes of mostly waiting.

If you'd rather not deal with it at all, you can download the four `.wav` files and the annotations zip in Safari. Those links worked fine in a browser. Then drop them into the folders. The slides are the only tedious part by hand (roughly 100 images), which is why the script is still worth it for those.

You can also put the hassle to use. The brief asks for three things that surprised you in the data, and "the official mirror rate-limits scripted downloads, so the download script retries and can be safely rerun" is a reasonable engineering note for your README.

---

### **Tanwir** · 2026-11-25 16:58

I'm creating a "getting the data" section for my notes. write some bullet points for it. Should have what data we decided to use, how we got the data because of the server issues

---

### **Claude** · 2026-11-25 16:58

## Getting the data

**What we used**
- **Meetings:** AMI Meeting Corpus, scenario series ES2002 (ES2002a–d), as specified in the brief.
- **Audio:** `Mix-Headset.wav` only, one file per meeting (about 39–80 MB each). This is all the headset microphones mixed into one track. We skipped the individual headset, lapel and array mics for now.
- **Slides:** every `.jpg` in `slidesBackUp/`, since the brief notes the `slides/` folder is empty. The file names give the display start and end times, e.g. `808.31__911.94.jpg`.
- **Reference transcripts:** the "AMI manual annotations v1.6.2" zip, from which we extract only the ES2002 files. The word-level transcripts are in `annotations/words/`, one file per speaker (e.g. `ES2002a.A.words.xml`).
- **Licence:** CC BY 4.0. We saved `CCBY4.0.txt` alongside the data and will cite the corpus in the write-up.
- **Not downloaded:** room video, whiteboard, pens and shared-doc data. These are optional in the brief and can be added later if needed (e.g. for slide-change detection from video).

**How we got it**
- `scripts/download_ami.sh` downloads everything into `data/`. `data/` is gitignored and the script is committed, so anyone can rebuild the dataset with one command.
- We started from the wget script generated by the AMI download page. Every request to the file mirror returned **HTTP 503**, though the licence file from a different path on the same server downloaded fine.
- Making wget identify itself as a browser didn't help. A one-off `curl` of the same URL worked, so we rewrote the script to use curl.
- The server still sent 503s intermittently: some requests succeeded and some were refused, which looks like rate limiting. To handle that:
  - We retry each file up to 10 times, 10 s apart, and pause 2 s between files.
  - `curl -f` makes HTTP errors fail the script, instead of silently saving an error page as a `.wav`.
  - Each file downloads to `.part` and is renamed only when complete. Files that already exist are skipped, so the script is safe to rerun until everything has arrived.
- curl can't follow folder listings, so to get the slides we fetch each `slidesBackUp/` listing page, pull out the `.jpg` filenames, and download them one by one.
- *TODO: once the download completes, record the final file counts (slides per meeting) and total size.*

The TODO at the end is deliberate: the download hasn't finished on your side yet, so fill in the real numbers once it has. The slide counts per meeting might also be a first data point for your "what surprised you" section.

---

### **Tanwir** · 2026-11-25 17:01

*[attached: file]*

these are the outputs i am getting, ive got a the 4 meeting folders, but all the data isnt there

*[attached: ]*

---

### **Claude** · 2026-11-25 17:01

It's making progress. Three of the four audio files have arrived: 38.8 MB, 69.5 MB and 73.9 MB in your log, which should be ES2002a, b and c. Plenty of slides have come through too. Each run gets further before it stops.

**The retry edit isn't being used, though.** Your log still says "Will retry in 1 seconds. 3 retries left", which is the old `--retry 3`. With the new settings it would say 10 retries and 10-second waits. You're running `./scripts/download_ami.sh` from inside `data/`, so you've probably edited a different copy of the file. Check the one you're actually running:
```bash
grep retry ./scripts/download_ami.sh
```
If it doesn't show `--retry 10 --retry-delay 10`, edit **that** file (`nano ./scripts/download_ami.sh`).

**You can also stop rerunning it by hand.** Run this instead, and it'll rerun the script by itself until it finishes cleanly:
```bash
until bash ./scripts/download_ami.sh; do echo "Server refused, retrying in 30s..."; sleep 30; done
```
`until` keeps running the script until it exits successfully, which happens only once every file is downloaded. Files that are already done get skipped each time. You can leave it running.

**When it finishes, check what you've got:**
```bash
ls amicorpus/*/audio
for m in amicorpus/*; do echo "$m: $(ls $m/slidesBackUp | wc -l) slides"; done
ls annotations/words | head
```
You should see four `.wav` files, a slide count for each meeting, and `ES2002...words.xml` files. You can put those numbers straight into the TODO line in your notes.

---

### **Tanwir** · 2026-11-25 17:02

give me the correct file content to use for the new script

---

### **Claude** · 2026-11-25 17:02

Here's the whole file with every fix included. Open the copy you actually run with `nano ./scripts/download_ami.sh`, delete everything in it, paste this, and save (Ctrl+O, Enter, Ctrl+X):

```bash
#!/bin/sh
set -e

BASE=https://groups.inf.ed.ac.uk/ami/AMICorpusMirror/amicorpus

# get URL OUTFILE: skip if already downloaded, retry patiently, fail loudly on HTTP errors
get() {
  [ -f "$2" ] && return 0
  mkdir -p "$(dirname "$2")"
  curl -fL --retry 10 --retry-delay 10 -o "$2.part" "$1"
  mv "$2.part" "$2"
  sleep 2
}

for m in ES2002a ES2002b ES2002c ES2002d; do
  # Audio: headset mix only
  get $BASE/$m/audio/$m.Mix-Headset.wav amicorpus/$m/audio/$m.Mix-Headset.wav

  # Slides: read the folder listing, pull out the .jpg names, download each
  for f in $(curl -fsL --retry 10 --retry-delay 10 $BASE/$m/slidesBackUp/ | grep -o 'href="[^"]*\.jpg"' | sed 's/href="//; s/"$//'); do
    get $BASE/$m/slidesBackUp/$f amicorpus/$m/slidesBackUp/$f
  done
done

# Transcripts + annotations: keep only ES2002 files
get https://groups.inf.ed.ac.uk/ami/AMICorpusAnnotations/ami_public_manual_1.6.2.zip ami_annotations.zip
unzip -oq ami_annotations.zip "*ES2002*" -d annotations
rm ami_annotations.zip

# Licence
get https://groups.inf.ed.ac.uk/ami/download/CCBY4.0.txt CCBY4.0.txt

echo "All downloads complete."
```

There are two changes beyond the retry edit:
- **The slide-listing request now retries too.** Before, if the server refused the listing page for a meeting, the script would stop there.
- **It prints "All downloads complete." at the end,** so you can tell it finished rather than stopped.

Then run it with the auto-retry loop:
```bash
until bash ./scripts/download_ami.sh; do echo "Server refused, retrying in 30s..."; sleep 30; done
```

If the edit worked, the log will say "10 retries left" when the server refuses a request.

---

### **Tanwir** · 2026-11-25 17:11

*[attached: excerpt_from_previous_claude_message.txt]*

we are using the reference transcript for our error calculation for our transcript right? what data is in the AMI meeting corpus?

*[attached: excerpt_from_previous_claude_message.txt]*

---

### **Claude** · 2026-11-25 17:11

Yes. The reference transcripts are your ground truth. They were made by people, and you compare your ASR output against them to get WER.

They also contain **who spoke each word, with start and end times**. That means you can use them as the reference for **diarisation** too (e.g. diarisation error rate, DER), which the brief says to report if you can.

Two things to know before you compute WER:
- **There's one file per speaker** (A, B, C, D). To compare against your single transcript of the mixed audio, you'll need to merge the four files and sort the words by start time.
- **The reference isn't plain text.** It includes punctuation, laughs and coughs (marked as vocal-sound elements rather than words), and partly spoken words. How you normalise these (lowercase, strip punctuation, drop non-words) changes your WER, so decide on a rule and write it down. That's also a good design decision to defend at interview.

## What's in the AMI corpus

The brief describes it as about 100 hours of meetings in which small teams design a product. Here's what that breaks down into:

**Recordings**
| Data | What it is |
|---|---|
| Headset mics | One close-talk mic per participant, plus the **Mix-Headset** track you're using, which combines them |
| Lapel mics | One per person, further from the mouth |
| Microphone arrays | Room mics on the table. This is the realistic "far-field" condition, and much harder for ASR |
| Video | Corner and overhead room cameras, plus close-up cameras on each participant |
| Slides | Captures of the projected screen (`slidesBackUp/`) |
| Whiteboard and pens | Pen strokes from a digital whiteboard and pens |

**Human annotations** (the zip you downloaded):
| Layer | What it gives you |
|---|---|
| `words/` | Word-level transcript with timings, per speaker |
| `segments/` | Speech turns |
| `dialogueActs/` | What each utterance is doing (question, suggestion, inform, etc.) |
| Topics | How each meeting divides into topic sections |
| Summaries | Written summaries, plus links to the utterances that support them |
| Decisions | Which utterances record decisions |
| Gestures, head and focus of attention | Who was looking at what and pointing where, for some meetings |

**How the meetings are set up:** ES meetings are role-played scenarios. Four participants, each with a role (project manager, marketing expert, user interface designer and industrial designer), design a TV remote control across four meetings: a is the kickoff, b is functional design, c is conceptual design, d is detailed design. The corpus also has some unscripted, real meetings, but you're not using those.

**Why this matters for you:** the **gesture and focus-of-attention** layers are directly relevant to Task 3. If someone says "this one" while pointing at the screen or looking at the whiteboard, those annotations are evidence of what they meant. Not every layer was annotated for every meeting, so check what you actually have:
```bash
ls annotations
```
That folder list shows which layers exist for ES2002, and it's worth noting in your write-up.

---

### **Tanwir** · 2026-11-25 17:12

so i don't undersnand is the mix-Headset and Slides part of AMI

---

### **Claude** · 2026-11-25 17:12

Yes, both are part of the AMI corpus. "AMI Meeting Corpus" is the name for the whole collection: every recording, the slides and all the annotations together. It reaches you in two downloads:

1. **The file mirror**, with one folder per meeting. It holds the raw recordings and captures:
   - `audio/`: the microphone recordings. `Mix-Headset.wav` is one of these files, all the headset mics mixed into one track. The folder also has a separate file for each headset, lapel and array mic. You only downloaded the mix.
   - `slidesBackUp/`: images of what was projected on screen.
   - `video/`, `whiteboard/`, `pens/`: the other recordings, which you skipped.

2. **The annotations zip**, with what humans wrote about the recordings afterwards: the transcripts, dialogue acts, gestures and so on.

So for each meeting you have the audio and slides from the mirror, plus the transcript from the zip. Together they're your piece of the AMI corpus.

How they fit your tasks:
- **Task 1:** you run ASR on the Mix-Headset audio and score it against the transcript.
- **Task 2:** you link the slides to the transcript by time.
- **Task 3:** you use all three to work out what "this" and "that" refer to.

---

### **Tanwir** · 2026-11-25 17:15

*[attached: file]*

*[attached: ]*

---

### **Claude** · 2026-11-25 17:15

The retry fix is working. Your log now says "10 retries left", and most refused requests got through after one to five retries. But the last file was refused all 11 times, about two minutes in a row, so the script stopped.

That's either a longer block from the server or a problem with that one file, and the log can't tell us which because it doesn't show which file it was trying. Two small changes will sort that out:

**1. Make the script print each file before downloading it.** In `get`, add an `echo` line under the `mkdir` line:
```bash
get() {
  [ -f "$2" ] && return 0
  mkdir -p "$(dirname "$2")"
  echo ">>> $2"
  curl -fL --retry 10 --retry-delay 10 -o "$2.part" "$1"
  mv "$2.part" "$2"
  sleep 2
}
```

**2. Run it with the auto-retry loop** instead of plain `bash`:
```bash
until bash ./scripts/download_ami.sh; do echo "Server refused, retrying in 60s..."; sleep 60; done
```
I've raised the wait to 60 seconds, since the server held out for two minutes this time.

Then leave it running. If it's a temporary block, it'll finish on its own and print "All downloads complete." If the **same filename** after `>>>` fails over and over, that file is the problem, not the server. Send me that line and we'll deal with that one file separately, e.g. by downloading it in Safari.
