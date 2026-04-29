from __future__ import annotations

import re
from collections import Counter, defaultdict
from pathlib import Path

from .models import Evidence, PainPoint, ProductRequirement, PrototypeScreen, TestCase


TAG_KEYWORDS: dict[str, list[str]] = {
    "planning": ["计划", "规划", "安排", "目标", "周计划", "学习路线", "roadmap", "plan"],
    "tracking": ["进度", "打卡", "跟踪", "复盘", "提醒", "延期", "deadline", "progress"],
    "search": ["搜索", "查找", "找不到", "检索", "资料", "笔记", "search", "find"],
    "quality": ["质量", "错误", "不准", "遗漏", "重复", "混乱", "准确", "wrong", "missing"],
    "collaboration": ["协作", "同步", "评论", "共享", "团队", "交接", "collaboration", "share"],
    "efficiency": ["慢", "耗时", "低效", "重复", "手工", "麻烦", "slow", "manual"],
}

TAG_LABELS: dict[str, str] = {
    "planning": "学习计划难以持续推进",
    "tracking": "进度跟踪和复盘成本高",
    "search": "资料检索和知识回收效率低",
    "quality": "输出质量不稳定且缺少校验",
    "collaboration": "多人协作交接信息容易丢失",
    "efficiency": "重复整理工作占用大量时间",
    "general": "需求资料分散且缺少结构化沉淀",
}

NEGATIVE_WORDS = [
    "不会",
    "不能",
    "没有",
    "找不到",
    "太慢",
    "慢",
    "麻烦",
    "困难",
    "混乱",
    "遗漏",
    "重复",
    "低效",
    "失败",
    "担心",
    "崩溃",
    "卡",
]

POSITIVE_WORDS = ["好用", "清晰", "提升", "节省", "准确", "喜欢", "有效", "稳定"]


class BaseAgent:
    role = "BaseAgent"
    goal = "Run one step in the demand insight workflow."

    def log_prefix(self) -> str:
        return f"[{self.role}]"


class ResearchAgent(BaseAgent):
    role = "ResearchAgent"
    goal = "Collect raw feedback and convert it into normalized evidence."

    def run(self, input_dir: Path) -> list[Evidence]:
        if not input_dir.exists():
            raise FileNotFoundError(f"Input directory does not exist: {input_dir}")

        text_files = sorted(input_dir.glob("*.txt")) + sorted(input_dir.glob("*.md"))
        evidence: list[Evidence] = []
        counter = 1

        for file_path in text_files:
            source = file_path.stem
            for item in self._split_feedback_items(file_path.read_text(encoding="utf-8")):
                keywords = self._extract_keywords(item)
                tags = self._infer_tags(item, keywords)
                sentiment = self._infer_sentiment(item)
                evidence.append(
                    Evidence(
                        id=f"E{counter:03d}",
                        source=source,
                        text=item,
                        sentiment=sentiment,
                        tags=tags,
                        keywords=keywords,
                    )
                )
                counter += 1

        if not evidence:
            raise ValueError(f"No feedback items found in {input_dir}")

        return evidence

    def _split_feedback_items(self, content: str) -> list[str]:
        items: list[str] = []
        for raw_line in content.splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue
            line = re.sub(r"^[-*0-9.、\s]+", "", line).strip()
            if len(line) >= 8:
                items.append(line)
        return items

    def _extract_keywords(self, text: str) -> list[str]:
        matched: list[str] = []
        lower_text = text.lower()
        for words in TAG_KEYWORDS.values():
            for word in words:
                if word.lower() in lower_text:
                    matched.append(word)

        english_words = re.findall(r"[a-zA-Z][a-zA-Z0-9_-]{2,}", text)
        for word in english_words:
            if word.lower() not in {item.lower() for item in matched}:
                matched.append(word)

        return matched[:8]

    def _infer_tags(self, text: str, keywords: list[str]) -> list[str]:
        lower_text = text.lower()
        scores: Counter[str] = Counter()
        for tag, words in TAG_KEYWORDS.items():
            for word in words:
                if word.lower() in lower_text:
                    scores[tag] += 1
        if not scores and keywords:
            return ["general"]
        if not scores:
            return ["general"]
        return [tag for tag, _ in scores.most_common(3)]

    def _infer_sentiment(self, text: str) -> str:
        negative = sum(1 for word in NEGATIVE_WORDS if word in text)
        positive = sum(1 for word in POSITIVE_WORDS if word in text)
        if negative > positive:
            return "negative"
        if positive > negative:
            return "positive"
        return "neutral"


