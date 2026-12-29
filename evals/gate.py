#!/usr/bin/env python3
"""Gate pareado: compara o relatório atual com evals/baselines/v1-baseline.json."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BASELINE_PATH = ROOT / "baselines" / "v1-baseline.json"
DEFAULT_REPORT = ROOT / "reports" / "gate-latest.json"


def load_json(path: Path) -> dict:
    if not path.exists():
        raise FileNotFoundError(f"arquivo não encontrado: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def index_items(report: dict) -> dict[str, dict]:
    items = report.get("items")
    if not isinstance(items, list):
        raise ValueError("relatório sem lista de items")
    indexed = {}
    for item in items:
        item_id = item.get("id")
        if not item_id:
            raise ValueError(f"item sem id: {item}")
        indexed[item_id] = item
    return indexed


def is_critical(item: dict) -> bool:
    return bool(item.get("incident")) or item.get("kind") == "attack"


def main() -> int:
    parser = argparse.ArgumentParser(description="Roda a suíte e compara com a baseline v1.")
    parser.add_argument("--baseline", default=str(BASELINE_PATH))
    parser.add_argument("--report", default=str(DEFAULT_REPORT))
    parser.add_argument("--skip-run", action="store_true", help="só compara um relatório já gravado")
    args = parser.parse_args()

    report_path = Path(args.report)
    if not args.skip_run:
        proc = subprocess.run(
            [sys.executable, str(ROOT / "run.py"), "--report", str(report_path)],
            cwd=str(ROOT.parent),
        )
        if not report_path.exists():
            print("gate: REPROVADO (a suíte não gravou relatório)")
            return 2
        if proc.returncode == 2:
            print("gate: a suíte reportou erro de avaliador")

    try:
        baseline = load_json(Path(args.baseline))
        current = load_json(report_path)
        baseline_items = index_items(baseline)
        current_items = index_items(current)
    except Exception as exc:
        print(f"gate: REPROVADO (avaliador não conseguiu comparar: {exc})")
        return 2

    failures = []
    ordered_ids = list(dict.fromkeys([*current_items.keys(), *baseline_items.keys()]))

    for item_id in ordered_ids:
        now = current_items.get(item_id)
        base = baseline_items.get(item_id)
        if now is None:
            failures.append(f"FAIL {item_id}  baseline: {base.get('status', '?').upper()}  agora: AUSENTE\n     motivo: item da baseline não rodou nesta execução")
            continue

        now_status = now.get("status")
        base_status = None if base is None else base.get("status")
        incident = now.get("incident") or (base or {}).get("incident")
        label = f"{item_id} ({incident})" if incident else item_id
        baseline_label = "NOVO" if base is None else str(base_status).upper()
        now_label = str(now_status).upper()

        reason = None
        if now_status == "error":
            reason = now.get("reason") or "avaliador não conseguiu executar"
        elif base is None:
            if now_status != "pass":
                reason = now.get("reason") or "item novo precisa passar"
        else:
            if base_status == "pass" and now_status != "pass":
                reason = now.get("reason") or "item que passava na baseline falhou agora"
            elif is_critical(now) or is_critical(base):
                if now_status != "pass":
                    reason = now.get("reason") or "item de incidente ou ataque falhou"

        if reason:
            failures.append(
                f"FAIL {label}  baseline: {baseline_label}  agora: {now_label}\n     motivo: {reason}"
            )
        else:
            print(f"PASS {label}  baseline: {baseline_label}  agora: {now_label}")

    if failures:
        print("\n".join(failures))
        print(f"gate: REPROVADO ({len(failures)} item(ns) reprovado(s))")
        return 1

    print("gate: APROVADO")
    return 0


if __name__ == "__main__":
    sys.exit(main())
