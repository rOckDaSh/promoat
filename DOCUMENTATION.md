# Promoat Partner API — Production Documentation & Ideal Workflow Guide

> **Purpose:** Complete English operating manual and production playbook for generating 45–55s vertical AI presenter reels (`9:16`) using the **Promoat Partner API** (`https://platform.promoat.ai/api/partner/v1`).
> **Sources:** Official Promoat Partner API Skill (`https://platform.promoat.ai/skill/SKILL.md`, v1.5.0) merged with official engineering guidance and clarifications from **Moatassem (`moatassem@promoat.ai`)** on **2026-12-16**, plus production lessons learned from the **RockDash × Trickces** reel workspace.

---

## 1. Quick Reference & Workspace Baseline

| Item | Value |
|---|---|
| **Base URL** | `https://platform.promoat.ai` (override via `PROMOAT_BASE_URL`) |
| **API Root** | `https://platform.promoat.ai/api/partner/v1/` |
| **Official Skill (Claude / Gemini)** | `https://platform.promoat.ai/skill/SKILL.md` (v1.5.0) |
| **Dashboard & Plans** | `https://platform.promoat.ai/partner` · `https://platform.promoat.ai/partner/plans` |
| **API Docs & OpenAPI** | `https://platform.promoat.ai/docs` · `https://platform.promoat.ai/openapi.yaml` |
| **Auth Header** | `Authorization: Bearer $PROMOAT_API_KEY` (or `$PROMOAT_KEY`) |
| **Workspace Account** | `dash.rock.dash@gmail.com` (Mostafa Hefny) |
| **Active `character_id`** | `9a762d15-642b-4ae7-8145-953678a0b523` (3-photo presenter avatar) |
| **Active `voice_id`** | `pv_20261210T213416Z-ogljq0ru0lhknjuj` (cloned voice) |
| **Current Credit Balance** | **`454` credits** (as of 2026-12-16 after `+447` credit refund) |
| **Actual Video Output** | `720×1264` (`24 fps`, `9:16`) — even when `resolution: "1080P"` is requested |
| **Credit Value** | `1 credit ≈ $0.01` of usage; credits **never expire** |

> [!CAUTION]
> **API Key Security:**
> - Store the key in an environment variable (`PROMOAT_API_KEY` / `PROMOAT_KEY`) or a gitignored `.env` file.
> - **Never** print, echo, log, paste in chat, or commit `pmat_...` keys into scripts or docs.
> - If a key was ever exposed, rotate it immediately via `https://platform.promoat.ai/partner` → **API key** → **Replace key**.

---

## 2. Pricing, Plans & Billing Rules

### 2.1 Mobile App vs. Partner API Pricing (Official Clarification)
- **Per-credit video pricing is identical** across the mobile app and Partner API.
- Why the mobile app screenshot showed `~41 credits` (`~49 videos/mo`): `41` credits is the cost of a **≤10-second video** (the mobile estimate was calculated for a short clip).
- A **48-second video** costs **`158` credits** on the mobile app, and **`132` credits** on the Partner API when you supply your own `audio_url` and `first_frame_url` (saving the TTS and 12-credit first-frame lines).

### 2.2 Subscription Plans (`https://platform.promoat.ai/partner/plans`)

| Plan | Price | Credits | Approx. 48s Videos (~132 cr) | Approx. 15s Videos (56 cr) |
|---|---:|---:|---:|---:|
| **Weekly** | `$9.99 / wk` | `559 / wk` | ~4 | ~10 |
| **Monthly** *(Recommended now)* | `$29.99 / mo` | `2,219 / mo` | **~16** | ~39 |
| **Monthly 3.6×** | `$99.99 / mo` | `7,999 / mo` | ~60 | ~142 |
| **Yearly** *(when offered)* | `$249.99 / yr` | `2,219 / mo` (`26,628 / yr`) | ~16 / mo | ~39 / mo |
| **Yearly 3.6×** *(when offered)* | `$839.99 / yr` | `7,999 / mo` (`95,988 / yr`) | ~60 / mo | ~142 / mo |
| **Top-up Packs** *(subscribers only)* | `$12.99` / `$24.99` | `779` / `1,499` | ~5 / ~11 | ~13 / ~26 |

