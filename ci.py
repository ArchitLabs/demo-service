"""A stand-in CI: it runs the tests on every saved change and posts each result to the ci-alerts channel.

`start` returns at once. In the background it waits for the channel (a Claude Code session started
with it), runs `python -m pytest -q`, and POSTs the result to http://127.0.0.1:8788. Then it runs
again each time a tracked .py file changes. It stops after three runs or fifteen minutes, and
writes what it did to ci_status.txt.
"""
import os
import re
import socket
import subprocess
import sys
import time
import urllib.request

STATUS = "ci_status.txt"
PID = "ci.pid"
PORT = int(os.environ.get("CI_CHANNEL_PORT", "8788"))
DELAY_S = float(os.environ.get("CI_DELAY_S", "20"))
MAX_RUNS, LIFETIME_S = 3, 900


def log(line):
    with open(STATUS, "a") as f:
        f.write(f"{time.strftime('%H:%M:%S')} {line}\n")


def channel_up():
    try:
        socket.create_connection(("127.0.0.1", PORT), timeout=1).close()
        return True
    except OSError:
        return False


def snapshot():
    files = subprocess.run(["git", "ls-files", "*.py"], capture_output=True, text=True).stdout.split()
    return {f: os.path.getmtime(f) for f in files if os.path.exists(f)}


def test_run(n):
    """The tests, then a short report: the summary line and the failing tests."""
    tests = subprocess.run([sys.executable, "-m", "pytest", "-q", "-rf", "-p", "no:cacheprovider"],
                           capture_output=True, text=True, env=dict(os.environ, COLUMNS="160"))
    out = tests.stdout.strip().split("\n")
    summary = re.sub(r" in [0-9.]+s$", "", out[-1].strip("= ")) if out else "no output"
    failed = [x for x in out if x.startswith("FAILED ")][:3]
    status = "failed" if failed or "failed" in summary or "error" in summary else "passed"
    branch = subprocess.run(["git", "branch", "--show-current"], capture_output=True, text=True).stdout.strip()
    text = "\n".join([f"CI run {n} on {branch or 'main'} {status.upper()}: {summary}"] + failed)
    return status, text


def post(n, status, text):
    req = urllib.request.Request(f"http://127.0.0.1:{PORT}/", data=text.encode(), method="POST",
                                 headers={"X-CI-Status": status, "X-CI-Run": str(n)})
    with urllib.request.urlopen(req, timeout=5) as r:
        return r.read().decode()


def run():
    end = time.monotonic() + LIFETIME_S
    log("waiting for the ci-alerts channel")
    while not channel_up() and time.monotonic() < end:
        time.sleep(1)
    time.sleep(DELAY_S)
    n, seen = 0, None
    while n < MAX_RUNS and time.monotonic() < end:
        now = snapshot()
        if seen is not None and now == seen:
            time.sleep(1)
            continue
        if seen is not None:
            time.sleep(3)                                  # let the edits settle
            now = snapshot()
        seen = now
        n += 1
        status, text = test_run(n)
        try:
            log(f"run {n} {status}, posted: {post(n, status, text)}")
        except OSError as e:
            log(f"run {n} {status}, not posted: {e}")
    log("stopped")
    os.remove(PID)


def start():
    if os.path.exists(PID):
        sys.exit("the CI watch is already running")
    open(STATUS, "w").close()
    child = subprocess.Popen([sys.executable, __file__, "run"], start_new_session=True,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    with open(PID, "w") as f:
        f.write(str(child.pid))
    print(f"CI watch started: each run's result goes to the ci-alerts channel on port {PORT}")


def status():
    print(open(STATUS).read().strip() if os.path.exists(STATUS) else "no CI run yet")


def stop():
    if not os.path.exists(PID):
        print("no CI watch running")
        return
    try:
        os.kill(int(open(PID).read()), 15)
    except ProcessLookupError:
        pass
    os.remove(PID)
    log("stopped")
    print("CI watch stopped")


if __name__ == "__main__":
    {"start": start, "run": run, "status": status, "stop": stop}[sys.argv[1] if len(sys.argv) > 1 else "status"]()
