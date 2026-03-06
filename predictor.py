#!/usr/bin/env python3
"""
predictor.py — A Brier Score Prediction Tracker

Track your predictions with calibration scoring.
Each prediction has: claim, confidence (0-1), deadline, and outcome.
Brier score measures calibration: perfect=0.0, worst=2.0.

Usage:
  python predictor.py add "Oil will hit $100 by March 20" --confidence 0.80 --deadline 2026-03-20 --tags oil,economy
  python predictor.py list
  python predictor.py resolve <id> --outcome true
  python predictor.py score
  python predictor.py report
"""

import json
import sys
import os
import argparse
from datetime import datetime, date
from pathlib import Path
from typing import Optional
from dataclasses import dataclass, asdict, field
import uuid


DATA_FILE = Path.home() / ".predictor" / "predictions.json"


@dataclass
class Prediction:
    id: str
    claim: str
    confidence: float          # 0.0 - 1.0 (probability you assign to it being TRUE)
    created_at: str
    deadline: Optional[str]   # ISO date string
    tags: list[str]
    outcome: Optional[bool]   # True/False once resolved
    resolved_at: Optional[str]
    notes: str

    @classmethod
    def new(cls, claim: str, confidence: float, deadline: Optional[str] = None,
            tags: list[str] = None, notes: str = "") -> "Prediction":
        return cls(
            id=str(uuid.uuid4())[:8],
            claim=claim,
            confidence=confidence,
            created_at=datetime.now().isoformat(),
            deadline=deadline,
            tags=tags or [],
            outcome=None,
            resolved_at=None,
            notes=notes
        )

    def brier_score(self) -> Optional[float]:
        """Brier score for this prediction. Lower is better. 0=perfect, 2=worst."""
        if self.outcome is None:
            return None
        outcome_val = 1.0 if self.outcome else 0.0
        return (self.confidence - outcome_val) ** 2

    def status(self) -> str:
        if self.outcome is None:
            return "⏳ PENDING"
        elif self.outcome:
            return "✅ TRUE"
        else:
            return "❌ FALSE"

    def calibration_note(self) -> str:
        """Was I appropriately confident?"""
        if self.outcome is None:
            return ""
        if self.outcome and self.confidence >= 0.7:
            return "📈 Well-calibrated (confident, correct)"
        elif self.outcome and self.confidence < 0.5:
            return "⚠️ Under-confident (should have been more sure)"
        elif not self.outcome and self.confidence >= 0.7:
            return "🔴 Over-confident (too sure, was wrong)"
        elif not self.outcome and self.confidence < 0.3:
            return "📉 Well-calibrated (skeptical, correctly)"
        else:
            return "📊 Moderate confidence"


def load_predictions() -> list[Prediction]:
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    if not DATA_FILE.exists():
        return []
    with open(DATA_FILE) as f:
        data = json.load(f)
    return [Prediction(**p) for p in data]


def save_predictions(predictions: list[Prediction]):
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(DATA_FILE, "w") as f:
        json.dump([asdict(p) for p in predictions], f, indent=2)


def cmd_add(args):
    predictions = load_predictions()
    tags = [t.strip() for t in args.tags.split(",")] if args.tags else []
    p = Prediction.new(
        claim=args.claim,
        confidence=args.confidence,
        deadline=args.deadline,
        tags=tags,
        notes=args.notes or ""
    )
    predictions.append(p)
    save_predictions(predictions)
    conf_pct = int(p.confidence * 100)
    print(f"✅ Added [{p.id}]: \"{p.claim}\"")
    print(f"   Confidence: {conf_pct}% | Deadline: {p.deadline or 'none'} | Tags: {', '.join(p.tags) or 'none'}")


def cmd_list(args):
    predictions = load_predictions()
    if not predictions:
        print("No predictions yet. Use: predictor add \"Your claim\" --confidence 0.75")
        return

    filter_tags = set(args.tags.split(",")) if hasattr(args, 'tags') and args.tags else None
    filter_status = args.status if hasattr(args, 'status') and args.status else None

    shown = 0
    for p in predictions:
        # Apply filters
        if filter_tags and not filter_tags.intersection(set(p.tags)):
            continue
        if filter_status == "pending" and p.outcome is not None:
            continue
        if filter_status == "resolved" and p.outcome is None:
            continue

        conf_pct = int(p.confidence * 100)
        deadline_str = f" | Due: {p.deadline}" if p.deadline else ""
        tags_str = f" | 🏷 {', '.join(p.tags)}" if p.tags else ""
        brier = p.brier_score()
        brier_str = f" | Brier: {brier:.3f}" if brier is not None else ""

        print(f"\n[{p.id}] {p.status()} — {conf_pct}% confident{deadline_str}{tags_str}")
        print(f"  📋 {p.claim}")
        if p.notes:
            print(f"  📝 {p.notes}")
        if brier is not None:
            print(f"  {p.calibration_note()}{brier_str}")
        shown += 1

    if shown == 0:
        print("No predictions match the filter.")
    else:
        print(f"\n── {shown} prediction(s) ──")


