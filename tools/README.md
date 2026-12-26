# Tools

This folder holds video-analysis tools that were added to this repository from the project archives shared through Google Drive.

## Quick summary (తెలుగు)

- **`rea-video/`** — ఒక వీడియో ఎలా తయారు చేశారో ప్రతి షాట్ వారీగా reverse engineer చేసే CLI + AI agent skill. ప్రతి షాట్ "real footage / AI / 3D / code render / screen recording" లో ఏది అనేది చెప్పి, దాన్ని ఎలా recreate చేయాలో plan ఇస్తుంది.
- **`voicestudio/`** — AI voice studio (voice clone, dubbing, narration). Source add ayyindi.
- **`stickman-video-director/`** — ప్రస్తుతం add కాలేదు. ఆ archive 1.2 GB ఉంది, Arena ఈ sandbox కి 100 MB వరకే transfer చేయగలదు. వివరాలు కింద "Pending" లో ఉన్నాయి.

## 1. rea-video

**What it is:** "Reverse-engineer any video." Give it a video file and it tells you, shot by shot:

1. **How each shot was made:** live footage, film clip, AI-generated video, digital avatar, 3D render, 2D animation, stop-motion, code/template render, screen recording or screenshot, still image with pan/zoom, or held frame.
2. **Post-production layer:** subtitles with timing, styled text, titles, stickers/GIFs, picture-in-picture, and which sound effects land on which visual event.
3. **Real assets:** footage, photos, screenshots or recordings embedded in the picture. A remake needs the originals.
4. **Sound:** human or AI voice, background music (style, BPM, key), sound effects, and whether cuts land on the beat.
5. **Live-action craft:** framing, camera movement, lighting setup (12 setups with gear lists), color grade, and editing pace.
6. **Remake plan:** for each shot, the route and tool to recreate it (AI shot → video model, live shot → shooting plan, code shot → Remotion-style project).

Its core rule: every conclusion needs evidence. When the tool can't decide, the report says "to be confirmed" and states what is missing.

### How it works (pipeline)

```
video.mp4
  │
  ├─ 1. Split      cut into shots; separate voice / music / effects (MDX-Net, BandIt v2)
  ├─ 2. Evidence   measure: frame cadence, sensor noise, whole-frame motion, AIGC metadata
  │                look:    hands, text, physics (vision model or the agent itself)
  │                listen:  BPM, key, singing vs speech (ASR optional)
  ├─ 3. Decide     hard evidence (AIGC tags, frame cadence) beats "looks like";
  │                conflicts are flagged for visual review
  └─ 4. Plan       group shots by what the target model can do (max clip length,
                   multi-shot support, reference images) → remake plan
```

Output of one run (`rea-video decompose ref.mp4 -o out/ref`):

| File | For | Contents |
|---|---|---|
| `report.html` / `report.md` / PDF | People | Verdict, shot list, sound, camera & lighting, remake plan |
| `VIDEO.md` + `video/` | AI agents | Layered "video package": a short card first, then timeline, then one file per shot |
| `breakdown.json` | Programs | Full structured result (large; agents should read `VIDEO.md` instead) |
| `storyboard.jpg`, `audio.png`, `shots/` | Visual check | Contact sheets and per-shot key frames |
| `stems/` | Audio | `vocals.wav`, `music.wav`, `effects.wav` |

### Install

Requirements: **Python ≥ 3.10** and **ffmpeg**.

```bash
# ffmpeg: macOS `brew install ffmpeg`, Ubuntu `sudo apt install ffmpeg`
cd tools/rea-video
python3 -m venv .venv && . .venv/bin/activate
pip install -e ".[ocr]"       # add ,asr for local speech recognition
rea-video --help
```

Audio models (~67 MB + ~149 MB) download on first use to `~/.cache/rea-video/models`.

### Quick start

```bash
# Offline, free: deterministic measurements only
rea-video decompose ref.mp4 -o out/ref --lang en
rea-video summary out/ref/breakdown.json

# Better accuracy with a vision model (Gemini or any OpenAI-compatible multimodal endpoint)
export GEMINI_API_KEY=...
rea-video decompose ref.mp4 -o out/ref --vlm --lang en

# Without a VLM, an agent that can read images acts as the vision model
rea-video review out/ref            # writes review_tasks.json + review_answers.json
rea-video apply-review out/ref --by my-name

# Make a remake plan for a chosen model
rea-video models                    # list supported generation models
rea-video plan out/ref --model <model-id>   # see `rea-video plan --help`
```

Keep API keys in an env file and pass it with `--env-file`; never commit them (`.env` is git-ignored).

### Main commands

| Command | What it does |
|---|---|
| `decompose` | Full breakdown of a video |
| `summary` | Compact verdict; low-confidence shots are marked |
| `survey` | Overview first, then close-ups: finds cuts, transitions and key frames |
| `review` / `apply-review` | Agent-as-VLM visual review loop |
| `moments` | Finds magic reveals, twists, climaxes and continuity errors; exports slow-motion clips |
| `stems` | Only separate audio into original / vocals / music |
| `frames` / `compare` | For code-rendered shots: scene split, layer cutout, and frame-by-frame comparison of a remake against the source |
| `drive` | Builds driving clips for dance / action shots |
| `plan` / `models` | Remake plan for a target video model |
| `correct` / `prefs` / `memory` | Record corrections and preferences (stored in `~/.rea-video`) |

