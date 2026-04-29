from __future__ import annotations

import argparse
from pathlib import Path
from typing import List, Optional

from .pipeline import DemandInsightPipeline
from .report import ReportWriter


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="demand-insight-agent",
        description="Turn raw feedback files into pain points, PRD, prototype plan, and QA cases.",
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=Path("samples"),
        help="Directory containing .txt or .md feedback files.",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=Path("reports"),
        help="Directory where generated reports will be written.",
    )
    parser.add_argument(
        "--project",
        default="AI Study Planner",
        help="Project name used in the generated PRD.",
    )
    parser.add_argument(
        "--max-pain-points",
        type=int,
        default=5,
        help="Maximum number of pain points to keep.",
    )
    return parser


def main(argv: Optional[List[str]] = None) -> None:
    args = build_parser().parse_args(argv)
    pipeline = DemandInsightPipeline()
    result = pipeline.run(
        input_dir=args.input,
        project=args.project,
        max_pain_points=args.max_pain_points,
    )
    markdown_path, json_path = ReportWriter().write(result, args.out)

    print("Demand insight workflow completed.")
    print(f"Markdown report: {markdown_path}")
    print(f"JSON export: {json_path}")


if __name__ == "__main__":
    main()
