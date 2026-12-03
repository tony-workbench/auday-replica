# iPhone app vs. real Auday: item-by-item checklist

**Method:** real Auday 1.0.7 and the replica side by side on the same iPhone, screenshots over USB
(`xcrun devicectl device capture screenshot`). Screenshots hold personal data and stay outside the repo.

**Columns:** "Auday" is what Auday shows; "Replica" is what the replica screen should show and do. "—" means the item
was not part of the comparison.

## Settings (… › Settings)

| Item | Auday | Replica |
|---|---|---|
| Header card | Logo, "Auday", "Local Privacy Edition" tag, crown "LIFETIME MEMBER" badge | Same layout as Auday, with no "REPLICA" badge |
| Appearance / Language rows | Label on one line, value with ⌃⌄ below; both rows the same size | Same: label on one line, value with ⌃⌄ below, both rows the same size |
| Language options | 简体中文, English, 日本語, 한국어 (app and AI output language) | The same four options; the transcription languages and "Second language" sit elsewhere (see Replica improvements) |
| Intelligence rows | Transcription, My voice recognition, AI settings, Body & location data, Connect to your workflow, Your memory | Same rows and names |
| Your archive | Audio stored, Keep original audio Forever, Batch export | Same rows, plus the replica's Days and Waiting to sync rows (see Replica improvements) |
| About | Version, Privacy Policy, Terms of Service, Contact us, FAQ | Same |

## My voice recognition

| Item | Auday | Replica |
|---|---|---|
| Enrolled state | Waveform art, serif "Your voice is ready", "Highlight your words."; card with Voice recognition toggle ("Uses extra processing and memory when enabled."), Record again, Delete voice profile | Same art, title and card, with the Voice recognition toggle, Record again and Delete voice profile |
| Enrolment | Three readings, about 45 s | Three readings with a level meter |

## AI settings

| Item | Auday | Replica |
|---|---|---|
| Intro card | "An AI of your choosing." + text | Same text |
| Providers | DeepSeek, OpenAI, Claude, Gemini, Grok, MiniMax, Kimi, GLM, Qwen, Custom | The same ten providers |
| Model Name / Base URL rows | Label and value on one line | Label and value on one line |
| How Auday remembers | Automatic Highlights & Summaries, Daily Reflection, Reflection Time | Same |

## Transcription

| Item | Auday | Replica |
|---|---|---|
| Local efficient | SenseVoice; Mandarin, Cantonese, English, Japanese, Korean; Automatic transcription | SenseVoice Small int8 on the iPhone (ONNX Runtime), Silero VAD, ≤15 s snippets, with the same front end as the Mac; the model (about 240 MB) is downloaded once, on Wi-Fi when automatic |
| Local accurate | Whisper; 10+ languages listed | Whisper small (compressed, about 216 MB) via WhisperKit, downloaded when chosen; uses your first language (or the second when it fits better), the same five languages as Local efficient; load and transcribe progress bars, a delete option and a slow-device note |
| Cloud & self-hosted | Text, Deepgram / Qwen tips, Configure service ›, Automatic transcription toggle and note | Listed, with the note "Not in the replica yet." |

## Body & location data

| Item | Auday | Replica |
|---|---|---|
| Apple Health | Body data toggle, "Available"; reads Health directly, no import | Body data toggle that reads Health directly; its status shows after a read |
| Recording places | Location data toggle | Same |

## Connect to your workflow

| Item | Auday | Replica |
|---|---|---|
| Top | Phone + laptop picture, "Bring what Auday knows / Connect to your workflow", "Let memories inform your thinking and recordings offer more" | Same picture, title and line |
| Steps | 01 Install Auday Skill (link, View installation guide); 02 Connect to the same Wi-Fi; 03 Communication password (Copy password, New password); 04 Access scope, Read only (All text / Text and audio) | The same four numbered steps |
| Bottom | Fixed "Enable access" button, "Keep this page open after enabling access" | Same |

## Days (home)