> [!IMPORTANT]
> **Switching Plans & Proration:**
> - To switch from Weekly to Monthly: Dashboard → **Change plan** → **Monthly** (`$29.99/mo`, `2,219` credits).
> - **Deadline Note:** The account's Weekly plan renews on **December 17, 2026** — switch before renewal to avoid another weekly charge.
> - Upgrading to a bigger plan or longer interval takes effect immediately: on the first upgrade you only pay the prorated difference, and credits are issued proportionally to the amount paid.
> - Credits roll over and **never expire**; existing balances are preserved on plan changes.

### 2.3 Credit Cost Table (Price Table `2026-11-11`)

> Always treat the live `/estimate` or `dry_run: true` response as the authoritative price before spending.

| Operation | Credits | Notes |
|---|---:|---|
| `POST /characters` · Studio voice · `POST /uploads` · `estimate` · `scene-plan` · `GET` reads | `0` | Free |
| `POST /characters/{id}/regenerate` | `4` | Same `character_id`, new sheet |
| `POST /images/first-frame` | `4` | Drops the `12`-credit frame line on `/videos` (net `-8` credits) |
| `POST /voices` (clone) | `0` (first ever) · `30` (later) | Re-clone: `30` (`0` if expired) |
| `POST /tts` | `~23 / 1,000 chars` (min `10`) | Full ~650-char script ≈ `18` credits |
| `POST /audio/transcribe` | `3` per started `20s` | Max `180s` (`27` credits) |
| `use_dynamic_captions: true` | `+10` | Talking head only (prefer HyperFrames captions for custom branding) |
| `POST /videos/{id}/fix-scene` (8s talking head, **no `description`**) | `~21` | `new_take` mode — re-generates the scene only |
| `POST /videos/{id}/fix-scene` (8s talking head, **with `description`**) | `~33` | `new_frame` mode (`+12` credits) |
| `POST /videos/{id}/fix-sound` (`swap_audio` on non-talking scenes ±300ms) | `0` | Talking heads always `regenerate` (paid) |

**Video Generation by Duration (same price across `480P` / `768P` / `1080P`):**

| Duration | Voiced (`audio_url`, incl. 12-cr frame + transcription) | Voiced with own `first_frame_url` | Silent Scenes (`voice_mode: "none"`) |
|---|---:|---:|---:|
| `5 s` (1–5s bills as 5s) | `27` | `~18` | `24` |
| `10 s` | `41` | `~32` | `36` |
| `15 s` | `56` | `47` | `47` |
| `20 s` | `71` | `~62` | `59` |
| `30 s` | `100` | `~91` | `82` |
| `45 s` | `144` | `~132` | `117` |
| `60 s` (voiced cap: `59.5 s`) | `187` | `~175` | `152` |

---

## 3. Ideal Production Workflow (45–55s Vertical Reels)

This is the **recommended end-to-end workflow** based directly on Promoat engineering guidance and verified against our production tests.

```mermaid
flowchart LR
    A["1. Script & 8s Beats<br/>(Spoken Egyptian Arabic)"] --> B["2. Master Audio First<br/>(Self-record OR /tts)"]
    B --> C["3. Upload Assets<br/>(POST /uploads)"]
    C --> D["4. Estimate & Confirm<br/>(POST /videos/estimate)"]
    D --> E["5. Single-Request Render<br/>(POST /videos)"]
    E --> F["6. QA & Scene Check<br/>(GET /videos/{id}/scenes)"]
    F -- "1–2 bad scenes<br/>(zoom/artifact)" --> G["7. Targeted Repair<br/>(POST /fix-scene, no description)"]
    G --> H["8. Post-Production<br/>(Trim silence + HyperFrames 1080×1920)"]
    F -- "All scenes good" --> H
```

