**English** | [Русский](README.ru.md)

# Image Compression

Compress photos, screenshots and transparent icons locally in Codex. Keep the originals and save a separate copy only when it is smaller.

## Shared installer

[Choose one installation method](https://github.com/joewebkid/codex-skills). Git, Codex CLI, Node.js 22.16+.

```sh
npx github:joewebkid/codex-skills install image-compression --en
npx github:joewebkid/codex-skills setup image-compression --en
```

Run `setup image-compression` or compress once. Windows x64 downloads tools. Linux/macOS require Python 3.10+ and venv for Pillow.

## Installation

With Git and x64 Node.js 20+ installed, run this from your project root.

```sh
npx github:joewebkid/image-compression
```

Append `-g` for all projects. The installer prepares a private Python runtime, Pillow, pngquant and OxiPNG, then installs the Codex skill. The first run needs internet access. On Windows x64 no manual Python setup is required. On Unix the installer uses Pillow with optional system PNG tools.

Already using Skills CLI? This alternative installs the skill now and prepares the same tools automatically on first use. Choose one method.

```sh
npx skills add joewebkid/image-compression -a codex
```

## Try it

Start a new Codex session and ask:

> `$image-compression` Compress the PNG files in ./icons without changing pixels. Save smaller copies in ./optimized and report the total savings.

| Goal | Mode |
| --- | --- |
| Keep PNG pixels exact | `png-lossless` |
| Reduce icon colors while preserving fully transparent areas | `png-palette` |
| Optimize photos or web assets | `jpeg`, `webp`, `avif` |
| Keep WebP pixels exact | `webp-lossless` |
| Choose by input format | `auto` |

[Setup and troubleshooting](references/installation.md) · [Examples and checks](references/scenarios.md) · [Skill instructions](SKILL.md)
