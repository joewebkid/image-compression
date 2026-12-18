[English](README.md) | **Русский**

# Image Compression

Пакетная оптимизация изображений для Windows. Скрипт сохраняет оригиналы и записывает копию, только если она меньше.

 Установите Pillow в Python 3.14. Для режимов pngquant и OxiPNG разместите pngquant/pngquant.exe и oxipng/oxipng.exe в ~/.codex/tools/image-compression/. Примеры есть в [references/scenarios.md](references/scenarios.md).

## Установка

Скопируйте содержимое репозитория в `~/.codex/skills/image-compression/`, сохранив структуру каталогов. Откройте новую сессию Codex.

## Пример

> `$image-compression` Конвертируй PNG-иконки из ./icons в WebP без потерь и перечисли пропущенные файлы.

[Инструкции навыка](SKILL.md)
