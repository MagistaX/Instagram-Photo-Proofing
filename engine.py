# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Focus Proof contributors
from PIL import Image, ImageOps, ImageCms, ImageFilter, JpegImagePlugin
from io import BytesIO
import numpy as np

SRGB = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB"))
ICC = SRGB.tobytes()
FILTERS = {
    "Lanczos 3": Image.Resampling.LANCZOS,
    "Bicubic": Image.Resampling.BICUBIC,
    "Box": Image.Resampling.BOX,
    "Bilinear": Image.Resampling.BILINEAR,
}
SIZES = {
    "Portrait   3:4": 1440,
    "Portrait   4:5": 1350,
    "Square   1:1": 1080,
    "Landscape   3:2": 720,
    "Landscape   1.91:1": 566,
    "Original / Fit": 0,
}


def read(path):
    with Image.open(path) as src:
        if src.width * src.height > 90000000:
            raise ValueError("Input exceeds 90 MP.")
        profile = None
        if src.format == "JPEG" and src.mode == "RGB":
            sampling = JpegImagePlugin.get_sampling(src)
            tables = getattr(src, "quantization", {})
            if (
                sampling in (0, 1, 2)
                and set(tables) == {0, 1}
                and [l[3] for l in src.layer] == [0, 1, 1]
            ):
                profile = dict(qtables=tables, subsampling=sampling)
        icc = src.info.get("icc_profile")
        im = ImageOps.exif_transpose(src)
        if "A" in im.getbands() or "transparency" in im.info:
            rgba = im.convert("RGBA")
            im = Image.new("RGB", rgba.size, "white")
            im.paste(rgba, mask=rgba.getchannel("A"))
        if icc:
            im = ImageCms.profileToProfile(
                im, ImageCms.ImageCmsProfile(BytesIO(icc)), SRGB, outputMode="RGB"
            )
        else:
            im = im.convert("RGB")
        im.info.clear()
        return im, profile


def resize(im, size, method, x, y):
    h = SIZES[size]
    if h:
        return ImageOps.fit(
            im, (1080, h), method=FILTERS[method], centering=(x / 100, y / 100)
        )
    scale = min(1080 / im.width, 1440 / im.height, 1)
    dims = tuple(max(1, round(v * scale)) for v in im.size)
    return im.resize(dims, FILTERS[method])


def enhance(im, fine, mid, protect):
    if not (fine or mid):
        return im
    lum = im.convert("L")
    plane = lambda p: np.asarray(p, dtype=np.float32)
    y = plane(lum)
    a = plane(lum.filter(ImageFilter.GaussianBlur(0.75)))
    b = plane(lum.filter(ImageFilter.GaussianBlur(2.0)))
    delta = (fine * (y - a) + mid * (a - b)) * 0.01
    lo = plane(lum.filter(ImageFilter.MinFilter(3)))
    hi = plane(lum.filter(ImageFilter.MaxFilter(3)))
    delta *= np.clip((hi - lo - 2) / 14, 0, 1)
    safe = np.clip(delta, lo - y - 1, hi - y + 1)
    delta += (safe - delta) * (protect / 100)
    rgb = plane(im)
    rgb += np.clip(delta, -32, 32)[:, :, None]
    return Image.fromarray(np.clip(np.rint(rgb), 0, 255).astype("uint8"))


def jpeg(im, **options):
    stream = BytesIO()
    im.save(stream, "JPEG", icc_profile=ICC, optimize=True, **options)
    data = stream.getvalue()
    with Image.open(BytesIO(data)) as dec:
        return data, dec.convert("RGB")


def render(src, ref, settings):
    size, method, x, y, fine, mid, protect, q, mode, simq, *extra = settings
    if mode == 6:
        profile, sampling = extra
        enc, b = spectrum(src, simq, profile, sampling)
        return (
            src,
            b,
            enc,
            f"Spectrum Q{simq}    {len(enc) / 1024:.0f} KB    "
            + ("4:4:4" if sampling == 0 else "4:2:0"),
        )
    if mode == 4:
        other = ref[0]
        if src.size != other.size:
            return (
                src,
                ImageOps.pad(other, src.size, method=Image.Resampling.LANCZOS),
                None,
                "Reference scaled to fit • Check crop alignment",
            )
        return src, other, None, ""
    base = resize(src, size, method, x, y)
    data, out = jpeg(enhance(base, fine, mid, protect), quality=q, subsampling=0)
    note = ""
    if mode == 0:
        a, b = base, out
    elif mode == 5:
        profile, sampling = extra
        enc, b = spectrum(out, simq, profile, sampling)
        a = out
        note = f"   •   Spectrum Q{simq}   {len(enc) / 1024:.0f} KB   •   " + (
            "4:4:4" if sampling == 0 else "4:2:0"
        )
    elif mode == 2:
        a, b = out, ref[0]
        if b.size != a.size:
            note = f"Reference {b.width} × {b.height} scaled to fit"
            if abs(b.width / b.height / (a.width / a.height) - 1) > 0.002:
                note += " • Different aspect ratio"
            b = ImageOps.pad(b, a.size, method=Image.Resampling.LANCZOS)
    else:
        options = ref[1] if mode == 3 else dict(quality=simq, subsampling=2)
        enc, b = jpeg(out, **options)
        a = out
        note = f"Estimated JPEG {len(enc) / 1024:.0f} KB"
    return a, b, data, note


PROFILES = {
    "Android defaults": 11,
    "iOS settings": 1,
    "Android + scan optimization": 15,
}


def spectrum(im, q, profile, sampling):
    from pathlib import Path
    import subprocess, sys

    flags = PROFILES[profile] | (32 if sampling == 0 else 0)
    command = [
        sys.executable,
        str(Path(__file__).with_name("spectrum_worker.py")),
        str(im.width),
        str(im.height),
        str(q),
        str(flags),
    ]
    result = subprocess.run(
        command,
        input=im.tobytes(),
        capture_output=True,
        timeout=240,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    if result.returncode:
        raise RuntimeError(
            "Spectrum failed (%s). %s"
            % (result.returncode, result.stderr.decode(errors="replace").strip()[-220:])
        )
    with Image.open(BytesIO(result.stdout)) as dec:
        if dec.size != im.size or dec.format != "JPEG":
            raise ValueError("Invalid Spectrum output")
        return result.stdout, dec.convert("RGB")
