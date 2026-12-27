# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Focus Proof contributors
"""Run with python build.py /path/to/extracted/mozjpeg-3.3.1 [windows|linux]"""

from pathlib import Path
import sys, subprocess, os
from concurrent.futures import ThreadPoolExecutor

root = Path(__file__).resolve().parent
src = Path(sys.argv[1]).resolve()
win = sys.argv[2] == "windows"
build = root / ("build-win" if win else "build-linux")
build.mkdir(exist_ok=True)
os.chdir(build)
for f in ["jconfig.h", "jconfigint.h"]:
    (build / f).write_text(
        (root / "upstream" / f)
        .read_text()
        .replace("#ifdef __LP64__", "#if __SIZEOF_POINTER__ == 8")
    )
sources = (
    (root / "upstream" / "CMakeLists.txt")
    .read_text()
    .split("list(APPEND mozjpegsources")[1]
    .split(")")[0]
    .split()
)
sources = [s for s in sources if not s.startswith(("jd", "ji", "jq", "transupp"))] + [
    "jsimd_none.c",
    "jdatadst.c",
]
if win:
    import ziglang

    cc = [
        str(Path(ziglang.__file__).parent / "zig"),
        "cc",
        "-target",
        "x86_64-windows-gnu",
    ]
else:
    cc = ["gcc"]
flags = ["-I.", f"-I{src}", "-O2", "-fPIC", "-Wno-attributes"]


def compile_c(s):
    subprocess.run(cc + flags + ["-c", str(src / s), "-o", s + ".o"], check=True)


with ThreadPoolExecutor(5) as p:
    list(p.map(compile_c, sources))
original = (root / "upstream" / "LibJpegCompressor.cpp").read_text()
methods = original[
    original.index("void LibJpegCompressor::ensureReady") : original.index(
        "// Compressor\n//"
    )
]
(build / "methods.inc").write_text(methods)
subprocess.run(
    cc
    + flags
    + [
        "-std=c++17",
        "-fno-exceptions",
        "-fno-rtti",
        "-c",
        str(root / "bridge.cpp"),
        "-o",
        "bridge.o",
    ],
    check=True,
)
subprocess.run(
    cc
    + ["-shared", "-s", "bridge.o"]
    + [s + ".o" for s in sources]
    + ["-lm", "-o", str(root / ("spectrum.dll" if win else "spectrum.so"))],
    check=True,
)