Full reference: `docs/en/cli.md`. Step-by-step: `docs/en/workflow.md`. Labels explained: `docs/en/what-it-detects.md`.

### Accuracy (from the upstream project)

Accuracy of the "how was it made" call, weighted by shot duration:

| | Tuning set | Holdout | Re-encoded platform videos |
|---|---|---|---|
| Tools only (offline) | 98.3% | 99.6% / 98.9% | 88.6% |
| + vision model | — | 99.6% / 99.8% | 99.6% |
| + agent visual review | — | 99.6% / 99.8% | 100% |

Platform downloads are recompressed, which removes the noise evidence, so a visual check matters. Full numbers: `eval/RESULTS.md` (upstream only).

### What was included, and what wasn't

Copied from the archive `rea-video-main.zip` (the upstream project at `JuneYaooo/rea-video`):

- All source (`rea_video/`), the agent skill (`skills/rea-video/`), scripts, docs, i18n READMEs, and plugin manifests.
- Case-study reports, storyboards, shot contact sheets and brand images.

**Not included** (kept out to keep Git small):

- Demo and case videos/GIFs larger than 1 MB (`docs/cases/demo.gif`, `docs/cases/videos/*.mp4`, `docs/cases/remake/*.gif|mp4`). Some case links in the docs will be broken; the reports and text are intact.
- `tests/` and `eval/` datasets. Upstream git-ignores them as well.

### Licence

Upstream is Apache-2.0. See `tools/rea-video/LICENSE` and `NOTICE`. The README notes that the upstream project does not issue any cryptocurrency token.

## 2. VoiceStudio (AI voice studio)

**What it is:** A local AI voice studio: voice cloning from a reference recording, voice design from a text description, video dubbing, dictation, transcription and narration in 646 languages. It runs on your own device (desktop Electron app, backend, and native mobile clients).

**Where it is:** `voicestudio/` (source of `VoiceStudio-main.zip`), plus `voicestudio/android-mobile-extras/` (quickstart, APK build workflow and mobile README from `VoiceStudio-Android-Mobile-Ready.zip`). The two archives were otherwise nearly identical.

**Not included:**

- `tests/` (about 13 MB) and media files over 1 MB (demo GIF/MP4 and large screenshots). The upstream repo has them.
- Model weights are not in the repo; they are downloaded by the app (see the upstream docs).

**Quick start (from the upstream README, see `voicestudio/README.md`):**

- Backend: `backend/` (Python, managed with `uv`; `uv.lock` pins the dependencies).
- Desktop app: `electron/` (`bun` lockfile present).
- Voice cloning: step-by-step guide for your own voice in `voicestudio/CLONE_STEPS.md`. Quality tips: `voicestudio/docs/audio-quality.md`.

Licence: AGPL-3.0 (see `voicestudio/LICENSE`). Before cloning anyone's voice, get their consent.

---

## 3. Openjutsu (character swap for video)

**What it is:** An open-source character and object swap for video. Give it a video and a character photo; the main person in the video is replaced by your character, while the camera, cuts, motion and soundtrack stay. Runs on your own NVIDIA GPU with ComfyUI and open-weight models (MiniMax H3, SAM 3.1, Qwen3-VL 8B).

**Where it is:** `openjutsu/` (source of `openjutsu-main.zip`). The 9 MB demo video is left out.

**Why it can't run in this sandbox:** it needs an NVIDIA GPU, ComfyUI, and tens of GB of models from HuggingFace. The sandbox has no GPU and no HuggingFace access.

**To run it:** follow `openjutsu/README.md` (Requirements, Models, Run it locally). On Windows, `start_openjutsu.bat` does most of the setup.

---

## 5. 302.AI Lip Sync (talking photo)

**What it is:** An open-source Next.js app (302.AI "AI Talking Photo"). You upload a clear front-facing portrait and an audio file; it generates the mouth movement from the audio and returns a video of the photo speaking. Licence: AGPL-3.0.

**Where it is:** `302-lipsync/` (source of `302_lipsync-main.zip`). Only the source is kept. `.env.prod` and `.env.test` were left out because they contain an API key field.

**Why it can't run in this sandbox:** the lip-sync itself runs through the 302.AI online API (`NEXT_PUBLIC_302_API_KEY`, paid, needs an account). The sandbox can't reach 302.ai, so it can't be run or tested here.

**To run it:** follow `302-lipsync/README.md`. Set your own `.env` from `.env.example` (put your API key there, never in Git), then `pnpm install` and `pnpm run dev`.

**Possible use for the presenter:** a front-facing portrait of the presenter (from the character sheet) plus narration audio could give a talking-head clip for the explainer.

---

## 4. stickman-video-director (Pending)

This archive (`stickman-video-director-main.zip`, about 1.2 GB) has **not been added yet**. The Drive connector can only transfer files up to 100 MB into the sandbox, so the contents could not be read or committed.

To add it, one of these works:

1. Share a smaller archive (for example, source only, without media, under 100 MB), or
2. Share a GitHub link to the project, or
3. Upload the project folder to the repository directly.

Once it is available, it will go under `tools/stickman-video-director/` with its own explanation section here.
