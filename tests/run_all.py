#!/usr/bin/env python3
"""Run the id check and all Playwright regression tests.
Starts a local static server for the site root unless SITE_URL is set.
Usage: python3 tests/run_all.py        (optional: CHROME_PATH=/path/to/chrome, SITE_URL=http://...)"""
import os, re, subprocess, sys, time, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SUITES = ["test2.py", "test3.py", "t53.py", "t53b.py", "t53c.py", "t54.py", "t55.py"]
env = dict(os.environ)
server = None
if not env.get("SITE_URL"):
    port = env.get("PORT", "8091")
    env["SITE_URL"] = f"http://127.0.0.1:{port}"
    server = subprocess.Popen([sys.executable, "-m", "http.server", port, "--bind", "127.0.0.1"], cwd=ROOT,
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(50):
        try:
            urllib.request.urlopen(env["SITE_URL"], timeout=1); break
        except Exception:
            time.sleep(0.2)

total_pass = total_fail = 0
failed_suites = []
try:
    r = subprocess.run([sys.executable, str(ROOT / "tools" / "check_ids.py")], capture_output=True, text=True)
    print(r.stdout.strip())
    if r.returncode: failed_suites.append("tools/check_ids.py")
    for s in SUITES:
        r = subprocess.run([sys.executable, str(HERE / s)], capture_output=True, text=True, env=env, cwd=ROOT)
        out = r.stdout + r.stderr
        p = len(re.findall(r"^PASS", out, re.M)); f = len(re.findall(r"^FAIL", out, re.M))
        total_pass += p; total_fail += f
        crashed = r.returncode != 0
        print(f"{s}: {p} passed, {f} failed" + (" (crashed)" if crashed else ""))
        for line in out.splitlines():
            if line.startswith("FAIL") or crashed and ("Error" in line or "Traceback" in line):
                print("   " + line)
        if f or crashed: failed_suites.append(s)
finally:
    if server: server.terminate()
print(f"TOTAL: {total_pass} passed, {total_fail} failed" + (f"; problems in {failed_suites}" if failed_suites else ""))
sys.exit(1 if failed_suites else 0)
