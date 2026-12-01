"""Probe the kind Service continuously during a rolling update."""

import json
import subprocess
from collections import Counter
from threading import Event, Thread
from time import sleep
from urllib.request import urlopen


URL = "http://127.0.0.1:18080/hello"
KUBECTL = ["kubectl", "--context", "kind-laptop-http"]
DEPLOYMENT = "deployment/laptop-http"
DEFAULT_GREETING = "Hello from the laptop service!"
UPDATED_GREETING = "Hello from the updated laptop service!"


def greeting():
    with urlopen(URL, timeout=2) as response:
        return json.load(response)["message"]


def main():
    subprocess.run(KUBECTL + ["rollout", "status", DEPLOYMENT, "--timeout=90s"], check=True)
    old = greeting()
    new = UPDATED_GREETING if old == DEFAULT_GREETING else DEFAULT_GREETING
    counts = Counter()
    failures = []
    stop = Event()
    ready = Event()
    updated = Event()

    def send_traffic():
        while not stop.is_set():
            try:
                message = greeting()
                if message not in (old, new):
                    raise ValueError(f"Unexpected greeting: {message!r}")
                counts[message] += 1
                (ready if message == old else updated).set()
            except (OSError, ValueError, KeyError, TypeError) as error:
                failures.append(str(error))
            stop.wait(0.05)

    traffic = Thread(target=send_traffic)
    traffic.start()
    try:
        if not ready.wait(5):
            raise RuntimeError("No requests succeeded before the rollout")
        subprocess.run(KUBECTL + ["set", "env", DEPLOYMENT, f"GREETING={new}"], check=True)
        subprocess.run(KUBECTL + ["rollout", "status", DEPLOYMENT, "--timeout=90s"], check=True)
        if not updated.wait(5):
            raise RuntimeError("No request observed the updated greeting")
        sleep(1)
    finally:
        stop.set()
        traffic.join()
        print(f"Old responses: {counts[old]}, updated responses: {counts[new]}, failures: {len(failures)}")
    if failures:
        raise SystemExit(f"Traffic check failed. First error: {failures[0]}")


if __name__ == "__main__":
    main()
