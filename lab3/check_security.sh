#!/usr/bin/env bash
set -eu
bandit -q -lll shop.py
if [[ "${DEMO:-}" == security ]]; then
    # Static scanner fixture only. This file is never executed.
    fixture=$(mktemp --suffix=.py)
    trap 'rm -f "$fixture"' EXIT
    printf '%s\n' 'import requests' 'requests.get("https://example.invalid", verify=False)' > "$fixture"
    bandit -lll "$fixture"
fi
pip-audit -r requirements.txt