### Step 1: Write the Script in ~8-Second Beats (Preventing Silence Gaps)
- **Why silence gaps happen:** Promoat automatically splits your audio into scenes of **up to 9 seconds**, and the video model outputs scenes in **whole seconds**. A short, standalone ~5-second sentence with a pause after it leaves roughly **~1.5 seconds of dead air** appended to that scene.
- **The Rule:** Structure your script and delivery so that **each complete idea / rhythmic group runs ~8 seconds** (target 7.5–8.5s per beat; keep total speech strictly under **`59.5 seconds`**).
- **Egyptian Arabic / Phonetic Spelling (for `/tts` or `script`):**
  - Always write words **exactly as they are pronounced**, not as symbols or formal spelling.
  - Write `"أول حاجة"` instead of `"1"`, `"تاني حاجة"` instead of `"2"`, `"بَأَرْبَعْ شُروط"` instead of `"بـ 4 شروط"`, `"أُوصَيَّرْ"` instead of `"قصير"`.
  - Keep a **separate clean spelling version** for on-screen captions in HyperFrames (`قصير`, `بـ 4 شروط`, `1`, etc.).

### Step 2: Finalize Master Audio First (`audio_url`)
- **Best Option (Highest Quality & Natural Egyptian Arabic):**
  1. Record the narration yourself in your own voice, pacing each thought cleanly (~8s blocks, no awkward mid-thought pauses).
  2. Enhance the recording (e.g., Adobe Podcast Enhance) and normalize loudness consistently (target ~`-21 dB RMS` across the full track so no patched sentences dip in volume).
  3. Export as `.mp3`, `.wav`, or `.m4a` (`1–59.5 s`).
- **Alternative Option (Cloned Voice via `/tts`):**
  1. Generate the full script on `POST /tts` (~`18` credits for a ~650-character script; avoid single-word patches since minimum charge is `10` credits per request).
  2. Listen and verify every word's pronunciation before touching `/videos`.
  3. Once approved, pass the resulting `audio_url` (or your cleaned/edited local version uploaded via `POST /uploads`) to `POST /videos`.

### Step 3: Choose & Prepare the Opening Frame (`first_frame_url` vs. `scene_prompt`)
- **Critical Technical Rule (Confirmed by Promoat Engineering):**
  - When you pass `first_frame_url` (or `first_frame_asset_id`), **`scene_prompt` is NOT sent to the video generation model**.
  - `scene_prompt` is **only** used when Promoat itself generates the opening still.
  - Therefore, writing camera-lock instructions inside `scene_prompt` has **zero effect** when using your own `first_frame_url`.
- **Two Valid Frame Strategies:**
  1. **Use your own branded studio frame (`first_frame_url`):** Upload your `9:16` single-subject still (e.g., `studio_rockdash_redesign.jpg`) via `POST /uploads` → saves the 12-credit frame fee on `/videos`. Never pass `sheet_image_url` (multi-pose character grid) as `first_frame_url`.
  2. **Generate and preview a frame first (`POST /images/first-frame`, 4 credits):** Describe the exact framing/lighting in `scene_description`, inspect `image_url`, and pass `first_frame_asset_id` to `POST /videos` (drops the 12-credit frame line for a net saving of `8` credits).

### Step 4: Generate the Entire 45–55s Video in ONE Request
- **Never manually split a 45–55s reel into multiple `/videos` calls.**
  - Promoat splits internally into scenes of up to `9` seconds automatically.
  - Splitting manually **costs more credits** and **does NOT improve camera or background stability**.
- Always run `POST /videos/estimate` first (free), confirm `credits_required` vs `credits_balance` and inspect `warnings`, then call `POST /videos` with `"expected_credits"` and a fresh UUID `Idempotency-Key`.
- Keep `use_dynamic_captions: false` when doing final motion/captions in HyperFrames (saves `10` credits and avoids burned-in boxes).