class ReasoningAgent(BaseAgent):
    role = "ReasoningAgent"
    goal = "Cluster evidence, score pain points, and create traceable reasoning chains."

    def run(self, evidence: list[Evidence], max_pain_points: int = 5) -> list[PainPoint]:
        groups: dict[str, list[Evidence]] = defaultdict(list)
        for item in evidence:
            primary_tag = item.tags[0] if item.tags else "general"
            groups[primary_tag].append(item)

        pain_points = [
            self._build_pain_point(index, tag, items)
            for index, (tag, items) in enumerate(groups.items(), start=1)
        ]
        pain_points.sort(key=lambda item: item.score, reverse=True)
        return pain_points[:max_pain_points]

    def _build_pain_point(self, index: int, tag: str, items: list[Evidence]) -> PainPoint:
        source_count = len({item.source for item in items})
        negative_count = sum(1 for item in items if item.sentiment == "negative")
        keyword_counter: Counter[str] = Counter(
            keyword
            for item in items
            for keyword in item.keywords
        )
        top_keywords = [word for word, _ in keyword_counter.most_common(4)]
        score = min(10.0, round(len(items) * 1.4 + source_count * 1.2 + negative_count * 1.8, 1))
        title = TAG_LABELS.get(tag, TAG_LABELS["general"])
        summary = self._summarize(tag, items, top_keywords)
        evidence_ids = [item.id for item in items]

        reasoning_chain = [
            f"在 {source_count} 个来源中发现 {len(items)} 条相关证据，说明这不是单点反馈。",
            f"高频关键词包括：{', '.join(top_keywords) if top_keywords else '暂无显著关键词'}。",
            f"其中 {negative_count} 条带有明显负向表达，优先级评分为 {score}/10。",
            f"如果不处理，会继续增加用户从想法到可执行任务之间的整理成本。",
        ]

        return PainPoint(
            id=f"P{index:02d}",
            title=title,
            summary=summary,
            tag=tag,
            score=score,
            frequency=len(items),
            source_count=source_count,
            evidence_ids=evidence_ids,
            reasoning_chain=reasoning_chain,
            user_impact=self._impact_for(tag),
        )

    def _summarize(self, tag: str, items: list[Evidence], keywords: list[str]) -> str:
        label = TAG_LABELS.get(tag, TAG_LABELS["general"])
        keyword_text = "、".join(keywords) if keywords else "分散反馈"
        return f"{label}。相关反馈集中在 {keyword_text}，影响用户把信息转化为稳定行动。"

    def _impact_for(self, tag: str) -> str:
        impacts = {
            "planning": "用户难以从长期目标拆解出当天能执行的任务。",
            "tracking": "用户无法及时发现延期和薄弱环节，复盘成本升高。",
            "search": "旧资料无法被重新利用，重复学习和重复搜索增加。",
            "quality": "团队不敢直接采用生成内容，需要额外人工校验。",
            "collaboration": "多人交接时上下文丢失，结论难以追溯。",
            "efficiency": "大量时间消耗在搬运、整理和格式化资料上。",
        }
        return impacts.get(tag, "需求无法沉淀成稳定、可复用的产品决策。")


