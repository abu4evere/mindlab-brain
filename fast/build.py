"""Build bobcore (python build.py). g++ from MSYS2 on Windows (D: or E:), the system g++ on Linux.
-ffp-contract=off: no fused multiply-add, so each product is rounded as numpy rounds it. Static runtime on Windows,
so the DLL needs nothing on PATH."""
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
if sys.platform == "win32":
    gxx = next((g for g in ("D:/msys64/ucrt64/bin/g++.exe", "E:/msys64/ucrt64/bin/g++.exe") if Path(g).exists()), None)
    out, extra = HERE / "libbobcore.dll", ["-static", "-static-libgcc", "-static-libstdc++"]
else:
    gxx, out, extra = shutil.which("g++"), HERE / "libbobcore.so", ["-fPIC"]
if gxx is None:
    sys.exit("no g++ found")
cmd = [gxx, "-O3", "-march=native", "-ffp-contract=off", "-std=c++17", "-shared", *extra, "-o", str(out), *[str(f) for f in sorted(HERE.glob("*.cpp"))]]
print(" ".join(cmd))
env = dict(__import__("os").environ)
env["PATH"] = str(Path(gxx).parent) + __import__("os").pathsep + env.get("PATH", "")   # g++ finds its helpers there
if sys.platform == "win32" and out.exists():          # a loaded DLL cannot be overwritten, but it can be renamed
    tmp = out.with_suffix(".new")
    cmd[cmd.index(str(out))] = str(tmp)
    subprocess.run(cmd, check=True, env=env)
    old = out.with_suffix(".old")
    try:
        old.unlink(missing_ok=True)
    except OSError:
        old = out.with_suffix(f".old{__import__('os').getpid()}")
    out.rename(old)
    tmp.rename(out)
else:
    subprocess.run(cmd, check=True, env=env)
print("built", out)