### Step 5: Inspect Scenes & Repair Only Defective Clips (`fix-scene`)
- Because the underlying video model is stochastic, **no parameter can lock the camera or background 100%** — the same frame and audio can produce slightly different framing on every run (occasional zoom-ins, background drift, phantom microphone, or crossfade hand artifacts).
- **Never regenerate the entire 45–55s video if only 1 or 2 scenes have an issue:**
  1. Call `GET /videos/{workflow_id}/scenes` (free) to list every scene index, timestamp, duration, and clip URL.
  2. Identify the defective `scene_index`.
  3. Call `POST /videos/{workflow_id}/fix-scene` **WITHOUT `description`** (for `talking_head`, omitting `description` triggers `new_take` mode — **`~21` credits** for an 8s scene instead of `~33` credits with `description`).
  4. Always send `"dry_run": true` first (free) to verify `credits_quoted`, then execute with `expected_credits` and a fresh `Idempotency-Key`.
  5. Note: Every edit produces a **new `workflow_id`**; the original source video stays intact as an undo.

### Step 6: Post-Production Polish (FFmpeg + HyperFrames `1080×1920`)
- **Resolution Fact:** Promoat currently renders output at **`720×1264` (`24 fps`)** even when `resolution: "1080P"` is passed (pricing is identical across resolutions).
- **Post-Production Checklist:**
  1. Download the final approved video (from `/videos` or `/fix-scene`).
  2. Trim any minor residual dead air at scene boundaries (using `ffmpeg` / local scripts) if any short sentence left a pause.
  3. Composite into [`rockdash-live-reel/`](./rockdash-live-reel/) (HyperFrames) to upscale cleanly into a **`1080×1920`** vertical master with RockDash branding, fit-content Arabic captions (proper spelling), motion graphics, SFX, and background music.

---

## 4. API Operating Playbooks (Copy-Paste Ready)

Set environment variables once in your shell (never commit the key):

```bash
export BASE="${PROMOAT_BASE_URL:-https://platform.promoat.ai}"
export PROMOAT_KEY="pmat_..."   # Replace with your live key in shell only
```

### 4.1 Check Key & Balance (Free)
```bash
curl -s "$BASE/api/partner/v1/usage/summary" \
  -H "Authorization: Bearer $PROMOAT_KEY" | jq '{credits_balance, job_counts}'
```

### 4.2 Upload Local Audio or Image (`POST /uploads`, Free, 24h TTL)
```bash
# Files <= 4,000,000 bytes (direct binary upload)
FILE="./voice_master.mp3"
AUDIO_URL=$(curl -s -X POST "$BASE/api/partner/v1/uploads" \
  -H "Authorization: Bearer $PROMOAT_KEY" \
  -H "Content-Type: audio/mpeg" \
  --data-binary @"$FILE" | jq -r .file_url)

# Files > 4,000,000 bytes (images up to 15 MB, audio up to 25 MB via one-time PUT link)
FILE="./voice_master.wav"; TYPE="audio/wav"; BYTES=$(wc -c < "$FILE" | tr -d ' ')
UP=$(curl -s -X POST "$BASE/api/partner/v1/uploads" \
  -H "Authorization: Bearer $PROMOAT_KEY" \
  -H "Content-Type: application/json" \
  -d "{\"content_type\": \"$TYPE\", \"bytes\": $BYTES}")
curl -s -X PUT "$(echo "$UP" | jq -r .upload_url)" \
  -H "Content-Type: $(echo "$UP" | jq -r '.headers["Content-Type"]')" \
  --upload-file "$FILE"
AUDIO_URL=$(echo "$UP" | jq -r .file_url)
```
> **Upload limits:** `300` files or `2 GB` per 24h; uploaded URLs expire after **24 hours** (videos/characters/frames copy the asset internally once queued). Supported `audio_url` formats: `mp3`, `wav`, `m4a`.

