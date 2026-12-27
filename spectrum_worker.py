# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Focus Proof contributors
"""Only fixed-size RGB data goes to native code. No user file parsing here."""

import sys, ctypes as ct
from pathlib import Path


def encode(data, w, h, q, flags):
    if not (
        0 < w <= 65000
        and 0 < h <= 65000
        and w * h <= 90000000
        and len(data) == 3 * w * h
        and 10 <= q <= 95
        and flags in (11, 43, 1, 33, 15, 47)
    ):
        raise ValueError("Invalid RGB dimensions or encoder settings")
    path = (
        Path(__file__).resolve().parent
        / "native"
        / ("spectrum.dll" if sys.platform == "win32" else "spectrum.so")
    )
    lib = ct.CDLL(str(path))
    lib.fp_encode.argtypes = [
        ct.c_char_p,
        ct.c_int,
        ct.c_int,
        ct.c_int,
        ct.c_int,
        ct.POINTER(ct.c_void_p),
    ]
    lib.fp_encode.restype = ct.c_int
    lib.fp_free.argtypes = [ct.c_void_p]
    lib.fp_free.restype = None
    ptr = ct.c_void_p()
    size = lib.fp_encode(data, w, h, q, flags, ct.byref(ptr))
    if size <= 0 or not ptr:
        raise RuntimeError(f"Spectrum encoder error {size}")
    try:
        return ct.string_at(ptr, size)
    finally:
        lib.fp_free(ptr)


if __name__ == "__main__":
    sys.stdout.buffer.write(encode(sys.stdin.buffer.read(), *map(int, sys.argv[1:])))
