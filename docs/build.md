# Building the native encoder

The Windows release includes a 64-bit DLL. Rebuilding is optional. The instructions below run on Linux x86-64 with Python 3.12, uv, GCC and G++ installed. Start in the repository root.

## Prepare the sources

The complete upstream MozJPEG 3.3.1 archive is included. Extract it to a clean directory. Do not run its configure script, which would generate competing configuration headers.

```sh
echo 'cb0a32a67fd60ebe4a37eaddb95ea4940b97c68139ed93c7337505dc63c4d0bd  vendor/mozjpeg-3.3.1.zip' | sha256sum -c -
python3 -m zipfile -e vendor/mozjpeg-3.3.1.zip native/build-src
```

## Build for Windows x64

This replaces the bundled DLL in your working tree. The first run downloads Zig through uv.

```sh
uv run --no-project --python 3.12 --with ziglang==0.13.0 python native/build.py native/build-src/mozjpeg-3.3.1 windows
objdump -p native/spectrum.dll | grep fp_
```

The two exported functions are `fp_encode` and `fp_free`. A rebuild can have a different checksum. The included v0.3 Windows binary has SHA-256 `040dee746d9a3da230c8d9256ef7696a93842b35a94ea0fc1bfe08c345171a3a`.

## Build and test on Linux

```sh
uv venv --python 3.12
uv pip install -r requirements.txt
.venv/bin/python native/build.py native/build-src/mozjpeg-3.3.1 linux
.venv/bin/python -m tests.test_app
```

The Linux build writes `native/spectrum.so`. The tests use Qt offscreen and synthetic images. They exercise all seven comparisons, three layouts, export bytes, quantization tables, subsampling, progressive encoding, aspect ratios and a 24 MP source. The Windows workflow runs the same suite against the bundled DLL. In Windows PowerShell, run `.venv\Scripts\python.exe -m tests.test_app` after installation.

## How the native code fits together

- `native/build.py` reads the Spectrum Android source list and configuration in `native/upstream/`, adjusts pointer size detection in the generated header, and compiles the portable encoder without SIMD.
- It extracts three methods from `LibJpegCompressor.cpp` into a generated include. These are `ensureReadyForWriteScanline`, `finishIfLastScanlineWritten` and `internalWriteScanline`.
- `native/bridge.cpp` supplies a narrow RGB interface, memory destination, configuration flags, and error handling. The bundled upstream CMake file is input data for the build script.
- `spectrum_worker.py` runs encoding in a subprocess. The full Spectrum framework and Instagram server processing are outside this build. See [third-party notices](../THIRD_PARTY_NOTICES.md).
