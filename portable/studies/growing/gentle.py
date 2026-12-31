"""Runs the long lands on a PC that somebody else uses too (the creator, 31 Dec 2026: small effort in the background while a game is on, more when it is over). Only the order and the speed: every land is the same land as with `choose.py run`.
  python gentle.py few many kinds        few workers while a Steam game runs, all of them held on the last core; many when none has run for 3 minutes. What is done is skipped
Nothing is stopped when a game begins: the running lands move over to the last core and go on slowly. Only if the memory gets short the youngest one is given up. If somebody ends one of our processes during a game, no new one is started until it is over.
  python gentle.py test                  the same with toys instead of lands and a file `game_on` instead of a game"""
import ctypes
import os
import subprocess
import sys
import time
from ctypes import wintypes
from pathlib import Path

HERE, K, PS = Path(__file__).resolve().parent, ctypes.WinDLL("kernel32", use_last_error=True), ctypes.WinDLL("psapi")
K.OpenProcess.restype = K.GetCurrentProcess.restype = wintypes.HANDLE
K.OpenProcess.argtypes = (wintypes.DWORD, wintypes.BOOL, wintypes.DWORD)
K.CloseHandle.argtypes = (wintypes.HANDLE,)
K.SetProcessAffinityMask.argtypes = (wintypes.HANDLE, ctypes.c_size_t)
K.QueryFullProcessImageNameW.argtypes = (wintypes.HANDLE, wintypes.DWORD, wintypes.LPWSTR, ctypes.POINTER(wintypes.DWORD))
ALL = (1 << os.cpu_count()) - 1
LAST = 3 << (os.cpu_count() - 2)                                            # both halves of the last core
QUIET, NEED, SHORT = 180, 2.0, 1.0                                          # seconds without a game; GB free to begin a land; GB free below which the youngest is given up


class Memory(ctypes.Structure):
    _fields_ = [("length", wintypes.DWORD), ("load", wintypes.DWORD)] + [(k, ctypes.c_ulonglong) for k in ("total", "free", "a", "b", "c", "d", "e")]


def free():
    m = Memory()
    m.length = ctypes.sizeof(m)
    K.GlobalMemoryStatusEx(ctypes.byref(m))
    return m.free / 2 ** 30


def game():
    ids, got = (wintypes.DWORD * 4096)(), wintypes.DWORD()
    PS.EnumProcesses(ids, ctypes.sizeof(ids), ctypes.byref(got))
    for pid in ids[:got.value // 4]:
        h = K.OpenProcess(0x1000, False, pid)
        if h:
            text, n = ctypes.create_unicode_buffer(1024), wintypes.DWORD(1024)
            ok = K.QueryFullProcessImageNameW(h, 0, text, ctypes.byref(n))
            K.CloseHandle(h)
            p = text.value.lower() if ok else ""
            if ("steamapps\\common\\" in p and "steamworks shared" not in p and "wallpaper_engine" not in p) or p.rsplit("\\", 1)[-1].startswith("cs2"):
                return p.rsplit("\\", 1)[-1]
    return ""


def main(jobs, command, few, many, game, quiet=QUIET, wait=15):
    say = lambda *q: print(time.strftime("%H:%M:%S"), *q, flush=True)
    run, todo, total, done, calm, busy, hold, failed = {}, list(jobs), len(jobs), 0, time.time() - quiet, None, False, {}
    say(total, "to go")
    while run or todo:
        g = game()
        calm = time.time() if g else calm
        now = bool(g) or time.time() - calm < quiet
        if now != busy:
            busy, hold = now, hold and now
            for p, _ in run.values():
                K.SetProcessAffinityMask(int(p._handle), LAST if busy else ALL)
            say(f"a game is on ({g}): small effort" if busy else "no game: more effort", f"| running {len(run)}, free {free():.1f} GB")
        for j, (p, t) in list(run.items()):
            if p.poll() is not None:
                run.pop(j)
                if p.returncode == 0:
                    done += 1
                    say(f"{done} of {total}: {j}, {(time.time() - t) / 60:.0f} min")
                else:
                    failed[j], hold = failed.get(j, 0) + 1, hold or busy
                    say(f"ended from outside or failed ({p.returncode}): {j}")
                    if failed[j] < 4:
                        todo.append(j)
        if len(run) > 1 and free() < SHORT:
            j = max(run, key=lambda q: run[q][1])
            p, _ = run.pop(j)
            p.terminate()
            p.wait()
            todo.insert(0, j)
            say(f"memory is short: gave up {j}, {len(run)} go on")
        elif todo and not hold and len(run) < (few if busy else many) and free() > NEED:
            j = todo.pop(0)
            p = subprocess.Popen(command(j), creationflags=0x40 | 0x08000000)     # idle priority, no window
            K.SetProcessAffinityMask(int(p._handle), LAST if busy else ALL)
            run[j] = p, time.time()
        time.sleep(wait)
    say("CHOOSE DONE", f"{done} of {total}")


if __name__ == "__main__":
    if sys.argv[1] == "test":
        flag = HERE / "game_on"
        NEED = SHORT = 0
        main([f"toy{i}" for i in range(7)], lambda j: [sys.executable, "-c", "import time\nt = time.time()\nwhile time.process_time() < 4: pass"], 1, 3, lambda: "toy game" if flag.exists() else "", 3, .5)
    else:
        import choose as C
        jobs = [(k, s) for s in C.LANDS for k in sys.argv[3].split(",") if not C.file(k, s).exists()]
        main(jobs, lambda j: [sys.executable, "-W", "ignore", str(HERE / "choose.py"), "one", j[0], str(j[1])], int(sys.argv[1]), int(sys.argv[2]), game)
