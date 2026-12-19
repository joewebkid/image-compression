---
name: image-compression
description: Compress photos, screenshots, PNG icons, sprites, atlases and web images locally on Windows x64, macOS or Linux. Automatically prepare the private runtime, batch optimize images, resize when permitted, convert to JPEG, WebP or AVIF, check transparency and preserve originals.
---

# Image Compression

Use the user's language. Establish the target format, pixel dimensions and acceptable color changes. If those are clear, proceed. Test a representative difficult image before a large batch or a format change.

## Automatic setup

Use the bundled [Node launcher](scripts/run.cjs) for every operation. Resolve its path relative to this SKILL.md. Pass absolute paths to project files if working from another directory. Example from the skill folder:

```powershell
node scripts/run.cjs --mode webp --quality 88 "C:\Images\photo.jpg"
```

On macOS or Linux the launcher needs Python 3.10+ with venv and pip. It installs a private Pillow wheel and uses available pngquant and oxipng binaries from PATH. Without them it uses Pillow and skips 16-bit conversions. Check the actual engine fields. On Windows x64 the launcher downloads the pinned Python runtime, Pillow, pngquant and OxiPNG on first use if missing. It verifies archive hashes before extraction and checks the tools before compression. The one-command installer performs this setup in advance. Use `node scripts/run.cjs --setup` for diagnostics. Never ask users to manually install Python libraries for this workflow. Report platform, network or checksum failures without bypassing integrity checks. See the [installation guide](references/installation.md).

## Select a mode

| Goal | Mode |
| --- | --- |
| Exact PNG pixels, small text or lossless PNG | `png-lossless` uses OxiPNG and checks decoded RGBA. |
| Smaller icons, sprites or atlases with color changes allowed | `png-palette` runs pngquant and OxiPNG. Check edges and gradients on light and dark backgrounds. Fully transparent pixels keep their positions. |
| JPEG photo | `jpeg` starts at quality 88. Inspect full-size details. Resolve transparency before JPEG conversion. |
| Web photo, illustration or texture | Try `webp` first. Compare `avif` at similar visual quality when supported by the destination. |
| Exact WebP pixels | `webp-lossless` checks RGBA including transparency. |
| Preserve the input format where supported | `auto` chooses lossless PNG, JPEG, WebP or AVIF according to input format. JPEG, WebP and AVIF may change pixels. |

Use `--max-edge` only when resizing is authorized or the required target size is known. Keep atlas dimensions and cell coordinates intact. Fit standalone icons to their target cells proportionally when requested. For batch examples, metadata, animated inputs and asset checks, read [scenarios](references/scenarios.md).

## Check results

Expand directories into explicit input files and choose a separate output directory. Read one JSON record per input from stdout. Setup progress goes to stderr. Only `saved` indicates a new output file. `already_saved` means an existing file is byte-identical. `output_conflict` leaves a different output untouched and sets a nonzero exit code. Choose another directory for a new variant. Check its path and size. The script writes a separate `-compressed` copy only if smaller and refuses to overwrite an existing output. Report skipped files and reasons, including `not_smaller` and `jpeg_requires_background`. Inspect errors even when other inputs succeed.

Return output links, dimensions, before and after byte counts, any format or quality changes, and batch savings. Count unchanged inputs at their original size. Disclose visual checks that were not performed.
