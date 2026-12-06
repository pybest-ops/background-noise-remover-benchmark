# Background Noise Remover Comparison & Reproducible Audio Benchmark (2026)

> **Disclosure:** This repository is maintained by the developer of [Denoisa](https://denoisa.com). All competitor details below are cited from publicly available documentation checked in November–December 2026 and may change over time. Pull requests, independent blind listening tests, and corrections are welcome.

Most "best background noise remover" roundups only compare marketing feature lists. When you actually clean speech recordings, three practical questions decide which tool works best:

1. **Privacy & processing location:** Does the tool upload your recording to cloud servers, or run locally on your device?
2. **Noise floor vs. voice brightness:** Does aggressive noise suppression also strip high-frequency consonants (`> 4 kHz`, such as *s*, *sh*, *t*, *f*), leaving speech sounding muffled?
3. **Workflow & billing:** Does it handle video without re-encoding or watermarks, and does occasional use require a recurring subscription?

This repository provides:
- A factual comparison of 8 widely used audio/video background noise removers (checked Nov–Dec 2026).
- Reproducible acoustic measurements comparing a **16 MB in-browser WebAssembly model (DeepFilterNet 3)** against a **larger server-side speech enhancement model** across four real-world noise types—including cases where the local model loses.
- A standalone Python script (`scripts/measure_noise_floor.py`) you can run on your own before/after clips.

---

## 1. 2026 Background Noise Remover Comparison

*Verified against official vendor pages in November–December 2026. Limits and pricing change frequently—confirm on each vendor's site before purchasing.*

| Tool | Where it runs & privacy | Free tier / limits | Video support | Pricing model | Best suited for |
| --- | --- | --- | --- | --- | --- |
| **[Denoisa](https://denoisa.com)** | **Hybrid:** Standard runs DeepFilterNet 3 locally in browser (WASM, zero upload); Enhanced runs on servers (24h auto-delete) | Free 30-second preview of both modes (no sign-up) + 2 free credits on sign-up | Yes (Standard copies video stream unchanged, no re-encoding, no watermark; up to 60 min / 2 GB) | Pay-as-you-go packs from $4.99 / 60 credits (never expire), or optional $4.99/wk & $14.99/mo plans (unlimited local Standard + cloud credits) | Browser-based privacy (no upload), video cleanup without re-encoding, occasional pay-as-you-go use |
| **Adobe Podcast Enhance Speech** | Cloud upload to Adobe servers (Adobe account required) | Free audio up to 30 min / 500 MB per file, 1 hr/day (no video or strength slider on free tier) | Paid tier only (Firefly / Creative Cloud) | Subscription | High-volume non-confidential voice recordings on a zero budget; heavy room echo reduction |
| **Auphonic** | Cloud upload (audio stored 21 days, video 7 days; account required) | 2 hours/month free (exports include an Auphonic jingle) | Yes | One-time credit packs ($12 / 5 hrs) or subscriptions | Podcast post-production needing loudness leveling, multitrack mixing & publishing automation |
| **ElevenLabs Voice Isolator** | Cloud upload (account required) | 10,000 monthly credits (~10 min at 1,000 credits/min; non-commercial) | Accepts video up to 500 MB / 1 hr (outputs audio only) | Monthly subscriptions / API per minute | Separating speech from heavy street noise, wind, or overlapping ambient sounds |
| **Descript Studio Sound** | Cloud processing inside Descript editor (account required) | 1 media hr/mo + limited AI credits (720p watermarked video) | Yes (full timeline editor) | Monthly / annual subscriptions | Creators already editing podcasts/videos in a transcript-based timeline |
| **VEED.io** | Cloud upload inside browser video editor | Limited free tier with watermarked exports | Yes (full browser video editor) | Monthly / annual subscriptions | All-in-one browser video editing with subtitles and audio cleanup |
| **Audacity (+ OpenVINO AI plugin)** | 100% offline desktop app (Windows, macOS, Linux; no account) | Completely free, open source, unlimited length | Audio only (video requires separate extract & remux) | Free | Zero-budget, unlimited-length offline desktop workflows and batch macros |
| **Remove Audio Noise** | Local browser processing (no upload, no account) | Free full 16-bit WAV download (audio up to 2 GB) | Audio only | Free | Zero-budget audio-only browser denoising when 16-bit WAV output is all you need |

---

## 2. Reproducible 4-Noise Benchmark: In-Browser WASM vs. Server Model

To evaluate what a compact in-browser model trades off against a larger cloud model, we mixed 12 seconds of clean public-domain LibriVox narration with four CC0 Freesound noise recordings (loudness-normalized before mixing so noise sits only a few dB below speech).

Each mixture was processed by:
- **Standard (On-device WASM):** DeepFilterNet 3 (`16 MB` ONNX, `atten_lim_db = 0`, 10 ms frame / 20 ms lookahead), running locally inside Web Workers via `onnxruntime-web`.
- **Enhanced (Cloud):** Larger server-side speech-enhancement model.

### Acoustic Measurements (50 ms frames, dB)

- **Noise floor:** 10th-percentile frame RMS (measures leftover noise in gaps between words; lower is quieter).
- **Speech level:** 95th-percentile frame RMS.
- **Speech energy > 4 kHz:** Ratio of spectral energy above 4 kHz in the loudest 30% of frames (where consonants like *s*, *sh*, *t*, *f* live; large drops indicate muffled vocals).

| Noise Type | Version | Noise Floor (dB) | Speech Level (dB) | Speech Energy > 4 kHz (dB) |
| --- | --- | ---: | ---: | ---: |
| Street traffic | Original | -18.7 | -12.4 | -18.2 |
| Street traffic | Standard (DFN3 WASM) | -44.9 | -15.6 | -13.0 |
| Street traffic | Enhanced (Cloud) | -45.1 | -13.9 | -11.1 |
| AC hum | Original | -22.0 | -13.0 | -22.7 |
| AC hum | Standard (DFN3 WASM) | -72.1 | -14.5 | **-35.4** |
| AC hum | Enhanced (Cloud) | -93.3 | -13.5 | -24.2 |
| Café chatter | Original | -26.6 | -12.9 | -19.6 |
| Café chatter | Standard (DFN3 WASM) | -66.8 | -14.8 | -18.7 |
| Café chatter | Enhanced (Cloud) | -66.4 | -13.6 | -14.6 |
| Wind | Original | -21.8 | -13.4 | -26.5 |
| Wind | Standard (DFN3 WASM) | -55.6 | -15.3 | **-32.0** |
| Wind | Enhanced (Cloud) | -57.9 | -14.7 | -16.0 |

Full interactive listening clips and methodology:
- [Background noise remover test: 4 real-world noises](https://denoisa.com/ai-noise-removal-test)
- [How we test background noise removers](https://denoisa.com/how-we-test)

### Honest Findings & Where Local Processing Falls Short

- **Tie on moving noise (traffic & café chatter):** Both models lowered the noise floor by ~26 dB on street traffic and ~40 dB on café chatter while preserving high-frequency vocal detail.
- **Local model dulls consonants on steady AC hum & synthetic wind:** On AC hum, Standard dropped `> 4 kHz` speech energy from `-22.7 dB` to `-35.4 dB`, whereas Enhanced stayed near the original (`-24.2 dB`). A 16 MB model with a 20 ms lookahead window sometimes over-attenuates upper harmonics when steady low/mid noise overlaps speech.
- **Exception on direct microphone wind:** On a separate real-world outdoor interview recorded after Typhoon Khanun (DVIDS #893006), Standard removed more mic-buffeting wind than Enhanced.
- **Known limits of Denoisa:**
  - Cleans **recorded files only** (not live Zoom/Teams calls).
  - **Single-file workflow** (no batch queue).
  - **Strong room echo/reverb** is only partly reduced; clipped/distorted speech cannot be reconstructed.
  - **Free full export** is limited to the 2 free sign-up credits (plus unlimited free 30-second previews of both modes with no account). If you need 1 hour/day of free non-confidential audio cleanup, Adobe Podcast or offline Audacity is a better fit.

---

## 3. Architecture & Verifying Zero-Upload Privacy

Denoisa's Standard mode runs entirely inside the browser tab:

1. **Single-threaded WASM across multiple Web Workers (no COOP/COEP required):** Audio is split into 20-second segments with a 2-second warmup overlap (`SEGMENT_SECONDS = 20`, `WARMUP_SECONDS = 2`) to prime DeepFilterNet 3's 45,304-float recurrent state before keeping samples. Up to 4 desktop workers (2 on mobile) process segments in parallel (~5× real time on a recent laptop, ~25 seconds for a 6-minute recording).
2. **Sample-aligned strength control (fixing comb filtering):** Instead of DeepFilterNet 3's built-in `atten_lim_db` (which mixes raw audio 1 frame / 10 ms late), Denoisa runs full suppression, trims the exact `1440`-sample algorithmic delay (FFT 960 − hop 480 + 2 lookahead frames 960), and blends dry/wet sample-for-sample for **Light (12 dB)** and **Balanced (18 dB)**.
3. **Zero re-encoding video remuxing:** Video streams (MP4/MOV/WebM/MKV) are copied untouched while only the audio track is replaced, flushing every 32 MB to disk-backed `Blob` chunks so files up to 2 GB do not exhaust browser heap memory.

You can verify zero-upload behavior in Chrome/Safari DevTools → **Network** tab: only the static ONNX model (`~16 MB`) and WASM runtime (`~14 MB`) are fetched on first run; your recording itself never leaves the device in Standard mode. (Details: [Remove background noise without uploading](https://denoisa.com/remove-background-noise-without-uploading).)

---

## 4. Reproduce the Measurements Locally

Requirements: Python 3.9+, `numpy`, and `ffmpeg` on your `PATH`.

```bash
python3 scripts/measure_noise_floor.py original.wav standard.wav enhanced.wav
```

Example output columns:
- `noise_floor_db` (10th-percentile 50 ms frame RMS)
- `speech_level_db` (95th-percentile 50 ms frame RMS)
- `snr_gap_db` (`speech_level_db - noise_floor_db`)
- `hf_above_4khz_db` (spectral energy ratio `> 4 kHz` across loudest 30% frames)

### Public-Domain & CC0 Source Clips Used in Our Tests
- Narration: LibriVox *The War Prayer* (Mark Twain), *Miss Brill* (Katherine Mansfield), *The Turnings of a Bookworm* (Carolyn Wells) — Public Domain / CC0
- Street traffic: Freesound `#807727` — CC0
- Air conditioner hum: Freesound `#273627` — CC0
- Café chatter: Freesound `#437461` — CC0
- Wind: Freesound `#390740` — CC0
- Outdoor real-world interviews: DVIDS `#604876`, `#369954`, `#893006` — U.S. Department of Defense Public Domain

---

## License

MIT License — see [LICENSE](./LICENSE).
