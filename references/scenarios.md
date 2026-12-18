**English** | [Русский](scenarios.ru.md) · [Project Orchestrator](../README.md)

# Examples and checks

Run these PowerShell examples from the skill folder. Replace the sample paths with your own.

```powershell
node scripts/run.cjs --mode png-palette 'C:\Images\icon.png'
node scripts/run.cjs --mode webp --quality 90 --max-edge 1600 --out-dir 'C:\Images\web' 'C:\Images\photo.jpg'
$files = Get-ChildItem -LiteralPath 'C:\Images\icons' -File -Filter '*.png' | Select-Object -ExpandProperty FullName
node scripts/run.cjs --mode png-palette --out-dir 'C:\Images\optimized' $files
```

## Compare candidates

Start with `--colors 256` for icons. Compare 192 or 128 if a smaller palette is acceptable. The `--strong` option spends longer optimizing PNG without further pixel changes after quantization. For a byte budget, write each trial to a separate directory and measure its file size. Quality numbers are not comparable across codecs.

Inspect text and thin lines at actual size. For photos, check skin, grain and gradients. Compare transparent edges against light and dark backgrounds. Composite RMSE helps compare variants of one image but may miss local artifacts.

## Protect content

- Supported modes preserve ICC profiles. Re-encoding applies EXIF orientation and drops EXIF/XMP. Check requirements for print, location data and Content Credentials before proceeding. Re-encoding can invalidate signatures and OxiPNG may remove them.
- Use an animation-aware tool for GIF, APNG or WebP animations. Verify frames, durations, loops, transparency and composition. The script skips multiple frames. Handle SVG as vector data.
- Prefer `png-lossless` for 16-bit PNG. For CMYK or RAW, confirm the output profile and conversion method. Keep source files intact.

## Asset pipelines

Preserve atlas dimensions and cell layout. Test palette reduction on icons or color maps. Use lossless compression for fonts, normal maps, masks and data channels unless a change has been validated. Measure the final packaged size separately. Preserve channel order, mipmaps and native container structure. Use the native codec for GPU formats. Work on a separate archive with a backup. Verify entries, native loading and appearance in the target build.
