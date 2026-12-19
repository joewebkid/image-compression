from __future__ import annotations

import argparse
import io
import json
import os
from pathlib import Path
import subprocess
import shutil
import tempfile

from PIL import Image, ImageChops, ImageOps, ImageStat

DEFAULT_TOOLS = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex") / "tools" / "image-compression"
TOOL_ROOT = Path(os.environ.get("IMAGE_COMPRESSION_TOOLS") or DEFAULT_TOOLS)
PNGQUANT = TOOL_ROOT / "pngquant" / "pngquant.exe"
OXIPNG = TOOL_ROOT / "oxipng" / "oxipng.exe"
if os.name != "nt":
    PNGQUANT = shutil.which("pngquant")
    OXIPNG = shutil.which("oxipng")
MODES = ("auto", "png-lossless", "png-palette", "jpeg", "webp", "webp-lossless", "avif")
EXTENSIONS = {"png-lossless": ".png", "png-palette": ".png", "jpeg": ".jpg",
              "webp": ".webp", "webp-lossless": ".webp", "avif": ".avif"}

def command(args):
    result = subprocess.run([str(arg) for arg in args], capture_output=True, check=False)
    if result.returncode:
        reason = (result.stderr or result.stdout).decode("utf-8", errors="replace").strip()
        raise RuntimeError(f"{Path(args[0]).name} exited {result.returncode}: {reason}")

def optimize_png(path, strong):
    if not OXIPNG:
        return
    flags = ["-o", "4", "--zopfli"] if strong else ["-o", "3"]
    command([OXIPNG, *flags, "--quiet", "--", path])

def zero_mask(alpha):
    return alpha.point(lambda value: 255 if value == 0 else 0)

def palette_png(image, work, destination, colors, profile):
    quantizer_input = work / "input.png"
    palette_output = work / "palette.png"
    image.save(quantizer_input, "PNG", compress_level=1)
    if not PNGQUANT:
        image.quantize(colors=colors-1, method=Image.Quantize.FASTOCTREE).save(palette_output, "PNG")
    else:
        command([PNGQUANT, "--quiet", "--speed", "1", "--strip", "--nofs",
             "--output", palette_output, str(colors - 1), "--", quantizer_input])
    with Image.open(palette_output) as encoded:
        assert encoded.mode == "P"
        rgb = encoded.getpalette()
        count = len(rgb) // 3
        alpha = encoded.info.get("transparency", b"")
        if isinstance(alpha, int):
            alpha = bytes(0 if i == alpha else 255 for i in range(count))
        alpha = bytearray(alpha + bytes([255]) * (count - len(alpha)))
        indexes = bytearray(encoded.tobytes())
    rgba = image.tobytes()
    zeros = {i for i, a in enumerate(alpha) if a == 0}
    zero = min(zeros, default=count)
    needs_zero = False
    affected = weight = 0
    weighted_rgb = [0, 0, 0]
    for i, index in enumerate(indexes):
        offset = i * 4
        a = rgba[offset + 3]
        if a == 0:
            indexes[i] = zero
            needs_zero = True
        elif index in zeros:
            indexes[i] = count
            affected += 1
            weight += a
            for channel in range(3):
                weighted_rgb[channel] += a * rgba[offset + channel]
    if affected:
        rgb.extend(round(component / weight) for component in weighted_rgb)
        alpha.append(max(1, round(weight / affected)))
    elif needs_zero and not zeros:
        rgb.extend([0, 0, 0])
        alpha.append(0)
    for i in zeros:
        rgb[i*3:i*3+3] = [0, 0, 0]
    result = Image.frombytes("P", image.size, bytes(indexes))
    result.putpalette(rgb)
    result.save(destination, "PNG", optimize=True, transparency=bytes(alpha), icc_profile=profile)

def measure(reference, result):
    scores = {}
    for bg in ("black", "white"):
        solid = Image.new("RGBA", reference.size, bg)
        left = Image.alpha_composite(solid, reference).convert("RGB")
        right = Image.alpha_composite(solid, result).convert("RGB")
        rms = ImageStat.Stat(ImageChops.difference(left, right)).rms
        scores[bg] = round((sum(channel*channel for channel in rms)/3)**0.5, 3)
    return scores

