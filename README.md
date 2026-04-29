# Demand Insight Agent

一个多 Agent 需求洞察项目。它把用户反馈、客服工单、竞品记录等原始文本，自动整理成痛点分析、推理链、PRD、低保真原型结构和测试用例。

这个项目适合用来回答“你使用 Agent 或 AI 驱动构建了什么成果”：它不是单纯生成文案，而是把需求分析中的多个环节拆成不同 Agent，并通过结构化数据在 Agent 之间流转。

## 核心痛点

产品早期需求资料通常很分散：用户访谈、客服记录、竞品观察、历史 issue 分布在不同地方。人工整理容易遗漏证据，也很难把“原始反馈 -> 高频痛点 -> 功能方案 -> 验收测试”完整串起来。

## 逻辑链路

1. `ResearchAgent` 读取原始材料，抽取证据、标签、关键词和情绪倾向。
2. `ReasoningAgent` 按场景聚类，计算痛点优先级，并生成可追溯推理链。
3. `ProductAgent` 把高优痛点转成 PRD、用户故事、功能需求和验收标准。
4. `PrototypeAgent` 输出低保真页面结构和关键交互。
5. `QAAgent` 反向生成测试用例、风险清单和上线指标。

## 快速开始

```bash
cd demand_insight_agent
python -m venv .venv
.\.venv\Scripts\activate
pip install -e ".[dev]"
python -m demand_insight_agent --input samples --out reports --project "AI Study Planner"
```

运行后会生成：

- `reports/demand_report.md`：完整需求洞察报告
- `reports/analysis.json`：结构化中间结果，方便二次开发

也可以直接运行测试：

```bash
python -m pytest
```

## 示例输出片段

```markdown
## Top Pain Points

| Rank | Pain Point | Score | Evidence |
| --- | --- | ---: | ---: |
| 1 | 学习计划难以持续推进 | 9.5 | 5 |

## Product Requirements

- As a learner, I want the system to turn scattered study notes into weekly tasks, so that I can keep progress visible.
- Acceptance: Given at least 3 evidence items, the agent should generate a prioritized weekly plan with measurable checkpoints.
```

## 项目亮点

- 完全离线可运行，适合演示和开源。
- 用 Agent 角色拆分真实产品工作流，而不是只做聊天机器人。
- 每个痛点都保留证据 ID 和推理链，便于复盘。
- 输出 PRD、原型结构和测试用例，覆盖产品到研发的完整交接材料。

## 可扩展方向

- 接入 LLM API，让每个 Agent 的生成质量更强。
- 把 `analysis.json` 接到前端，做成可视化需求看板。
- 支持导入 GitHub Issues、飞书文档、客服系统或问卷结果。
- 增加人工 Review 节点，让产品经理确认后再生成开发任务。