### 4.3 Standalone TTS (`POST /tts`, ~23 cr / 1,000 chars, min 10 cr)
```bash
curl -s -X POST "$BASE/api/partner/v1/tts" \
  -H "Authorization: Bearer $PROMOAT_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "voice_id": "pv_20261210T213416Z-ogljq0ru0lhknjuj",
    "text": "اكتب السكربت هنا بالعامية المصرية زي ما بيتنطق بالظبط...",
    "language": "ar",
    "voice_settings": { "stability": 0.5, "similarity_boost": 0.75, "style": 0.3, "speed": 1.0 }
  }' | jq '{audio_url, duration_sec, asset_id, credits_charged}'
```

### 4.4 Generate Talking-Head Video (Ideal Audio-First Flow)
```bash
# 1. Build request body (NOTE: omit scene_prompt when passing first_frame_url)
BODY=$(jq -n \
  --arg char "9a762d15-642b-4ae7-8145-953678a0b523" \
  --arg audio "$AUDIO_URL" \
  --arg frame "$FRAME_URL" \
  '{
    mode: "talking_head",
    character_id: $char,
    audio_url: $audio,
    first_frame_url: $frame,
    resolution: "768P",
    use_dynamic_captions: false
  }')

# 2. Estimate first (FREE) — NEVER skip this step
EST=$(curl -s -X POST "$BASE/api/partner/v1/videos/estimate" \
  -H "Authorization: Bearer $PROMOAT_KEY" \
  -H "Content-Type: application/json" \
  -d "$BODY")
echo "$EST" | jq '{credits_required, credits_balance, sufficient_credits, billed_seconds, lines, warnings}'

# 3. ONLY after confirming credits_required with the user:
QUOTE=$(echo "$EST" | jq -r .credits_required)
IDEMP_KEY=$(uuidgen)   # Save this key for safe retries of THIS job only
curl -s -X POST "$BASE/api/partner/v1/videos" \
  -H "Authorization: Bearer $PROMOAT_KEY" \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: $IDEMP_KEY" \
  -d "$(echo "$BODY" | jq --argjson q "$QUOTE" '. + {expected_credits: $q}')" \
  | jq '{workflow_id, status, credits_reserved, credits_quoted, warnings, duplicate}'
```

### 4.5 Poll Job Status (`GET /jobs/{workflow_id}/status`, Free)
```bash
WORKFLOW_ID="partner_h3t_..."
while :; do
  R=$(curl -s "$BASE/api/partner/v1/jobs/$WORKFLOW_ID/status" \
    -H "Authorization: Bearer $PROMOAT_KEY")
  S=$(echo "$R" | jq -r .status)
  echo "$R" | jq -c '{status, phase, progress}'
  [ "$S" = "completed" ] || [ "$S" = "failed" ] && break
  sleep 10
done
echo "$R" | jq '{status, video_url, poster_url, credits_consumed, error_code, error_message, result}'
```
> **Expected durations:** Talking head ~10 min; multi-scene ~25 min. Do **not** re-queue while `queued` or `running`. Jobs idle for 75 min auto-fail (`STALE_TIMEOUT`) and auto-refund.

