[English](README.md) | **Русский**

# Image Compression

Локальное сжатие фотографий, скриншотов и прозрачных иконок в Codex. Исходники сохраняются. Новая копия записывается только при уменьшении размера файла.

## Единый установщик

[Выберите один способ установки](https://github.com/joewebkid/codex-skills/blob/main/README.ru.md). Git, Codex CLI, Node.js 22.16+.

```sh
npx github:joewebkid/codex-skills install image-compression --ru
npx github:joewebkid/codex-skills setup image-compression --ru
```

Выполните `setup image-compression` или запустите первое сжатие. Windows x64 загрузит инструменты. На Linux/macOS для Pillow нужны Python 3.10+ и venv.

## Установка

Если уже есть Git и 64-разрядный Node.js 20 или новее, выполните в корне проекта одну команду.

```sh
npx github:joewebkid/image-compression
```

Для всех проектов добавьте в конце `-g`. Установщик подготовит отдельную копию Python, Pillow, pngquant и OxiPNG, затем установит навык для Codex. Для первой загрузки нужен интернет. На Windows x64 вручную настраивать Python не придётся. На Unix используется Pillow, системные PNG-утилиты необязательны.

Если вы пользуетесь Skills CLI, можно выбрать второй вариант. Он устанавливает навык сразу, а инструменты загрузятся автоматически при первом сжатии. Достаточно одного способа.

```sh
npx skills add joewebkid/image-compression -a codex
```

## Как попробовать

Откройте новую сессию Codex и отправьте запрос.

> `$image-compression` Сожми PNG из ./icons без изменения пикселей. Сохрани уменьшенные копии в ./optimized и покажи общую экономию места.

| Задача | Режим |
| --- | --- |
| Сохранить точные пиксели PNG | `png-lossless` |
| Сократить палитру иконок и сохранить полностью прозрачные области | `png-palette` |
| Оптимизировать фотографии или графику для сайта | `jpeg`, `webp`, `avif` |
| Сохранить точные пиксели WebP | `webp-lossless` |
| Выбрать режим по входному формату | `auto` |

[Установка и решение проблем](references/installation.ru.md) · [Примеры и проверки](references/scenarios.ru.md) · [Инструкции навыка на английском](SKILL.md)
