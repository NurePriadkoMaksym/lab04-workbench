"""Підсумки юзабіліті-оцінювання: SUS і час/помилки задач з usability/*.csv.

Запуск: uv run python scripts/sus.py
"""

import csv
import statistics
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "usability"


def sus_score(answers: list[int]) -> float:
    if len(answers) != 10 or any(not 1 <= a <= 5 for a in answers):
        raise ValueError("SUS: потрібно 10 відповідей від 1 до 5")
    odd = sum(a - 1 for a in answers[0::2])
    even = sum(5 - a for a in answers[1::2])
    return (odd + even) * 2.5


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    rows = list(csv.DictReader((ROOT / "sus.csv").open(encoding="utf-8")))
    scores = {r["participant"]: sus_score([int(r[f"q{i}"]) for i in range(1, 11)]) for r in rows}
    for p, s in scores.items():
        print(f"{p}: SUS = {s}")
    if scores:
        print(f"SUS середнє = {statistics.mean(scores.values()):.1f} (n = {len(scores)})")
    tasks = defaultdict(list)
    for r in csv.DictReader((ROOT / "results.csv").open(encoding="utf-8")):
        tasks[r["task"]].append(r)
    for task, items in sorted(tasks.items()):
        times = [float(i["time_s"]) for i in items]
        errors = [int(i["errors"]) for i in items]
        ok = sum(i["success"].strip().lower() in ("1", "true", "так", "yes") for i in items)
        print(f"{task}: час {statistics.mean(times):.0f} с (мін {min(times):.0f}, макс {max(times):.0f}), "
              f"помилок у середньому {statistics.mean(errors):.1f}, успіх {ok}/{len(items)}")
    if not scores and not tasks:
        print("Бланки порожні: проведіть сесії за usability/PROTOCOL.md")


if __name__ == "__main__":
    main()
