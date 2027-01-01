#!/usr/bin/env python3
"""Extract user and assistant messages from Hermes session export JSONL.

Expects the output of `hermes sessions export --format jsonl` (one session
object per line, each with a `messages` list of {role, content} entries).

Usage: extract-conversations.py <export-dir> <output-dir> [options]

Options:
  --batches N        Number of batch manifests to create (default: 5)
  --from YYYY-MM-DD  Include sessions modified on or after this date
  --to YYYY-MM-DD    Include sessions modified on or before this date
  --min-size BYTES   Minimum file size in bytes (default: 500)

Output:
  <output-dir>/000_<name>.txt  — extracted messages per session file
  <output-dir>/batches/batch_0.txt ... batch_N.txt — file lists for each batch
"""

import argparse
import json
import os
import sys
import glob
from datetime import date, datetime


def extract_messages(fpath: str) -> list[str]:
    """Extract user and assistant text messages from a Hermes export JSONL file."""
    messages = []
    with open(fpath, encoding="utf-8") as f:
        for line in f:
            try:
                d = json.loads(line)
            except (json.JSONDecodeError, ValueError):
                continue

            # Hermes export: one session per line with a `messages` array.
            session_messages = d.get("messages")
            if isinstance(session_messages, list):
                for m in session_messages:
                    if not isinstance(m, dict):
                        continue
                    role = m.get("role")
                    if role not in ("user", "assistant"):
                        continue
                    content = m.get("content")
                    texts = []
                    if isinstance(content, str):
                        texts.append(content)
                    elif isinstance(content, list):
                        for c in content:
                            if isinstance(c, dict) and c.get("type") in ("text", "input_text", "output_text"):
                                texts.append(c.get("text", ""))
                    for t in texts:
                        clean = t.strip()
                        if not clean or len(clean) <= 10:
                            continue
                        if clean.startswith("<system-reminder>") and clean.endswith("</system-reminder>"):
                            continue
                        cap = 3000 if role == "user" else 800
                        messages.append(f"[{role.upper()}]: {t[:cap]}")
                continue

            # Bare message-per-line JSONL fallback.
            role = d.get("role")
            if role not in ("user", "assistant"):
                continue
            content = d.get("content")
            if isinstance(content, str):
                clean = content.strip()
                if clean and len(clean) > 10:
                    cap = 3000 if role == "user" else 800
                    messages.append(f"[{role.upper()}]: {content[:cap]}")

    return messages


def file_mod_date(fpath: str) -> date:
    return datetime.fromtimestamp(os.path.getmtime(fpath)).date()


def main():
    parser = argparse.ArgumentParser(
        description="Extract messages from Hermes session export JSONL files."
    )
    parser.add_argument("project_dir", help="Directory containing Hermes .jsonl export files")
    parser.add_argument("output_dir", help="Directory to write extracted conversations")
    parser.add_argument("--batches", type=int, default=5, help="Number of batch manifests (default: 5)")
    parser.add_argument("--from", dest="from_date", type=date.fromisoformat,
                        help="Include sessions modified on or after this date (YYYY-MM-DD)")
    parser.add_argument("--to", dest="to_date", type=date.fromisoformat,
                        help="Include sessions modified on or before this date (YYYY-MM-DD)")
    parser.add_argument("--min-size", type=int, default=500,
                        help="Minimum file size in bytes (default: 500)")

    args = parser.parse_args()

    os.makedirs(args.output_dir, exist_ok=True)

    files = []
    for f in glob.glob(f"{args.project_dir}/*.jsonl"):
        if os.path.getsize(f) < args.min_size:
            continue
        if args.from_date or args.to_date:
            mod = file_mod_date(f)
            if args.from_date and mod < args.from_date:
                continue
            if args.to_date and mod > args.to_date:
                continue
        files.append(f)

    files.sort(key=os.path.getmtime, reverse=True)

    date_desc = ""
    if args.from_date and args.to_date:
        date_desc = f" (from {args.from_date} to {args.to_date})"
    elif args.from_date:
        date_desc = f" (from {args.from_date})"
    elif args.to_date:
        date_desc = f" (to {args.to_date})"
    print(f"Found {len(files)} non-empty session exports{date_desc}", file=sys.stderr)

    extracted = []
    for idx, fpath in enumerate(files):
        fname = os.path.basename(fpath).replace(".jsonl", "")
        out_path = f"{args.output_dir}/{idx:03d}_{fname}.txt"
        messages = extract_messages(fpath)
        if messages:
            with open(out_path, "w", encoding="utf-8") as out:
                out.write("\n\n".join(messages))
            extracted.append(out_path)

    print(f"Extracted {len(extracted)} sessions with content", file=sys.stderr)

    batch_dir = f"{args.output_dir}/batches"
    os.makedirs(batch_dir, exist_ok=True)
    batch_size = max(1, (len(extracted) + args.batches - 1) // args.batches)

    for b in range(args.batches):
        batch_files = extracted[b * batch_size : (b + 1) * batch_size]
        if not batch_files:
            continue
        manifest = f"{batch_dir}/batch_{b}.txt"
        with open(manifest, "w", encoding="utf-8") as mf:
            mf.write("\n".join(batch_files) + "\n")
        print(f"Batch {b}: {len(batch_files)} sessions", file=sys.stderr)

    print(args.output_dir)


if __name__ == "__main__":
    main()
