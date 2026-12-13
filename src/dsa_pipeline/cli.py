from __future__ import annotations

import argparse
import logging
from datetime import date

from dotenv import load_dotenv

from .ingest import ingest_date, iter_dates


def parse_date(value: str) -> date:
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"invalid ISO date: {value}") from exc


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Ingest DSA daily dumps")
    parser.add_argument("--date", type=parse_date, help="single partition date")
    parser.add_argument("--start", type=parse_date, help="first backfill date")
    parser.add_argument("--end", type=parse_date, help="last backfill date")
    parser.add_argument("--source", help="optional local fixture ZIP or Parquet path")
    return parser


def main() -> None:
    load_dotenv()
    logging.basicConfig(level=logging.INFO)
    args = build_parser().parse_args()
    if args.date:
        if args.start or args.end:
            raise SystemExit("use --date alone or --start/--end, not both")
        dates = [args.date]
    elif args.start and args.end:
        if args.start > args.end:
            raise SystemExit("--start must be on or before --end")
        dates = list(iter_dates(args.start, args.end))
    else:
        raise SystemExit("provide --date or both --start and --end")

    for date_value in dates:
        print(ingest_date(date_value, args.source))