### 4.6 Inspect Scenes & Fix a Single Bad Scene (`fix-scene`)
```bash
# 1. List scenes (FREE)
curl -s "$BASE/api/partner/v1/videos/$WORKFLOW_ID/scenes" \
  -H "Authorization: Bearer $PROMOAT_KEY" \
  | jq '{workflow_id, editable, scenes: [.scenes[] | {index, start_seconds, seconds, line, clip_url}]}'

# 2. Dry-run quote (FREE) — OMIT "description" for a talking-head new_take (~21 cr for 8s)
FIX_BODY='{"scene_index": 2}'
DRY=$(curl -s -X POST "$BASE/api/partner/v1/videos/$WORKFLOW_ID/fix-scene" \
  -H "Authorization: Bearer $PROMOAT_KEY" \
  -H "Content-Type: application/json" \
  -d "$(echo "$FIX_BODY" | jq '. + {dry_run: true}')")
echo "$DRY" | jq '{credits_quoted, credits_balance, sufficient_credits, edit_kind, lines}'

# 3. ONLY after confirming credits_quoted:
QUOTE=$(echo "$DRY" | jq -r .credits_quoted)
curl -s -X POST "$BASE/api/partner/v1/videos/$WORKFLOW_ID/fix-scene" \
  -H "Authorization: Bearer $PROMOAT_KEY" \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: $(uuidgen)" \
  -d "$(echo "$FIX_BODY" | jq --argjson q "$QUOTE" '. + {expected_credits: $q}')" \
  | jq '{workflow_id, status, credits_reserved, credits_quoted, edit_kind, duplicate}'
```
> **Note on `edit-script` vs `fix-sound`:**
> - Videos generated from `audio_url` (recording or uploaded TTS) **cannot** use `edit-script` (`400 VOICE_EDIT_UNAVAILABLE`); use `fix-scene` (visual redo) or `fix-sound` (audio replacement).
> - On `fix-sound`, unknown JSON keys are silently ignored — double-check exact spelling of `expected_credits` and `dry_run`.

---

## 5. Hard Safety Rules, Limits & Error Handling

### 5.1 Non-Negotiable Spend & Retry Rules
1. **Always quote first:** Call `POST /videos/estimate` or `"dry_run": true` and get explicit user approval before any paid call.
2. **Always send `expected_credits`:** Protects against price shifts (`409 QUOTE_MISMATCH` charges `0`).
3. **Always send `Idempotency-Key` (UUID):**
   - On network timeout or `503 TRY_AGAIN`, retry the **exact same body** with the **same key** (returns `"duplicate": true`, no double charge).
   - If a job reaches `status: "failed"`, it is auto-refunded; use a **new** `Idempotency-Key` for a fresh attempt.
   - Never reuse a key with a modified body (`409 IDEMPOTENCY_KEY_REUSED`).
4. **Never loop on `402` or `409`:** Report the exact gap or mismatch and wait for user action.
5. **Relay all `warnings`:** Check both immediate response `warnings` and post-job `GET /usage/jobs` `metadata.warnings`.

### 5.2 Key API Limits
| Limit | Value | Error Signal |
|---|---|---|
| Concurrent active video/edit jobs | `5` | `429 TOO_MANY_ACTIVE_JOBS` |
| Open edits per source video | `1` (auto-clears after 30 min idle) | `409 EDIT_IN_PROGRESS` |
| Voiced video audio length | `1.0 – 59.5 s` (`1–5 s` bills as `5 s`) | `400 AUDIO_TOO_SHORT` / `AUDIO_TOO_LONG` |
| Cloned voices / studio voices | `3` / `10` | `409 VOICE_LIMIT_REACHED` |
| Uploads per 24 hours | `300` files or `2 GB` (24h expiry) | `429 UPLOAD_LIMIT_REACHED` |
| Script / TTS text max | `4,000` chars (`/videos`) · `5,000` chars (`/tts`) | `400 INVALID_SCRIPT` |
| `scene_lines` | `1–15` strings, `≤600` chars each (max `32` words/scene talking head) | `400 LINE_TOO_LONG` |

### 5.3 Common Errors & Actions
| Status / Code | Meaning & Recovery |
|---|---|
| `401 UNAUTHORIZED` | Missing or invalid `PROMOAT_KEY`; test with `GET /usage/summary`. |
| `402 INSUFFICIENT_CREDITS` | Show `credits_required` vs `credits_balance`; top up or upgrade at `/partner/plans`. |
| `409 QUOTE_MISMATCH` | Price changed (`credits_quoted`); re-confirm with user and resend updated `expected_credits`. |
| `409 VOICE_UNAVAILABLE` | Cloned voice expired/removed; run `POST /voices/{id}/reclone` (`0` cr if expired) and update `voice_id`. |
| `422 INVALID_URL` / `NO_SPEECH` | Media URL unreachable or silent; re-upload via `POST /uploads` (`mp3`/`wav`/`m4a`). |
| `503 TRY_AGAIN` | Transient error, `0` charged; retry with the **same** `Idempotency-Key`. |
| Job `PROVIDER_INFRA` / `STALE_TIMEOUT` | Auto-refunded; retry **once** with a **new** `Idempotency-Key` after re-confirming quote. |
| Job `PROVIDER_MODERATION` | Auto-refunded; rephrase prompt or change image; do not resend identical body. |

