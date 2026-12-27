# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Focus Proof contributors
import os, time, tempfile

os.environ["QT_QPA_PLATFORM"] = "offscreen"
from pathlib import Path
from app import Window, STYLE, QApplication, QFileDialog
import engine as e
from PIL import Image

app = QApplication([])
app.setStyleSheet(STYLE)
win = Window()
win.show()


def ready():
    end = time.monotonic() + 40
    while time.monotonic() < end:
        app.processEvents()
        if not win.job and not win.timer.isActive() and not win.waiting:
            assert win.save.isEnabled() or (
                win.mode.currentIndex() == 4 and win.view.images
            ), win.info.text()
            return
        time.sleep(0.01)
    raise RuntimeError("Timed out")


with tempfile.TemporaryDirectory() as td:
    path = Path(td)
    im = Image.effect_mandelbrot((1080, 1440), (-2, -1.2, 0.8, 1.2), 100).convert("RGB")
    im.save(path / "source.jpg", quality=95, subsampling=0, icc_profile=e.ICC)
    im.save(path / "copy.jpg", quality=74, subsampling=2)
    win.openFile(0, str(path / "source.jpg"))
    ready()
    assert win.mode.currentIndex() == 5 and "Spectrum Q75" in win.info.text()
    win.openFile(1, str(path / "copy.jpg"))
    ready()
    assert win.ref[1]["subsampling"] == 2
    for i in range(7):
        win.mode.setCurrentIndex(i)
        ready()
        for j in range(3):
            win.group.button(j).click()
            assert win.view.mode == j
            assert not win.grab().isNull()
        if i == 4:
            assert win.data is None and len(win.view.images) == 2
            continue
        out = path / "out.jpg"
        QFileDialog.getSaveFileName = lambda *a: (str(out), "")
        win.export()
        assert out.read_bytes() == win.data
        assert e.read(out)[1]["subsampling"] == 0
        assert Image.open(out).size == (1080, 1440)
        if i == 3:
            enc, _ = e.jpeg(e.read(out)[0], **win.ref[1])
            (path / "match.jpg").write_bytes(enc)
            assert e.read(path / "match.jpg")[1] == win.ref[1]
    win.mode.setCurrentIndex(6)
    win.sq.setValue(63)
    win.sampling.setCurrentIndex(1)
    ready()
    assert win.exportBox.isHidden() and "Q63" in win.info.text()
    assert win.view.images[0].pixelColor(23, 44).getRgb()[:3] == win.src.getpixel(
        (23, 44)
    )
    assert win.data == e.spectrum(win.src, 63, win.profile.currentText(), 1)[0]
    win.mode.setCurrentIndex(0)
    for i in range(4):
        win.method.setCurrentIndex(i)
        win.size.setCurrentIndex(i)
        ready()
        assert win.view.images[0].height() == list(e.SIZES.values())[i]
    for i in range(60):
        win.fine.setValue(i)
    ready()
    assert win.view.images[0] != win.view.images[1]
    print(
        "PASS: comparisons, views, export bytes, JPEG sampling and tables, filters, sliders"
    )
sample = Image.effect_mandelbrot((271, 355), (-2, -1.2, 0.8, 1.2), 100).convert("RGB")
for profile in e.PROFILES:
    for sampling in (0, 1):
        results = []
        for quality in (10, 75, 95):
            payload, decoded = e.spectrum(sample, quality, profile, sampling)
            jpeg = Image.open(e.BytesIO(payload))
            assert jpeg.size == sample.size
            assert bool(jpeg.info.get("progressive")) == ("iOS" not in profile)
            assert e.JpegImagePlugin.get_sampling(jpeg) == sampling * 2
            results.append(payload)
        assert len(set(results)) == 3
print("PASS: Spectrum presets, sampling, progressive scans and quality levels")

for dims, expected in [
    ((1600, 2400), (960, 1440)),
    ((3200, 800), (1080, 270)),
    ((360, 270), (360, 270)),
]:
    src = Image.new("RGB", dims, (210, 206, 180))
    base, out, raw, _ = e.render(
        src, None, ["Original / Fit", "Lanczos 3", 0, 100, 48, 16, 90, 95, 0, 80]
    )
    assert out.size == expected and base.size == expected
    assert all(low > 150 for low, high in out.getextrema())
print("PASS: no padded pixels for portrait, panorama or small file")
large = (
    Image.effect_mandelbrot((600, 400), (-2, -1.2, 0.8, 1.2), 100)
    .resize((6000, 4000))
    .convert("RGB")
)
a, b, data, note = e.render(
    large,
    None,
    ["Portrait   3:4", "Box", 100, 100, 150, 100, 0, 65, 6, 75, "Android defaults", 0],
)
assert a is large and a.size == b.size == Image.open(e.BytesIO(data)).size
print("PASS: 24 MP source bypasses crop, resampling and export controls", note)
