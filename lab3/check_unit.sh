#!/usr/bin/env bash
set -eu
ruff check .
if [[ "${DEMO:-}" == unit ]]; then
    # Run a deliberately failing expectation in a disposable copy.
    fixture=$(mktemp -d)
    trap 'rm -f "$fixture/test_demo.py"; rmdir "$fixture"' EXIT
    sed 's/480/481/' test_unit.py > "$fixture/test_demo.py"
    PYTHONDONTWRITEBYTECODE=1 python -m pytest -p no:cacheprovider "$fixture/test_demo.py" --junitxml=unit.xml
else
    pytest test_unit.py --junitxml=unit.xml
fi
