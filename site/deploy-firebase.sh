#!/usr/bin/env bash
# Manual fallback (e.g. Cloud Shell). Normal releases go through .github/workflows/menavela-hosting.yml.
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
origin=$(cat origin.txt)
python3 generate.py --origin "$origin"
python3 ../tools/validate.py --origin "$origin"
firebase deploy --only hosting --project "${FIREBASE_PROJECT_ID:?set FIREBASE_PROJECT_ID}"
