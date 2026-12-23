"""Run the same gates locally and on GitHub Actions."""

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
ARTIFACTS = ROOT / "artifacts"
STAGES = ("unit", "coverage", "security", "integration", "e2e", "build", "release")
NPM = "npm.cmd" if os.name == "nt" else "npm"


class GateFailure(RuntimeError):
    pass


def command(*args: str, save_to: Path | None = None, allow_failure: bool = False) -> int:
    if save_to:
        completed = subprocess.run(args, cwd=ROOT, capture_output=True, check=False)
        save_to.write_bytes(completed.stdout)
        if completed.stderr:
            print(completed.stderr.decode("utf-8", errors="replace"), end="")
    else:
        completed = subprocess.run(
            args, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=False,
        )
        print(completed.stdout.decode("utf-8", errors="replace"), end="")
    if completed.returncode and not allow_failure:
        raise GateFailure(f"{' '.join(args)} exited with code {completed.returncode}")
    return completed.returncode


def node_tests(paths: list[str], report: str, *options: str, lcov: bool = False) -> None:
    arguments = [
        "node", "--test",
        "--test-reporter=spec", "--test-reporter-destination=stdout",
        "--test-reporter=junit", f"--test-reporter-destination=artifacts/{report}.xml",
    ]
    if lcov:
        arguments.extend(["--test-reporter=lcov", "--test-reporter-destination=artifacts/coverage.info"])
    command(*arguments, *options, *paths)


def check_audit(report: Path) -> None:
    counts = json.loads(report.read_text(encoding="utf-8"))["metadata"]["vulnerabilities"]
    critical = counts["critical"]
    print(f"npm audit critical findings: {critical}")
    if not isinstance(critical, int) or critical != 0:
        raise GateFailure("Critical dependency findings block the build.")


def security(scenario: str) -> None:
    bandit_report = ARTIFACTS / "bandit.json"
    command(sys.executable, "-m", "bandit", "-q", "-r", "scripts", "-f", "json",
            "--exit-zero", "-o", str(bandit_report))
    bandit = json.loads(bandit_report.read_text(encoding="utf-8"))
    high = bandit["metrics"]["_totals"]["SEVERITY.HIGH"]
    print(f"Bandit high-severity findings: {high}")
    if high or bandit["errors"]:
        raise GateFailure("Bandit findings or scan errors block the build.")

    audit = ARTIFACTS / "npm-audit.json"
    exit_code = command(NPM, "audit", "--audit-level=critical", "--json", save_to=audit, allow_failure=True)
    check_audit(audit)
    if exit_code:
        raise GateFailure(f"npm audit could not complete (exit code {exit_code})")
    if scenario == "critical":
        print("Demonstration: evaluating a synthetic audit report with one critical finding.")
        check_audit(ROOT / "tests/demo/critical-audit.json")


def run(stage: str, scenario: str) -> None:
    unit_file = "tests/unit/shop-rules.test.mjs"
    if stage == "unit":
        command(NPM, "run", "lint")
        files = [unit_file]
        if scenario == "unit-fail":
            files.append("tests/demo/unit_failure.mjs")
        node_tests(files, "unit")
    elif stage == "coverage":
        options = [
            "--experimental-test-coverage", "--test-coverage-include=src/shop-rules.ts",
            "--test-coverage-lines=80",
        ]
        if scenario == "coverage-low":
            options.append("--test-name-pattern=address:")
        node_tests([unit_file], "coverage", *options, lcov=True)
    elif stage == "security":
        security(scenario)
    elif stage == "integration":
        node_tests(["tests/integration/shop-api.test.mjs"], "integration")
    elif stage == "e2e":
        command(NPM, "run", "e2e")
    elif stage == "build":
        command(NPM, "run", "build")
    elif stage == "release":
        build = ARTIFACTS / "build"
        if not (build / "index.html").is_file():
            raise GateFailure("Build output was not found.")
        package = shutil.make_archive(str(ARTIFACTS / "edgistify-frontend"), "zip", build)
        print(f"Release package: {Path(package).name}")


def local_pipeline(scenario: str) -> bool:
    from contextlib import redirect_stdout
    from io import StringIO

    results = []
    blocked = False
    for stage in STAGES:
        output = StringIO()
        if blocked:
            state = "skipped"
        else:
            try:
                with redirect_stdout(output):
                    run(stage, scenario)
                state = "passed"
            except (GateFailure, OSError, ValueError, KeyError) as error:
                print(str(error), file=output)
                state = "failed"
                blocked = True
        log = output.getvalue()
        print(log, end="")
        print(f"{stage}: {state}")
        results.append({"stage": stage, "status": state, "log": log})
    (ARTIFACTS / f"{scenario}.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    return not blocked


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=(*STAGES, "all"))
    parser.add_argument("--scenario", choices=("normal", "unit-fail", "coverage-low", "critical"), default="normal")
    args = parser.parse_args()
    ARTIFACTS.mkdir(exist_ok=True)
    if args.stage == "all":
        return int(not local_pipeline(args.scenario))
    try:
        run(args.stage, args.scenario)
    except (GateFailure, OSError, ValueError, KeyError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
