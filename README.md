# Focus Proof

**Compare photo exports and JPEG compression at the same zoom level.** Focus Proof is a Windows desktop app for photographers preparing images for Instagram. Change the resize filter or sharpening, move the divider across fine detail, and save the version you prefer.

[Petunjuk Bahasa Indonesia](docs/guide-id.md) · [Build and tests](docs/build.md) · [Changelog](CHANGELOG.md)

![Focus Proof showing a side-by-side comparison of a JPEG export and a Spectrum recompression using a synthetic detail pattern](docs/interface.png)

## Run on Windows

1. Download the repository ZIP and extract it to a writable folder. Keep the folder structure intact.
2. Double-click **Start.cmd**. The first run needs internet access. The launcher looks for [uv](https://docs.astral.sh/uv/), runs Astral’s PowerShell installer in the local `.tools` folder if needed, and sets up Python 3.12 with dependencies in `.venv`.
3. Drop a photo onto the canvas. Choose **Export vs Spectrum** to check a feed export or **Source vs Spectrum** to isolate JPEG encoding at full resolution.

The target is Windows 11 x64. A compiled encoder is included. Photo processing runs locally on the CPU. The app does not sign in to Instagram or upload photos.

### Manual setup with uv

If you prefer to install dependencies yourself, open PowerShell in the extracted folder with uv installed.

```powershell
uv venv --python 3.12
uv pip install --python .venv\Scripts\python.exe -r requirements.txt
.venv\Scripts\python.exe app.py
```

## Compare a photo

Choose **Side by side**, **Vertical** or **Horizontal**. A is on the left or top. B is on the right or bottom. Zoom with the wheel, drag to pan, or move the divider. Double-click to switch between Fit and 100%.

| Mode | A | B |
| --- | --- | --- |
| Export vs Spectrum | Export JPEG | Local Spectrum recompression of A |
| Source vs Spectrum | Full-size source | One Spectrum encode at source dimensions |
| Resized vs Export | Resized pixels | Sharpened JPEG export |
| Export vs JPEG simulation | Export JPEG | Adjustable Pillow JPEG recompression, 4:2:0 |
| Export vs matched JPEG | Export JPEG | Local encode using a reference JPEG’s quantization tables and sampling |
| Export vs IG copy | Export JPEG | Loaded Instagram copy |
| Source vs IG copy | Full-size source | Loaded Instagram copy |

**Ctrl+S** saves the regular export in export modes. In **Source vs Spectrum**, it saves B directly without a second encode. Saving is disabled in **Source vs IG copy**.

### What Spectrum measures

The native encoder uses three compression methods from Meta’s public Spectrum project with MozJPEG 3.3.1. The Android and iOS profiles select different encoder flags. Both use the same bundled library. Quality 75 is the Spectrum default. Instagram’s server settings are unknown.

For a real comparison, open the exact file you uploaded, load the corresponding image served by Instagram with **IG copy**, then select **Source vs IG copy**. Use matching dimensions and crop. The viewer scales mismatched references to fit, which can change perceived detail.

## Prepare a feed export

- Start with Lanczos 3 and Portrait. Inspect eyelashes, hair edges and fabric at 100%. Reduce fine detail or increase halo protection if outlines appear.
- Choose a fixed crop or **Original / Fit**. Fit preserves the full frame within 1080 × 1440 without padding or upscaling. A 4000 × 6000 portrait becomes 960 × 1440. Instagram may crop unusual aspect ratios.
- Use SDR JPEG, PNG, WebP or RGB TIFF. Develop RAW files first. The app applies EXIF orientation and converts supported ICC profiles to sRGB. Transparency is flattened onto white.
- Regular exports are sRGB JPEG 4:4:4 without original EXIF. Direct Spectrum output omits the ICC profile. Input is limited to 90 MP, with a 65,000-pixel limit per side for Spectrum. Full-resolution comparisons can require substantial memory.

## Development

The Qt interface lives in [app.py](app.py). [engine.py](engine.py) handles resampling, sharpening and comparisons. [spectrum_worker.py](spectrum_worker.py) passes RGB pixels to the native encoder. See the [build guide](docs/build.md) to rebuild the DLL or run the test suite.

## License

Copyright (C) 2026 Focus Proof contributors. The original project code is licensed under the [GNU General Public License version 3 only](LICENSE) (GPL-3.0-only), without warranty. Third-party components retain their respective licenses. See [third-party notices](THIRD_PARTY_NOTICES.md).

This software is based in part on the work of the Independent JPEG Group.

Focus Proof is an independent project and is not affiliated with Meta or Instagram.
