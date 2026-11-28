"""Register menavela.com on the MenaVela Firebase Hosting site (if missing) and report its state.

Runs in GitHub Actions with FIREBASE_ACCESS_TOKEN from Workload Identity. Never touches DNS.
"""
import json, os, sys, time, urllib.error, urllib.request
from pathlib import Path

BASE = "https://firebasehosting.googleapis.com/v1beta1/"
SITE = f"projects/{os.environ['FIREBASE_PROJECT_ID']}/sites/{os.environ['FIREBASE_SITE_ID']}"   # repository variables
DOMAIN = sys.argv[1] if len(sys.argv) > 1 else "menavela.com"
RESOURCE = f"{SITE}/customDomains/{DOMAIN}"
OUT = Path(sys.argv[2] if len(sys.argv) > 2 else "domain-state.json")


def request(method, path, body=None):
    req = urllib.request.Request(
        BASE + path,
        data=None if body is None else json.dumps(body).encode(),
        headers={"Authorization": "Bearer " + os.environ["FIREBASE_ACCESS_TOKEN"], "Content-Type": "application/json"},
        method=method,
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        if error.code == 404 and method == "GET":
            return None
        raise RuntimeError(f"Firebase {method} {path} failed with HTTP {error.code}: {error.read().decode()}") from None


listing = request("GET", f"{SITE}/customDomains") or {}
print("Domains on site:", [d["name"].rsplit("/", 1)[-1] for d in listing.get("customDomains", [])])

state = request("GET", RESOURCE)
if state is None:
    print(f"{DOMAIN} is not registered; creating it.")
    operation = request("POST", f"{SITE}/customDomains?customDomainId={DOMAIN}", {"certPreference": "GROUPED"})
    for _ in range(24):
        if not operation.get("name") or operation.get("done"):
            break
        time.sleep(5)
        operation = request("GET", operation["name"])
    if operation.get("error"):
        raise RuntimeError(json.dumps(operation["error"]))
    state = request("GET", RESOURCE)
if not state:
    raise RuntimeError("Firebase did not return the domain resource")

OUT.write_text(json.dumps(state, indent=2) + "\n")
print(json.dumps(state, indent=2))
cert = state.get("cert", {})
print(f"SUMMARY host={state.get('hostState')} ownership={state.get('ownershipState')} "
      f"cert={cert.get('type')}/{cert.get('state')} reconciling={state.get('reconciling')}")