def process(path, args):
    source_size = path.stat().st_size
    with Image.open(path) as source:
        original_format = source.format
        mode = args.mode
        if mode == "auto":
            mode = {"PNG":"png-lossless", "JPEG":"jpeg", "WEBP":"webp", "AVIF":"avif"}.get(original_format)
        info = {"input":str(path), "original_format":original_format, "mode":mode,
                "original_bytes":source_size, "original_dimensions":source.size}
        if getattr(source, "n_frames", 1) != 1:
            return {**info, "status":"skipped_multiframe"}
        if mode is None:
            return {**info, "status":"needs_explicit_output_format"}
        directly_optimize = bool(OXIPNG) and mode == "png-lossless" and original_format == "PNG" and not args.max_edge
        if directly_optimize:
            image = source.copy()
        else:
            if source.mode not in ("1","L","LA","P","RGB","RGBA"):
                return {**info, "status":"requires_color_conversion"}
            if original_format == "PNG":
                with path.open("rb") as f:
                    if f.read(25)[24] > 8:
                        return {**info, "status":"requires_16_bit_workflow"}
            image = ImageOps.exif_transpose(source)
        profile = image.info.get("icc_profile")
    gray = image.mode in ("1","L","LA")
    if profile and gray and not directly_optimize and mode not in ("jpeg","png-lossless"):
        return {**info, "status":"requires_gray_profile_conversion"}
    if args.max_edge:
        # Indexed images must be expanded to use interpolating resampling.
        if image.mode == "P" or "transparency" in image.info:
            image = image.convert("RGBA")
        elif image.mode == "1":
            image = image.convert("L")
        image.thumbnail((args.max_edge, args.max_edge), Image.Resampling.LANCZOS)
    expected = image.convert("RGBA")
    min_alpha = expected.getchannel("A").getextrema()[0]
    with tempfile.TemporaryDirectory(prefix="image-compression-") as temp:
        work = Path(temp)
        candidate = work / ("result" + EXTENSIONS[mode])
        if mode == "png-lossless":
            if directly_optimize:
                command([OXIPNG, "-o", "4" if args.strong else "3",
                         *(["--zopfli"] if args.strong else []), "--quiet", "--out", candidate, "--", path])
            else:
                encoded = image if image.mode in ("L","LA","RGB","RGBA") else expected
                encoded.save(candidate, "PNG", optimize=True, icc_profile=profile)
                optimize_png(candidate, args.strong)
        elif mode == "png-palette":
            palette_png(expected, work, candidate, args.colors, profile)
            optimize_png(candidate, args.strong)
        elif mode == "jpeg":
            if min_alpha != 255:
                return {**info, "status":"jpeg_requires_background"}
            rgb = image.convert("L" if gray else "RGB")
            rgb.save(candidate, "JPEG", quality=args.quality or 88, optimize=True, progressive=True, icc_profile=profile)
        elif mode in ("webp", "webp-lossless"):
            lossless = mode == "webp-lossless"
            quality = (100 if args.strong else 80) if lossless else 88
            expected.save(candidate, "WEBP", quality=args.quality or quality,
                          method=4 if lossless and not args.strong else 6,
                          lossless=lossless, alpha_quality=100, exact=True, icc_profile=profile)
        else:
            expected.save(candidate, "AVIF", quality=args.quality or 67, speed=5, icc_profile=profile)
        encoded = candidate.read_bytes()
    with Image.open(io.BytesIO(encoded)) as f:
        f.verify()
    with Image.open(io.BytesIO(encoded)) as f:
        result = f.convert("RGBA")
        if profile and f.info.get("icc_profile") != profile:
            raise RuntimeError("Color profile differs from source")
    if result.size != expected.size:
        raise RuntimeError("Unexpected output dimensions")
    before_alpha, after_alpha = expected.getchannel("A"), result.getchannel("A")
    alpha_delta = sum(ImageChops.difference(before_alpha, after_alpha).histogram()[1:])
    if mode in ("png-lossless", "webp-lossless") and result.tobytes() != expected.tobytes():
        raise RuntimeError("Lossless round trip changed pixels")
    if mode == "webp" and alpha_delta:
        raise RuntimeError("WebP changed the alpha channel")
    if mode in ("png-palette","avif") and zero_mask(before_alpha).tobytes() != zero_mask(after_alpha).tobytes():
        raise RuntimeError("Fully transparent pixels moved")
    result_info = {**info, "png_optimizer": "oxipng" if OXIPNG else "pillow",
                   "palette_engine": "pngquant" if PNGQUANT else "pillow", "candidate_bytes":len(encoded), "dimensions":result.size,
                   "alpha_pixels_changed":alpha_delta, "color_rmse":measure(expected,result)}
    if len(encoded) >= source_size:
        return {**result_info, "status":"not_smaller"}
    output = (args.out_dir or path.parent) / (path.stem + "-compressed" + EXTENSIONS[mode])
    output.parent.mkdir(parents=True, exist_ok=True)
    try:
        with output.open("xb") as file:
            file.write(encoded)
    except FileExistsError:
        if not output.is_symlink() and output.is_file() and output.stat().st_size == len(encoded) and output.read_bytes() == encoded:
            return {**result_info, "status":"already_saved", "output":str(output)}
        return {**result_info, "status":"output_conflict", "output":str(output)}
    return {**result_info, "status":"saved", "output":str(output),
            "saved_pct":round((1-len(encoded)/source_size)*100,2)}

def main():
    parser = argparse.ArgumentParser(description="Compress images locally and keep the source files.")
    parser.add_argument("inputs", nargs="+", type=Path)
    parser.add_argument("--out-dir", type=Path)
    parser.add_argument("--mode", choices=MODES, default="auto")
    parser.add_argument("--colors", type=int, default=256)
    parser.add_argument("--quality", type=int)
    parser.add_argument("--max-edge", type=int)
    parser.add_argument("--strong", action="store_true")
    args = parser.parse_args()
    if not 3 <= args.colors <= 256:
        parser.error("--colors must be between 3 and 256")
    if args.quality is not None and not 1 <= args.quality <= 100:
        parser.error("--quality must be between 1 and 100")
    if args.max_edge is not None and args.max_edge <= 0:
        parser.error("--max-edge must be positive")
    errors = 0
    for path in args.inputs:
        try:
            result = process(path.resolve(strict=True), args)
        except (OSError, ValueError, RuntimeError) as exc:
            result = {"input":str(path), "status":"error", "reason":str(exc)}
            errors += 1
        if result["status"] == "output_conflict":
            errors += 1
        print(json.dumps(result), flush=True)
    return int(errors > 0)

if __name__ == "__main__":
    raise SystemExit(main())
