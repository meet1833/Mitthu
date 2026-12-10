<div align="center">
  <img src="branding/mitthu-512.png" alt="" width="128" height="128" />
  <h1>Mitthu · मिट्ठू</h1>
  <p><strong>The parrot that talks back in any voice.</strong><br/>
  A local AI voice studio for macOS: clone, design, dub, dictate, transcribe and narrate, all on your own machine.</p>
</div>

---

## What is this

Mitthu is a rebranded build of [**VoiceStudio**](https://github.com/debpalash/VoiceStudio) by **debpalash** (v0.6.0).
The engine, models and pipeline are **exactly the same** as upstream. Only the
name, icon and a few privacy defaults differ, so it feels like our own tool on our own system.

Named after *mitthu*, the green rose-ringed parakeet every Indian household
has taught to say "Mitthu bolo, Ram Ram". It repeats what it hears, and so does this app.

## What changed from VoiceStudio

| Area | Upstream | Mitthu |
|---|---|---|
| Name and bundle id | VoiceStudio, `com.voicestudio.desktop` | Mitthu, `app.mitthu.desktop` |
| Icon | waveform and sparkle | green parrot on a haldi tile (`branding/`) |
| Visible text, 22 languages | "VoiceStudio" | "Mitthu" (Hindi: मिट्ठू) |
| Usage analytics | opt-in, sent to upstream's Supermetry site | no destination built in, so nothing can be sent |
| Auto-update | upstream feed (would replace Mitthu with VoiceStudio) | off |
| Engine, models, Python deps (`pyproject.toml`, `uv.lock`) | — | **unchanged** |

Internal identifiers (environment variables such as `VOICESTUDIO_*`, the CLI name,
API headers, folder names inside paths) are left as they are. Renaming them would change the pipeline.

## Build it (macOS, Apple Silicon)

Needs [bun](https://bun.sh) ≥ 1.4, Node ≥ 22.12 and [uv](https://docs.astral.sh/uv/).

```bash
bun install
bun run dist:dir
```

The app lands in `electron/release/mac-arm64/Mitthu.app`. Builds are ad-hoc signed,
so the first launch needs right-click → **Open**.

The bundled OmniVoice TTS binaries are not built from source here: put the prebuilt
`omnivoice-tts` files in `electron/build/omnivoice-tts/` before packaging, or the step is skipped.

The small `voicestudio-desktop-bridge` helper is compiled with Rust (`cargo`). Without Rust, copy the
same-version prebuilt helper from an official VoiceStudio release into `electron/build/native-helper/`.

To redraw the icon, edit `branding/mitthu.svg` and run `python3 branding/build_icons.py`
(macOS only; it uses `qlmanage`, `sips` and `iconutil`).

## Living next to VoiceStudio

Mitthu and VoiceStudio read the same voice library (`~/Library/Application Support/OmniVoice`)
and the same Hugging Face model cache, so nothing downloads twice. Only one of the two can
run at a time: quit one before opening the other.

## Licence

AGPL-3.0-only, the same as upstream. See [`LICENSE`](LICENSE) and [`LICENSE-NOTICE.md`](LICENSE-NOTICE.md).
All credit for the app itself goes to VoiceStudio and its contributors; the upstream README is kept at
[`docs/UPSTREAM_README.md`](docs/UPSTREAM_README.md). Model weights carry their own licences:
OmniVoice is CC-BY-NC (non-commercial).
