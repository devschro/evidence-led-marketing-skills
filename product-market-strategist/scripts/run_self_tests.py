#!/usr/bin/env python3
"""Run dependency-free smoke, valid-fixture, and malformed-input tests."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

from _common import emit

SCRIPT_DIR = Path(__file__).resolve().parent
SCRIPTS = (
    "init_workspace.py",
    "validate_product_truth.py",
    "evidence_ledger.py",
    "size_market.py",
    "score_opportunity.py",
    "validate_strategy.py",
    "claim_linter.py",
    "snapshot_diff.py",
)


class Suite:
    def __init__(self) -> None:
        self.results: list[dict[str, Any]] = []

    def run(
        self,
        name: str,
        script: str,
        arguments: list[str],
        expected: int | set[int] = 0,
        *,
        expect_json: bool = True,
    ) -> subprocess.CompletedProcess[str]:
        expected_codes = {expected} if isinstance(expected, int) else expected
        command = [sys.executable, str(SCRIPT_DIR / script), *arguments]
        completed = subprocess.run(command, text=True, capture_output=True, check=False)
        errors = []
        if completed.returncode not in expected_codes:
            errors.append(f"exit {completed.returncode}, expected {sorted(expected_codes)}")
        parsed = None
        if expect_json:
            try:
                parsed = json.loads(completed.stdout)
            except json.JSONDecodeError as exc:
                errors.append(f"stdout is not JSON: {exc}")
        self.results.append(
            {
                "name": name,
                "script": script,
                "ok": not errors,
                "returncode": completed.returncode,
                "errors": errors,
                "stdout": parsed if parsed is not None else completed.stdout[-500:],
                "stderr": completed.stderr[-500:],
            }
        )
        return completed

    def write(self, path: Path, content: str) -> None:
        path.write_text(content, encoding="utf-8", newline="\n")


def evidence_record() -> dict[str, Any]:
    return {
        "id": "EVD-20260712-0001",
        "claim": "Observed users completed the target workflow.",
        "claim_type": "fact",
        "direction": "supports",
        "source": {
            "title": "First-party workflow report",
            "locator": "fixtures/workflow-report.csv",
            "publisher": "Example product team",
        },
        "published_at": "2026-07-11",
        "event_at": "2026-07-10",
        "accessed_at": "2026-07-12",
        "source_tier": "primary_first_party",
        "signal_family": "first_party_behavior",
        "independence_group": "product-analytics",
        "confidence": 0.9,
        "segment": "operations teams",
        "geography": "US",
        "quote_or_extract": "Completed workflow count: 40",
        "limitations": "Synthetic self-test fixture.",
        "related_ids": ["PRD-CORE-1", "DMD-OPS-1"],
    }


def valid_product_truth() -> str:
    return """# Product Truth

## Verified product facts
| ID | Fact | Source |
|---|---|---|
| PRD-CORE-1 | The product performs the target workflow. | EVD-20260712-0001 |

## Assumptions and hypotheses
No unresolved assumptions in this fixture.

## Constraints
No fixture constraints.

## Unknowns
No fixture unknowns.
"""


def write_strategy_fixture(workspace: Path, ledger_line: str) -> None:
    (workspace / "product-truth.md").write_text(valid_product_truth(), encoding="utf-8")
    (workspace / "evidence-ledger.jsonl").write_text(ledger_line + "\n", encoding="utf-8")
    (workspace / "market-snapshot.md").write_text(
        """# Market Snapshot
## Demand findings
| DMD-OPS-1 | Teams show demand for the workflow. | EVD-20260712-0001 |
## Competitors
| CMP-ALT-1 | A manual alternative exists. | EVD-20260712-0001 |
""",
        encoding="utf-8",
    )
    (workspace / "strategy-decision.md").write_text(
        """# Strategy Decision
## DEC-FOCUS-1: Focus on operations teams
Use PRD-CORE-1 to serve DMD-OPS-1. Evidence: EVD-20260712-0001.
Alternative reviewed: CMP-ALT-1.
""",
        encoding="utf-8",
    )
    (workspace / "positioning-and-messaging.md").write_text(
        """# Positioning
