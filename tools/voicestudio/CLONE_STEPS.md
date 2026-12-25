# Clone your own voice with VoiceStudio (step by step)

This guide is for running VoiceStudio on your own computer and cloning **your own voice** to narrate the Telugu stickman explainer script. Facts come from the upstream repo docs (`README.md`, `docs/audio-quality.md`).

> Clone only a voice you own or have written permission to use. VoiceStudio's README says the same.

## 0. Before you start

- A computer that can run the app (see the upstream install options). A GPU helps; CPU works with smaller models.
- Internet on the first run. The app asks before downloading each model.
- Your voice recording (see step 2).

## 1. Install and run

Quickest path (from the upstream README):

```sh
git clone https://github.com/debpalash/VoiceStudio.git
cd VoiceStudio
bun run dev
```

Or install a release from the website/installer listed in the README. `bun run dev` installs the JavaScript dependencies and the Python environment, then starts the app.

## 2. Prepare your reference recording

Use a clean recording of only your voice:

- **Length:** at least 2 seconds of active speech is needed for voice comparison. A longer clip (about 10–30 seconds of natural speech) gives a better match. Only the first 6 seconds of active reference are used per comparison window.
- **Quiet room**, no music, no background voices, no echo. Phone recording close to the mouth is fine.
- **Same speaking style** you want in the final voice: calm, clear, medium pace, explaining style.
- **Format:** WAV is safest (16-bit or 24-bit, mono). Export from your recorder or convert with any audio tool.
- Read a short passage in Telugu or English naturally; avoid shouting or whispering.

## 3. Clone the voice in the app

1. Open **Voice cloning** in VoiceStudio.
2. Add your clean reference recording and name the voice (for example, `my-explainer-voice`).
3. Paste the Telugu narration text for the explainer (one scene at a time).
4. Choose **Standard** audio quality for normal playback. Use **For editing** if you will edit the audio later.
5. Generate a short test first (2–3 sentences). Listen for:
   - Same timbre and pitch as you.
   - Clear Telugu pronunciation.
   - Natural pauses at sentence ends.
6. If the test sounds right, generate the full script in parts (one scene at a time works best).

### Tips for a closer match

- Turn on **Retake mismatched lines once** in Audio quality. VoiceStudio re-checks each chunk and can retry a line once. The score is a listening cue, not proof of identity.
- If a take is slow, the app can suggest faster settings. Faster settings lower the voice refinement steps, so quality may drop a little.
- Keep the same reference recording for every scene so the voice stays consistent.

## 4. Export and use in the video

- Export the generated WAV files (one per scene).
- Add them to the stickman video in the same order as the scenes. Keep the on-screen text and drawings matched to each scene.

## 5. Troubleshooting

| Problem | What to do |
|---|---|
| Voice sounds like a different person | Use a longer, cleaner reference (10–30 s), no background noise, same speaking style. |
| Telugu words are mispronounced | Write the script with simple words, check the spelling, and regenerate that scene. Use the pronunciation dictionary if the app provides one. |
| Robot-like or clipped audio | Lower the input volume on the recording, use **Even out volume**, and try the best-quality refinement setting. |
| Model download fails | Check the internet connection, then retry. The app shows which model it needs. |