---

## 6. Known Platform Limitations, Refunds & Support Protocol

Confirmed by **Moatassem (`moatassem@promoat.ai`)** on **2026-12-16**:

1. **Output Resolution:** Videos currently output at **`720×1264`** (`24 fps`) even if `resolution: "1080P"` is requested (cost is identical across resolutions). Plan on upscaling/compositing to `1080×1920` in HyperFrames.
2. **Stochastic Visual Behavior:** Random zooms, background shifts, phantom props (e.g., extra mic), or brief hand overlap come from the video model itself. Even identical inputs produce different takes, and there is **no parameter to lock the camera 100%**. Mitigate by using `fix-scene` (without `description`) on affected scenes rather than rerendering the entire video.
3. **`scene_prompt` Ignored with Custom Frame:** When `first_frame_url` is provided, `scene_prompt` does not reach the video model.
4. **Automatic Refunds vs. Manual Review:**
   - **Automatic:** Failed jobs auto-refund their reserved credits. If spoken words come out wrong during generation, the system automatically retries that scene at no extra credit cost.
   - **Manual Support:** There is currently **no automated quality check or self-serve refund** for silence gaps or unwanted zoom/visual artifacts. If a job exhibits clear engine defects, email **`moatassem@promoat.ai`** with the exact **`workflow_id`** for review.
5. **`poster_url`:** Confirmed working on completed jobs.

---

## 7. Checklist for AI Agents (Claude / Gemini / Antigravity)

Before starting any new Promoat video task in this workspace:
1. **Check official skill version (once per session):** Compare local `v1.5.0` against `https://platform.promoat.ai/skill/version.json` and review `https://platform.promoat.ai/skill/SKILL.md` if updated.
2. **Verify balance first:** Run `GET /usage/summary` (free) — never assume cached balance.
3. **Follow the Audio-First + 8s-Beat Workflow:**
   - Prepare & verify Egyptian Arabic audio first (self-recorded or `/tts` approved), grouped into ~8-second rhythmic beats.
   - Upload local files via `POST /uploads`.
   - Submit the whole 45–55s reel in **one** `POST /videos` request (do not manually chunk).
   - Do not put camera-lock instructions in `scene_prompt` when sending `first_frame_url`.
4. **Enforce Spend Guardrails:** Always run `estimate` / `dry_run: true`, report exact credits and any `warnings`, get user confirmation, and pass `expected_credits` + `Idempotency-Key`.
5. **Fix Locally or via `fix-scene`:**
   - Visual defect on 1 scene → `POST /videos/{id}/fix-scene` **without `description`** (`dry_run: true` first).
   - Minor trailing pause or `720×1264` → `1080×1920` upscale + captions → handle locally in `ffmpeg` and [`rockdash-live-reel/`](./rockdash-live-reel/).
6. **Log every job ID:** Save `workflow_id`, `Idempotency-Key`, and `credits_consumed` in [`docs/PROMOAT_ISSUES_AND_LEDGER.md`](./docs/PROMOAT_ISSUES_AND_LEDGER.md).
7. **Review post-Moatassem troubleshooting & surgical sync playbook:** Read [`PRODUCTION_LOG_POST_MOATASSEM.md`](./PRODUCTION_LOG_POST_MOATASSEM.md) for the complete 7-job log (`454 → 270` credits), Adobe Podcast volume-matching rules, `crop/scale` alignment, `50ms` silence cutting, and how the final `77.07s` reel was stitched.
