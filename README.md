**English** | [Русский](README.ru.md)

# Image Compression

Compress images in batches on Windows. The script keeps the originals and saves a copy only when it is smaller.

Install Pillow for Python 3.14. For modes that use pngquant or OxiPNG, place `pngquant/pngquant.exe` and `oxipng/oxipng.exe` under `~/.codex/tools/image-compression/`. See [command examples](references/scenarios.md).

## Installation

Copy the repository contents into `~/.codex/skills/image-compression/`, keeping the directory structure intact. Start a new Codex session.

## Example

> `$image-compression` Convert PNG icons in ./icons to lossless WebP and report skipped files.

[Skill instructions (in Russian)](SKILL.md)
