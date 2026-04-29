from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class Evidence:
    id: str
    source: str
    text: str
    sentiment: str
    tags: list[str]
    keywords: list[str]


@dataclass
class PainPoint:
    id: str
    title: str
    summary: str
    tag: str
    score: float
    frequency: int
    source_count: int
    evidence_ids: list[str]
    reasoning_chain: list[str]
    user_impact: str


@dataclass
class ProductRequirement:
    id: str
    title: str
    user_story: str
    acceptance_criteria: list[str]
    metrics: list[str]
    related_pain_point_id: str


@dataclass
class PrototypeScreen:
    name: str
    goal: str
    components: list[str]
    interactions: list[str]


@dataclass
class TestCase:
    id: str
    title: str
    priority: str
    steps: list[str]
    expected_result: str
    related_requirement_id: str


@dataclass
class AgentRunResult:
    project: str
    evidence: list[Evidence] = field(default_factory=list)
    pain_points: list[PainPoint] = field(default_factory=list)
    requirements: list[ProductRequirement] = field(default_factory=list)
    prototype: list[PrototypeScreen] = field(default_factory=list)
    test_cases: list[TestCase] = field(default_factory=list)
    risks: list[str] = field(default_factory=list)
    metrics: list[str] = field(default_factory=list)


def to_dict(value: Any) -> Any:
    if hasattr(value, "__dataclass_fields__"):
        return {
            key: to_dict(getattr(value, key))
            for key in value.__dataclass_fields__
        }
    if isinstance(value, list):
        return [to_dict(item) for item in value]
    if isinstance(value, dict):
        return {key: to_dict(item) for key, item in value.items()}
    return value