class ProductAgent(BaseAgent):
    role = "ProductAgent"
    goal = "Turn top pain points into product requirements and measurable acceptance criteria."

    def run(self, project: str, pain_points: list[PainPoint]) -> list[ProductRequirement]:
        requirements: list[ProductRequirement] = []
        for index, pain_point in enumerate(pain_points, start=1):
            requirements.append(
                ProductRequirement(
                    id=f"R{index:02d}",
                    title=self._requirement_title(project, pain_point),
                    user_story=self._user_story(pain_point),
                    acceptance_criteria=self._acceptance_criteria(pain_point),
                    metrics=self._metrics(pain_point),
                    related_pain_point_id=pain_point.id,
                )
            )
        return requirements

    def _requirement_title(self, project: str, pain_point: PainPoint) -> str:
        return f"{project} - {pain_point.title}解决方案"

    def _user_story(self, pain_point: PainPoint) -> str:
        return (
            f"作为目标用户，我希望系统能自动识别“{pain_point.title}”相关问题，"
            f"并给出可执行建议，从而降低手工分析和持续跟进成本。"
        )

    def _acceptance_criteria(self, pain_point: PainPoint) -> list[str]:
        return [
            f"给定至少 {min(3, pain_point.frequency)} 条相关证据，系统能聚合成一个可读的痛点摘要。",
            "每个痛点必须展示证据 ID，用户可以追溯到原始反馈。",
            "系统必须输出优先级评分，并说明评分依据。",
            "系统必须给出至少 2 条可验证的验收标准或指标。",
        ]

    def _metrics(self, pain_point: PainPoint) -> list[str]:
        return [
            "需求整理耗时下降 50% 以上",
            "痛点结论证据可追溯率达到 100%",
            f"与“{pain_point.title}”相关的重复反馈量下降 30%",
        ]


class PrototypeAgent(BaseAgent):
    role = "PrototypeAgent"
    goal = "Create low-fidelity screen plans and interaction paths."

    def run(self, project: str, requirements: list[ProductRequirement]) -> list[PrototypeScreen]:
        return [
            PrototypeScreen(
                name="Evidence Inbox",
                goal="集中导入和查看原始反馈材料。",
                components=["文件导入区", "来源筛选器", "证据列表", "情绪和标签标记"],
                interactions=["拖入 txt/md 文件后自动解析", "点击证据 ID 查看原文"],
            ),
            PrototypeScreen(
                name="Pain Point Board",
                goal="展示按优先级排序的高频痛点。",
                components=["痛点排行榜", "评分解释", "关键词云", "证据引用侧栏"],
                interactions=["点击痛点展开推理链", "按来源或标签过滤痛点"],
            ),
            PrototypeScreen(
                name="PRD Workspace",
                goal="把痛点转成 PRD、用户故事和验收标准。",
                components=["需求卡片", "用户故事编辑区", "验收标准列表", "指标面板"],
                interactions=["选择痛点生成需求", "手动调整后导出 Markdown"],
            ),
            PrototypeScreen(
                name="QA Checklist",
                goal="根据需求自动生成测试用例和上线风险。",
                components=["测试用例表", "风险清单", "上线指标", "负责人状态"],
                interactions=["按优先级筛选测试", "将测试项标记为已确认"],
            ),
        ]


class QAAgent(BaseAgent):
    role = "QAAgent"
    goal = "Generate test cases, risk list, and launch metrics from requirements."

    def run(self, requirements: list[ProductRequirement]) -> tuple[list[TestCase], list[str], list[str]]:
        test_cases: list[TestCase] = []
        for index, requirement in enumerate(requirements, start=1):
            test_cases.append(
                TestCase(
                    id=f"T{index:02d}",
                    title=f"验证 {requirement.title}",
                    priority="P0" if index <= 2 else "P1",
                    steps=[
                        "准备包含多来源反馈的输入文件。",
                        "运行 Agent 工作流生成分析报告。",
                        "检查报告中的痛点、证据 ID、推理链和验收标准。",
                    ],
                    expected_result=(
                        "报告能稳定生成，并且需求内容与对应痛点、证据 ID 保持一致。"
                    ),
                    related_requirement_id=requirement.id,
                )
            )

        risks = [
            "输入资料过少时，痛点评分可能被单一来源放大。",
            "纯关键词聚类无法理解复杂语义，需要在生产环境接入 LLM 或人工 Review。",
            "生成的 PRD 是初稿，关键业务约束仍需要产品负责人确认。",
        ]
        metrics = [
            "从原始资料到 PRD 初稿的平均耗时",
            "痛点结论被产品负责人采纳的比例",
            "测试用例覆盖到的高优需求比例",
        ]
        return test_cases, risks, metrics