def cmd_resolve(args):
    predictions = load_predictions()
    target_id = args.id

    for p in predictions:
        if p.id == target_id or p.id.startswith(target_id):
            outcome_str = args.outcome.lower()
            if outcome_str in ("true", "yes", "1", "correct", "right"):
                p.outcome = True
            elif outcome_str in ("false", "no", "0", "incorrect", "wrong"):
                p.outcome = False
            else:
                print(f"⚠️ Unknown outcome '{args.outcome}'. Use: true/false/yes/no")
                return

            p.resolved_at = datetime.now().isoformat()
            save_predictions(predictions)
            brier = p.brier_score()
            print(f"✅ Resolved [{p.id}]: {p.status()}")
            print(f"   Brier score: {brier:.3f} | {p.calibration_note()}")
            return

    print(f"❌ Prediction '{target_id}' not found.")


def cmd_score(args):
    predictions = load_predictions()
    resolved = [p for p in predictions if p.outcome is not None]

    if not resolved:
        print("No resolved predictions yet.")
        return

    scores = [p.brier_score() for p in resolved]
    mean_brier = sum(scores) / len(scores)
    correct = sum(1 for p in resolved if (p.outcome and p.confidence >= 0.5) or
                  (not p.outcome and p.confidence < 0.5))
    accuracy = correct / len(resolved)

    print(f"\n📊 CALIBRATION REPORT")
    print(f"{'─'*40}")
    print(f"Total predictions: {len(predictions)}")
    print(f"Resolved:          {len(resolved)}")
    print(f"Pending:           {len(predictions) - len(resolved)}")
    print(f"")
    print(f"Mean Brier Score:  {mean_brier:.4f}  (0=perfect, 0.25=random, 2=worst)")
    print(f"Directional Acc:   {accuracy:.1%}  (predicted direction)")

    # Calibration by confidence bucket
    buckets = {
        "90-100%": [p for p in resolved if p.confidence >= 0.9],
        "70-89%":  [p for p in resolved if 0.7 <= p.confidence < 0.9],
        "50-69%":  [p for p in resolved if 0.5 <= p.confidence < 0.7],
        "30-49%":  [p for p in resolved if 0.3 <= p.confidence < 0.5],
        "0-29%":   [p for p in resolved if p.confidence < 0.3],
    }

    print(f"\n📈 Calibration by Confidence:")
    for bucket, preds in buckets.items():
        if preds:
            correct_in_bucket = sum(1 for p in preds if p.outcome)
            actual_rate = correct_in_bucket / len(preds)
            mid_conf = preds[0].confidence  # rough
            bar = "█" * int(actual_rate * 20)
            print(f"  {bucket}: {correct_in_bucket}/{len(preds)} correct ({actual_rate:.0%} actual) {bar}")

    # Tag-based breakdown
    all_tags = set(tag for p in resolved for tag in p.tags)
    if all_tags:
        print(f"\n🏷 By Tag:")
        for tag in sorted(all_tags):
            tag_preds = [p for p in resolved if tag in p.tags]
            tag_brier = sum(p.brier_score() for p in tag_preds) / len(tag_preds)
            tag_correct = sum(1 for p in tag_preds if (p.outcome and p.confidence >= 0.5) or
                              (not p.outcome and p.confidence < 0.5))
            print(f"  {tag}: {tag_correct}/{len(tag_preds)} correct, Brier={tag_brier:.3f}")


