#!/usr/bin/env python3

"""Check K3s homelab pods and report any that are unhealthy."""

import json
import subprocess
import sys

RESTART_LIMIT = 3

def get_pods():
    result = subprocess.run(
            ["kubectl", "get", "pods", "--all-namespaces", "-o", "json"],
            capture_output=True, text=True, check=True,
    )
    return json.loads(result.stdout)["items"]

def main():
    problems = []
    for pod in get_pods():
        ns = pod["metadata"]["namespace"]
        name = pod["metadata"]["name"]
        phase = pod["status"].get("phase", "Unkown")
        restarts = sum(c.get("restartCount", 0)
                       for c in
pod["status"].get("containerStatuses", []))

        if phase not in ("Running", "Succeeded"):
            problems.append(f"{ns}/{name}: phase is {phase}")
        elif restarts > RESTART_LIMIT:
            problem.append(f"{ns}/{name}: {restarts} restarts")


    if problems:
        print("Unhealthy pods:")
        for p in problems:
            print("  -", p)
        sys.exit(1)
    print("All pods healthy.")

if __name__ == "__main__":
    main()
