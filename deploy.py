"""A stand-in deploy: three steps in the background, about two minutes, deploying nothing.

It gives a /loop something real to poll. `start` begins the deploy and returns at once;
the deploy writes where it is to deploy_status.txt after every step.
"""
import os
import subprocess
import sys
import time

STATUS = "deploy_status.txt"
PID = "deploy.pid"
STEPS = ["build", "tests", "release"]
STEP_S = float(os.environ.get("DEPLOY_STEP_S", "40"))


def write(line):
    with open(STATUS, "w") as f:
        f.write(line + "\n")


def run():
    started = time.strftime("%H:%M:%S")
    for n, step in enumerate(STEPS, 1):
        write(f"running: step {n} of {len(STEPS)} ({step}), started {started}")
        time.sleep(STEP_S)
    write(f"finished: {len(STEPS)} of {len(STEPS)} steps, started {started}, "
          f"finished {time.strftime('%H:%M:%S')}")
    os.remove(PID)


def start():
    if os.path.exists(PID):
        sys.exit("a deploy is already running")
    write("queued")
    child = subprocess.Popen([sys.executable, __file__, "run"], start_new_session=True,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    with open(PID, "w") as f:
        f.write(str(child.pid))
    print(f"deploy started: {len(STEPS)} steps, status in {STATUS}")


def status():
    print(open(STATUS).read().strip() if os.path.exists(STATUS) else "no deploy yet")


def stop():
    if not os.path.exists(PID):
        print("no deploy running")
        return
    try:
        os.kill(int(open(PID).read()), 15)
    except ProcessLookupError:
        pass
    os.remove(PID)
    write("stopped")
    print("deploy stopped")


if __name__ == "__main__":
    {"start": start, "run": run, "status": status, "stop": stop}[sys.argv[1] if len(sys.argv) > 1 else "status"]()