def cmd_report(args):
    """Generate a markdown report of all predictions."""
    predictions = load_predictions()
    now = datetime.now().strftime("%Y-%m-%d %H:%M")

    lines = [f"# Prediction Tracker Report", f"**Generated:** {now}\n"]

    pending = [p for p in predictions if p.outcome is None]
    resolved = [p for p in predictions if p.outcome is not None]

    if pending:
        lines.append(f"## ⏳ Active Predictions ({len(pending)})\n")
        for p in sorted(pending, key=lambda x: -x.confidence):
            conf_pct = int(p.confidence * 100)
            deadline_str = f" | Due: {p.deadline}" if p.deadline else ""
            tags_str = f" | Tags: {', '.join(p.tags)}" if p.tags else ""
            lines.append(f"**[{p.id}]** {conf_pct}% — {p.claim}{deadline_str}{tags_str}")
            if p.notes:
                lines.append(f"> *{p.notes}*")
            lines.append("")

    if resolved:
        lines.append(f"## 🏁 Resolved Predictions ({len(resolved)})\n")
        scores = [p.brier_score() for p in resolved]
        mean_brier = sum(scores) / len(scores)
        lines.append(f"**Mean Brier Score: {mean_brier:.4f}** (0=perfect, 0.25=random)")
        lines.append("")

        for p in sorted(resolved, key=lambda x: x.resolved_at or ""):
            conf_pct = int(p.confidence * 100)
            brier = p.brier_score()
            lines.append(f"**[{p.id}]** {p.status()} — {conf_pct}% — {p.claim}")
            lines.append(f"> Brier: {brier:.3f} | {p.calibration_note()}")
            lines.append("")

    report = "\n".join(lines)
    print(report)

    if args.output:
        with open(args.output, "w") as f:
            f.write(report)
        print(f"\n✅ Report saved to {args.output}")


def cmd_import(args):
    """Import predictions from a JSON file."""
    with open(args.file) as f:
        data = json.load(f)

    predictions = load_predictions()
    existing_ids = {p.id for p in predictions}
    added = 0

    for item in data:
        p = Prediction(**item)
        if p.id not in existing_ids:
            predictions.append(p)
            added += 1

    save_predictions(predictions)
    print(f"✅ Imported {added} predictions.")


def main():
    parser = argparse.ArgumentParser(
        description="predictor — Brier Score Prediction Tracker",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  predictor add "Oil hits $100 by March 20" --confidence 0.80 --deadline 2026-03-20 --tags oil,economy
  predictor add "Iran agrees to ceasefire" --confidence 0.35 --tags geopolitics,iran
  predictor list
  predictor list --status pending --tags oil
  predictor resolve abc123 --outcome false
  predictor score
  predictor report --output report.md
        """
    )
    subparsers = parser.add_subparsers(dest="command")

    # add
    add_p = subparsers.add_parser("add", help="Add a new prediction")
    add_p.add_argument("claim", help="What you're predicting")
    add_p.add_argument("--confidence", type=float, required=True,
                       help="Your confidence (0.0-1.0) that this is TRUE")
    add_p.add_argument("--deadline", help="When this will be decided (YYYY-MM-DD)")
    add_p.add_argument("--tags", help="Comma-separated tags")
    add_p.add_argument("--notes", help="Additional context/reasoning")

    # list
    list_p = subparsers.add_parser("list", help="List predictions")
    list_p.add_argument("--tags", help="Filter by tags (comma-separated)")
    list_p.add_argument("--status", choices=["pending", "resolved"], help="Filter by status")

    # resolve
    resolve_p = subparsers.add_parser("resolve", help="Resolve a prediction with outcome")
    resolve_p.add_argument("id", help="Prediction ID (or prefix)")
    resolve_p.add_argument("--outcome", required=True,
                           help="true/false/yes/no/correct/wrong")

    # score
    score_p = subparsers.add_parser("score", help="Show calibration scores")

    # report
    report_p = subparsers.add_parser("report", help="Generate markdown report")
    report_p.add_argument("--output", help="Save report to file")

    # import
    import_p = subparsers.add_parser("import", help="Import predictions from JSON")
    import_p.add_argument("file", help="JSON file to import")

    args = parser.parse_args()

    if args.command == "add":
        if not 0.0 <= args.confidence <= 1.0:
            print("⚠️ Confidence must be between 0.0 and 1.0")
            sys.exit(1)
        cmd_add(args)
    elif args.command == "list":
        cmd_list(args)
    elif args.command == "resolve":
        cmd_resolve(args)
    elif args.command == "score":
        cmd_score(args)
    elif args.command == "report":
        cmd_report(args)
    elif args.command == "import":
        cmd_import(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