## CLM-WORKFLOW-1: Workflow claim
Bounded claim supported by EVD-20260712-0001 and PRD-CORE-1.
""",
        encoding="utf-8",
    )
    (workspace / "proof-ledger.md").write_text(
        """# Proof
## CLM-WORKFLOW-1: Workflow claim
Evidence: EVD-20260712-0001.
""",
        encoding="utf-8",
    )
    (workspace / "gtm-plan.md").write_text(
        """# GTM Plan
Use DEC-FOCUS-1 and CLM-WORKFLOW-1 for DMD-OPS-1.
""",
        encoding="utf-8",
    )
    experiment = {
        "id": "EXP-MESSAGE-1",
        "hypothesis": "The bounded claim improves qualified response.",
        "decision_id": "DEC-FOCUS-1",
        "metric": "qualified_response_rate",
        "success_threshold": "at least 0.10",
        "stop_condition": "100 qualified exposures or 30 days",
        "owner": "growth",
        "status": "planned",
    }
    (workspace / "experiment-backlog.jsonl").write_text(
        json.dumps(experiment, sort_keys=True) + "\n", encoding="utf-8"
    )


def run_suite() -> dict[str, Any]:
    suite = Suite()
    with tempfile.TemporaryDirectory(prefix="product-market-self-test-") as temp:
        root = Path(temp)

        for script in SCRIPTS:
            suite.run(f"{script} help", script, ["--help"], 0, expect_json=False)

        workspace = root / "workspace"
        suite.run("initialize workspace", "init_workspace.py", ["--workspace", str(workspace)])
        suite.run("initialize skips existing", "init_workspace.py", ["--workspace", str(workspace)])
        suite.run(
            "initialize malformed args",
            "init_workspace.py",
            ["--workspace"],
            2,
            expect_json=False,
        )

        product_path = root / "product-truth.md"
        suite.write(product_path, valid_product_truth())
        suite.run("valid product truth", "validate_product_truth.py", [str(product_path)])
        suite.write(product_path, "# Product Truth\n## Verified product facts\n")
        suite.run("malformed product truth", "validate_product_truth.py", [str(product_path)], 1)

        ledger = root / "evidence-ledger.jsonl"
        ledger.write_text("", encoding="utf-8")
        record_json = json.dumps(evidence_record(), separators=(",", ":"))
        suite.run(
            "append evidence",
            "evidence_ledger.py",
            ["append", "--ledger", str(ledger), "--record", record_json],
        )
        suite.run("validate evidence", "evidence_ledger.py", ["validate", "--ledger", str(ledger)])
        suite.run("summarize evidence", "evidence_ledger.py", ["summarize", "--ledger", str(ledger)])
        suite.run(
            "reject duplicate evidence",
            "evidence_ledger.py",
            ["append", "--ledger", str(ledger), "--record", record_json],
            1,
        )
        malformed_ledger = root / "malformed-ledger.jsonl"
        suite.write(malformed_ledger, "{not-json}\n")
        suite.run(
            "malformed evidence ledger",
            "evidence_ledger.py",
            ["validate", "--ledger", str(malformed_ledger)],
            1,
        )

        sizing = root / "sizing.json"
        suite.write(
            sizing,
            json.dumps(
                {
                    "currency": "USD",
                    "top_down": {
                        "total_market": {"low": 1000, "base": 2000, "high": 3000},
                        "serviceable_share": 0.5,
                    },
                    "bottom_up": {
                        "potential_buyers": 100,
                        "annual_value_per_buyer": 20,
                        "addressable_share": 0.5,
                    },
                    "obtainable_capacity": {
                        "annual_customers": {"low": 5, "base": 10, "high": 20},
                        "annual_value_per_customer": 20,
                        "route_to_market": "Founder-led outbound to a defined account list.",
                        "capacity_basis": "Current annual sales and onboarding capacity.",
                    },
                }
            ),
        )
        suite.run("valid market sizing", "size_market.py", ["--input", str(sizing)])
        suite.write(
            sizing,
            json.dumps(
                {
                    "top_down": {"total_market": 1, "serviceable_share": 0.5},
                    "obtainable_capacity": {
                        "annual_customers": 1,
                        "annual_value_per_customer": 1,
                        "route_to_market": "",
                        "capacity_basis": "fixture",
                    },
                }
            ),
        )
        suite.run("malformed market sizing", "size_market.py", ["--input", str(sizing)], 1)

        opportunities = root / "opportunities.json"
        suite.write(
            opportunities,
            json.dumps(
                {
                    "weights": {
                        "demand_potential": {
                            "observed_behavior": 0.20,
                            "commitment": 0.25,
                            "intensity": 0.20,
                            "frequency": 0.10,
                            "recency": 0.10,
                            "independence": 0.15
                        },
                        "gtm_feasibility": {
                            "strategic_fit": 0.25,
                            "economic_attractiveness": 0.15,
                            "channel_access": 0.25,
                            "proof_strength": 0.20,
                            "execution_capacity": 0.15
                        },
                        "wedge": {
                            "demand_potential": 0.65,
                            "gtm_feasibility": 0.35
                        }
                    },
                    "opportunities": [
                        {
                            "id": "DMD-OPS-1",
                            "demand_potential": {
                                "observed_behavior": 5,
                                "commitment": 4,
                                "intensity": 4,
                                "frequency": 3,
                                "recency": 5,
                                "independence": 4,
                            },
                            "gtm_feasibility": {
                                "strategic_fit": 5,
                                "economic_attractiveness": 3,
                                "channel_access": 4,
                                "proof_strength": 4,
                                "execution_capacity": 3,
                            },
                            "confidence": 0.8,
                            "risk_penalty": 1,
                        }
                    ]
                }
            ),
        )
        suite.run("valid opportunity score", "score_opportunity.py", ["--input", str(opportunities)])
        suite.write(opportunities, json.dumps({"opportunities": [{"id": "bad"}]}))
        suite.run("malformed opportunity score", "score_opportunity.py", ["--input", str(opportunities)], 1)

        clean_claims = root / "clean-claims.md"
        suite.write(clean_claims, "Observed completion was 20% [EVD-20260712-0001].\n")
        suite.run(
            "valid claim citations",
            "claim_linter.py",
            [str(clean_claims), "--ledger", str(ledger)],
        )
        suite.write(clean_claims, "This is the fastest product with 20% improvement.\n")
        suite.run("uncited claim", "claim_linter.py", [str(clean_claims)], 1)

        old_snapshot, new_snapshot = root / "old.md", root / "new.md"
        suite.write(old_snapshot, "| DMD-OPS-1 | old finding |\n")
        suite.write(new_snapshot, "| DMD-OPS-1 | changed finding |\n| CMP-ALT-1 | new alternative |\n")
        suite.run(
            "snapshot diff",
            "snapshot_diff.py",
            ["--old", str(old_snapshot), "--new", str(new_snapshot)],
        )
        bad_json = root / "bad.json"
        suite.write(bad_json, "{bad json")
        suite.run(
            "malformed snapshot",
            "snapshot_diff.py",
            ["--old", str(bad_json), "--new", str(bad_json)],
            1,
        )

        strategy_workspace = root / "strategy"
        suite.run(
            "initialize strategy fixture",
            "init_workspace.py",
            ["--workspace", str(strategy_workspace)],
        )
        ledger_line = ledger.read_text(encoding="utf-8").strip()
        write_strategy_fixture(strategy_workspace, ledger_line)
        suite.run(
            "valid strategy workspace",
            "validate_strategy.py",
            ["--workspace", str(strategy_workspace)],
        )
        missing_workspace = root / "missing-strategy"
        missing_workspace.mkdir()
        suite.run(
            "malformed strategy workspace",
            "validate_strategy.py",
            ["--workspace", str(missing_workspace)],
            1,
        )

    passed = sum(1 for item in suite.results if item["ok"])
    failed = len(suite.results) - passed
    return {
        "ok": failed == 0,
        "python": sys.version,
        "scripts_directory": str(SCRIPT_DIR),
        "summary": {"passed": passed, "failed": failed, "total": len(suite.results)},
        "failures": [item for item in suite.results if not item["ok"]],
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Run all standard-library runtime self-tests in temporary directories."
    )
    parser.add_argument(
        "--show-passes",
        action="store_true",
        help="Reserved for compatibility; the summary remains compact JSON.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    build_parser().parse_args(argv)
    result = run_suite()
    emit(result)
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
