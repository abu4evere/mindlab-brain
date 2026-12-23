"""Build the C++ engine: python portable/fast/build.py. g++ from MSYS2 on Windows, the system g++ on Linux."""
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LIB = HERE / ("libpbrain.dll" if sys.platform == "win32" else "libpbrain.so")


def build(out=LIB):
    if sys.platform == "win32":
        gxx, extra = next((g for g in ("D:/msys64/ucrt64/bin/g++.exe", "E:/msys64/ucrt64/bin/g++.exe") if Path(g).exists()), None), ["-static"]
    else:
        gxx, extra = shutil.which("g++"), ["-fPIC"]
    if gxx is None:
        raise RuntimeError("no g++ found")
    env = dict(os.environ, PATH=str(Path(gxx).parent) + os.pathsep + os.environ.get("PATH", ""))
    subprocess.run([gxx, "-O3", "-march=native", "-ffp-contract=off", "-fopenmp-simd", "-fno-math-errno", "-std=c++17", "-Wno-stringop-overflow", "-shared", *extra, "-o", str(out), str(HERE / "core.cpp")], check=True, env=env)
    return out


if __name__ == "__main__":
    print("built", build())
