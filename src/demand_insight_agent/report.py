from __future__ import annotations

import json
from pathlib import Path

from .models import AgentRunResult, to_dict


class ReportWriter:
    def write(self, result: AgentRunResult, output_dir: Path) -> tuple[Path, Path]:
        output_dir.mkdir(parents=True, exist_ok=True)
        markdown_path = output_dir / "demand_report.md"
        json_path = output_dir / "analysis.json"

        markdown_path.write_text(self.to_markdown(result), encoding="utf-8")
        json_path.write_text(
            json.dumps(to_dict(result), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        return markdown_path, json_path

    def to_markdown(self, result: AgentRunResult) -> str:
        lines: list[str] = [
            f"# {result.project} Demand Insight Report",
            "",
            "## Executive Summary",
            "",
            (
                f"本报告由多 Agent 工作流自动生成，共分析 {len(result.evidence)} 条证据，"
                f"识别 {len(result.pain_points)} 个高优痛点，沉淀 {len(result.requirements)} 条产品需求，"
                f"并生成 {len(result.test_cases)} 条测试用例。"
            ),
            "",
            "## Agent Workflow",
            "",
            "| Step | Agent | Output |",
            "| --- | --- | --- |",
            "| 1 | ResearchAgent | 结构化证据、标签、关键词、情绪 |",
            "| 2 | ReasoningAgent | 痛点聚类、优先级评分、推理链 |",
            "| 3 | ProductAgent | PRD、用户故事、验收标准、指标 |",
            "| 4 | PrototypeAgent | 低保真页面结构和交互路径 |",
            "| 5 | QAAgent | 测试用例、风险清单、上线指标 |",
            "",
            "## Top Pain Points",
            "",
            "| Rank | Pain Point | Score | Evidence | Sources |",
            "| --- | --- | ---: | ---: | ---: |",
        ]

        for index, pain_point in enumerate(result.pain_points, start=1):
            lines.append(
                f"| {index} | {pain_point.title} | {pain_point.score:.1f} | "
                f"{pain_point.frequency} | {pain_point.source_count} |"
            )

        lines.extend(["", "## Reasoning Chains", ""])
        for pain_point in result.pain_points:
            lines.extend(
                [
                    f"### {pain_point.id} {pain_point.title}",
                    "",
                    pain_point.summary,
                    "",
                    f"- User impact: {pain_point.user_impact}",
                    f"- Evidence IDs: {', '.join(pain_point.evidence_ids)}",
                ]
            )
            for step in pain_point.reasoning_chain:
                lines.append(f"- {step}")
            lines.append("")

        lines.extend(["## Product Requirements", ""])
        for requirement in result.requirements:
            lines.extend(
                [
                    f"### {requirement.id} {requirement.title}",
                    "",
                    f"**User story:** {requirement.user_story}",
                    "",
                    "**Acceptance criteria:**",
                ]
            )
            for criterion in requirement.acceptance_criteria:
                lines.append(f"- {criterion}")
            lines.append("")
            lines.append("**Success metrics:**")
            for metric in requirement.metrics:
                lines.append(f"- {metric}")
            lines.append("")

        lines.extend(["## Low-Fidelity Prototype Plan", ""])
        for screen in result.prototype:
            lines.extend(
                [
                    f"### {screen.name}",
                    "",
                    f"- Goal: {screen.goal}",
                    f"- Components: {', '.join(screen.components)}",
                    f"- Interactions: {', '.join(screen.interactions)}",
                    "",
                ]
            )

        lines.extend(
            [
                "## QA Test Cases",
                "",
                "| ID | Priority | Title | Expected Result |",
                "| --- | --- | --- | --- |",
            ]
        )
        for test_case in result.test_cases:
            lines.append(
                f"| {test_case.id} | {test_case.priority} | {test_case.title} | "
                f"{test_case.expected_result} |"
            )

        lines.extend(["", "## Risks", ""])
        for risk in result.risks:
            lines.append(f"- {risk}")

        lines.extend(["", "## Launch Metrics", ""])
        for metric in result.metrics:
            lines.append(f"- {metric}")

        lines.extend(["", "## Evidence Map", ""])
        for item in result.evidence:
            lines.extend(
                [
                    f"### {item.id} from {item.source}",
                    "",
                    f"- Sentiment: {item.sentiment}",
                    f"- Tags: {', '.join(item.tags)}",
                    f"- Keywords: {', '.join(item.keywords) if item.keywords else 'none'}",
                    f"- Text: {item.text}",
                    "",
                ]
            )

        return "\n".join(lines)

