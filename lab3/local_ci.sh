#!/usr/bin/env bash
# Local equivalent of the job dependencies, without artifact upload.
set -eu
export DEMO=${1:-normal}
failed=0
stage() {
    local name=$1
    shift
    if ((failed)); then
        echo "$name: skipped"
    elif "$@"; then
        echo "$name: passed"
    else
        echo "$name: failed"
        failed=1
    fi
}
stage unit bash check_unit.sh
stage security bash check_security.sh
stage integration bash check_coverage.sh
if [[ "$DEMO" == ui ]]; then export EXPECTED_PRICE=321; fi
stage e2e pytest test_ui.py --junitxml=ui.xml
stage build tar -czf shop.tar.gz shop.py templates requirements.txt
exit "$failed"
