**English** | [Русский](installation.ru.md) · [Project Orchestrator](../README.md)

# Automatic setup

The [one-command installer](../README.md#installation) runs setup before installing the skill with Skills CLI. The standard Skills CLI copies the files first and the launcher handles setup on the first compression. Both methods share one runtime per Windows user.

## Requirements

Use Windows 10/11 x64 with x64 Node.js 20 or newer, npm with npx, Git and the Windows copies of `curl.exe` and `tar.exe`. The initial download requires internet access. No separate pip, Python installation or PATH changes are needed.

## What gets installed

The [manifest](../scripts/runtime.json) pins download URLs and SHA-256 checksums. The launcher fetches the [embeddable Python 3.14.11 package](https://www.python.org/ftp/python/3.14.11/), [Pillow 12.3.0](https://pypi.org/project/pillow/12.3.0/), [pngquant](https://pngquant.org/) and [OxiPNG 10.2.1](https://github.com/oxipng/oxipng/releases/tag/v10.2.1). These downloads total about 20 MiB. The skill and npm packages are separate.

The launcher verifies each archive before extracting it into a temporary directory. It checks JPEG, zlib, WebP and AVIF support and runs both PNG tools with `--version`. Only a successful setup is moved to `%LOCALAPPDATA%\CodexImageCompression\<manifest-hash>\`. The launcher uses this copy even when system Python is installed. Compression runs locally. A changed manifest creates a new cache directory.

## Check or repair

From the installed skill directory run `node scripts/run.cjs --setup`. It prints the runtime path on success. A working cache needs no network. If setup failed during download, check connectivity and retry. A checksum mismatch requires checking the source and skill version. Keep verification enabled.

For a damaged cache, close running jobs and rename only the affected version directory, then run setup again. When uninstalling, the shared runtime may be removed separately after all projects using it have been retired.