| Item | Auday | Replica |
|---|---|---|
| Top, week strip, hour chart | As built | Same layout |
| "The day's hours · N captured" | One line | One line |
| Hour row | Serif AI short summary; "Medium information · N mark · N highlight" | Serif AI short summary with the information, mark and highlight counts |
| Footer | "Stored on your device. Optional services connect directly to your provider." | Same footer |

## Hour page

| Item | Auday | Replica |
|---|---|---|
| Header | "ONE HOUR OF YOUR DAY", serif "01:00–02:00", "2m · Audio preserved" | Same header |
| Tabs | Transcript / Highlights / Summary | The same three tabs |
| Transcript lines | mm:ss, serif text, Me / Me* tag, place chip; no "No speech." lines | mm:ss, serif text, Me / Me* tag and place chip; no "No speech." lines |
| Saved audio bar | Title and range on one line | Title and range on one line |
| Transcript place | "📍 Place · Street" line above the transcript | The same line, from the places the iPhone keeps |
| Highlight chips | Body signals, "Marked", then "📍 place"; never "Conversation" | Body signals, "Marked", then the place; no "Conversation" chip |
| Highlight card | "Show more ⌄", "Original transcript ›" | Same; Original transcript opens the lines it covers |
| Summary tab | Title, text, density, "Things to note", "Updated Oct 27 · 02:03", "Daily memory candidates ›", grey ✦ "Highlights & Summary r…" button (label cut off in Auday), "AI features use your chosen provider. These AI features use text, not audio.", "Use your current transcription model to replace this hour's transcript…", "Transcribe again" | The same items in the same order; the button reads "Refresh Highlights & Summary" in full |
| Unreadable recordings | Not shown | Not shown |
| Local accurate noise | Speech only | Speech only, with no "[MUSIC]", "(footsteps)" or wrong-language guesses |

## Chat

| Item | Auday | Replica |
|---|---|---|
| Empty state | "YOUR LIFE IS THE CONTEXT", "Less explaining. More understanding.", text, suggestions with ↖ | — |
| Header | "Auday AI"; memory, history and new chat icons | — |
| Input | "Ask about your days…", model name below | — |

## Search

| Item | Auday | Replica |
|---|---|---|
| Page | "Find it in your day", "Keyword and semantic search", All days button, field, Recent searches, "Want to explore further?" + Ask Chat ↗ | — |

## Still open

- Local efficient uses Apple's speech model until SenseVoice has downloaded.
- Cloud & self-hosted transcription is listed but not built.
- App text is English only. The Language setting changes the AI's language, not the app's.
- Hour rows on Days show the AI summary only once AI settings are filled in (as in Auday).

## Replica improvements

A parity pass restyles these extras to Auday's look but must not remove them.

- Settings › Make it yours: **Second language** (None or another language you speak). Transcription retries in it; everything the AI writes stays in your first language.
- Settings › Your archive: **Days** count and **Waiting to sync to your Mac**.
- Transcription: **Recent transcriptions** (engine, detected language, lines, time taken, errors; stored in Application Support/transcriptions.json); "Transcribed 16:20 · 9 lines" after each run; **Languages** row; **Waiting** count and **Transcribe now**. Local accurate shows model size, download progress and **Delete the model**.
- My voice recognition: **Since <date> · tuned to your recordings (Me at …)** under "Your voice is ready".
- AI settings: **N models from <provider>** once the live list loads; a model from another provider is never kept.
- Hour page: **👉 marked moments** above the transcript; **Transcribe again** shows which mode it will use (Local accurate / Local efficient).
- Connect to your workflow: two **Mac commands** to copy: `./scripts/start.sh --host 0.0.0.0` and `.venv/bin/python -m app.pair_iphone`.

## Differences chosen by the owner

- Daily reflection is written once a day, only after the Reflection Time, never on demand (iPhone and Mac web app). Auday has "Generate now" and "Generate again" buttons; the replica has neither, and the day's memory candidates are made only once.
