# Third-party notices

The [project license](LICENSE) covers the original Focus Proof code. Preserve the following upstream notices with distributions.

## Spectrum

Copyright (c) Facebook, Inc. and its affiliates. [MIT license](licenses/Spectrum-LICENSE).

The files under [native/upstream](native/upstream/) come from [Spectrum commit 9c6aadde](https://github.com/facebookincubator/spectrum/tree/9c6aadde17f6d36557f9531104de0472b2cef7ac). The C++ files are from cpp/spectrum and its plugins/jpeg subdirectory. The configuration headers and CMake source list come from androidLibs/third-party/mozjpeg/override. The [build guide](docs/build.md) describes the extracted methods and the generated header adjustment. The native adapter is part of Focus Proof.

## MozJPEG and libjpeg-turbo

This software is based in part on the work of the Independent JPEG Group.

The bundled native encoder links the encoding components of [MozJPEG v3.3.1](https://github.com/mozilla/mozjpeg/tree/f154ccc091cbc22141cdfd531e5ad1fdc5bc53c7). The complete [source archive](vendor/mozjpeg-3.3.1.zip) is included unchanged. The build selects a subset of its source files and supplies separate configuration headers. Upstream license texts and notices are preserved in the archive.

- [Independent JPEG Group README](licenses/README.ijg)
- [libjpeg-turbo license terms](licenses/MozJPEG-LICENSE.md)
- [MozJPEG project notes](licenses/README-mozilla.txt)

## Separately installed tools and packages

The repository does not bundle the Python environment, Qt runtime, uv or Zig. Review the terms for the installed versions before redistributing a packaged environment.

| Component | Use | Upstream information |
| --- | --- | --- |
| Python | Runtime | [PSF](https://docs.python.org/3/license.html) |
| PySide6 Essentials and Shiboken6 | Desktop UI and bindings | [Qt for Python](https://doc.qt.io/qtforpython-6/licenses.html) |
| NumPy | Pixel operations | [NumPy license](https://numpy.org/doc/stable/license.html) |
| Pillow | Image decoding, color and export | [Pillow license](https://pillow.readthedocs.io/en/stable/about.html#license) |
| uv | Environment setup | [Astral](https://github.com/astral-sh/uv) |
| Zig | Windows cross-compilation | [Zig license](https://github.com/ziglang/zig/blob/0.13.0/LICENSE) |
