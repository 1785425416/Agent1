from pathlib import Path

from demand_insight_agent.pipeline import DemandInsightPipeline
from demand_insight_agent.report import ReportWriter


def test_pipeline_generates_requirements(tmp_path: Path) -> None:
    input_dir = tmp_path / "input"
    input_dir.mkdir()
    (input_dir / "feedback.txt").write_text(
        "\n".join(
            [
                "- 学习计划总是中断，希望可以自动拆成本周计划。",
                "- 查找旧笔记很麻烦，经常找不到资料。",
                "- 复盘进度需要手工整理，太慢了。",
            ]
        ),
        encoding="utf-8",
    )

    result = DemandInsightPipeline().run(input_dir, "Test Project")

    assert result.evidence
    assert result.pain_points
    assert result.requirements
    assert result.prototype
    assert result.test_cases


def test_report_writer_outputs_markdown_and_json(tmp_path: Path) -> None:
    input_dir = tmp_path / "input"
    output_dir = tmp_path / "reports"
    input_dir.mkdir()
    (input_dir / "feedback.txt").write_text(
        "- 用户反馈计划混乱，需要进度提醒和复盘报告。",
        encoding="utf-8",
    )

    result = DemandInsightPipeline().run(input_dir, "Report Project")
    markdown_path, json_path = ReportWriter().write(result, output_dir)

    assert markdown_path.exists()
    assert json_path.exists()
    assert "Report Project" in markdown_path.read_text(encoding="utf-8")

