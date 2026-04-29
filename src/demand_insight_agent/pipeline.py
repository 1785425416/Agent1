from __future__ import annotations

from pathlib import Path
from typing import Optional

from .agents import QAAgent, ProductAgent, PrototypeAgent, ReasoningAgent, ResearchAgent
from .models import AgentRunResult


class DemandInsightPipeline:
    """Orchestrates the full multi-agent workflow."""

    def __init__(
        self,
        research_agent: Optional[ResearchAgent] = None,
        reasoning_agent: Optional[ReasoningAgent] = None,
        product_agent: Optional[ProductAgent] = None,
        prototype_agent: Optional[PrototypeAgent] = None,
        qa_agent: Optional[QAAgent] = None,
    ) -> None:
        self.research_agent = research_agent or ResearchAgent()
        self.reasoning_agent = reasoning_agent or ReasoningAgent()
        self.product_agent = product_agent or ProductAgent()
        self.prototype_agent = prototype_agent or PrototypeAgent()
        self.qa_agent = qa_agent or QAAgent()

    def run(self, input_dir: Path, project: str, max_pain_points: int = 5) -> AgentRunResult:
        evidence = self.research_agent.run(input_dir)
        pain_points = self.reasoning_agent.run(evidence, max_pain_points=max_pain_points)
        requirements = self.product_agent.run(project, pain_points)
        prototype = self.prototype_agent.run(project, requirements)
        test_cases, risks, metrics = self.qa_agent.run(requirements)

        return AgentRunResult(
            project=project,
            evidence=evidence,
            pain_points=pain_points,
            requirements=requirements,
            prototype=prototype,
            test_cases=test_cases,
            risks=risks,
            metrics=metrics,
        )
