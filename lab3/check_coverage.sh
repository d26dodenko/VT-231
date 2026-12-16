#!/usr/bin/env bash
set -eu
tests=(test_unit.py)
if [[ "${DEMO:-}" != coverage ]]; then
    tests+=(test_integration.py)
fi
pytest "${tests[@]}" --junitxml=integration.xml --cov=shop --cov-branch \
  --cov-report=term-missing --cov-report=html --cov-report=xml --cov-fail-under=80
