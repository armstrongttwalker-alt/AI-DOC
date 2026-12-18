# 用 Claude Code 多 Agent 机制组建技术文档团队：现有方案与边界

这是一个可以落地的方案，但不是开箱即用的产品。Claude Code 的 subagent 和 agent team 机制提供了必要的基础设施，Tom Johnson 和 passo.uno 各自给出了不同抽象层次的实现路径，社区已有至少一个专门针对文档场景的参考实现。结论是：**现在就可以搭一个能覆盖文档全流程的多 Agent 团队，但协调逻辑和质量门禁需要你自己定义，不能期望 Agent 自行补全**。

---

## 两种机制，选错代价高

Claude Code 提供两套多 Agent 机制，它们的差异不是量的，而是质的，选错会带来不必要的 token 消耗和协调开销。

**Subagent**：由主 Agent 在单次会话内派生，各自独立上下文窗口，完成后把摘要返回主 Agent。可嵌套最多 3 层，可并行。主 Agent 负责所有协调，subagent 只管执行分配到的任务。适合「让几个 Agent 分头干活，结果汇总给我」的场景。

**Agent Team**：多个 Claude Code 实例并行运行，通过共享任务列表和直接消息互相协调，团队 lead 负责整体任务分解和综合，teammate 之间可以直接通信、互相挑战结论。**这是实验性功能，默认禁用**，需要在 `settings.json` 里设置 `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1` 才能启用。已知的限制包括：会话中断后无法可靠恢复、任务状态可能滞后、不支持嵌套团队（teammate 不能再派生 teammate）、每个 teammate 是完整的 Claude 实例因此 token 消耗远高于 subagent。

**文档团队的选择建议**：大多数文档工作流适合用 subagent，原因是文档任务通常是「分头调研、主 Agent 整合」的结构，不需要 teammate 之间大量横向通信。Agent Team 在「需要多方互相挑战、反复讨论收敛」的场景（如多视角架构评审）才有优势，但文档质量审查更适合用 subagent 的「fresh context 对抗性审查」模式——成本更低，也更稳定。

## 文档全流程的角色分工：有参考实现

社区项目 `claude-code-documentation-crew`（GitHub，19 stars，MIT 许可）给出了一套文档团队的角色定义，六个专用 subagent：

- **Code Analyst**：分析代码库架构，给出结构性洞察
- **Technical Writer**：基于模板撰写文档正文
- **API Specialist**：生成 REST/GraphQL/gRPC 接口文档
- **Security Reviewer**：安全分析与合规说明
- **Doc Diagrammer**：用 Mermaid 生成嵌入 Markdown 的图表
- **Critical Reader**：质量保证与准确性校验

触发方式是一条斜杠命令：`/docs:generate /path/to/project`。工作流八步：需求收集 → 确认 → 工作区准备 → 按项目类型选择 Agent 组合 → 各 Agent 并行执行 → 组装输出 → 图表嵌入 → 质量报告。

需要说明的是：这个项目处于早期，README 里的 clone 链接仍是 `your-org` 占位符，「分钟级生成全套文档」的效果无独立验证。它的价值在于提供了一个可供参考和改造的角色定义框架，而不是一个可以直接部署的生产工具。

## Tom Johnson 的方案：从单一技能开始，逐步编排

Tom Johnson 的方案不是从「搭一个多 Agent 团队」开始，而是从「让一个技能干好一件事」开始，然后让技能之间相互调用。他在 WTD Australia 2026 演讲里展示的「三齿轮循环」是目前文档领域多 Agent 工作流最具体的落地案例：

1. **摩擦分析 Agent**：每晚自动采样 Agent 构建地图平台的日志，定位 Agent 在哪里撞墙（文档问题、harness 问题还是模型问题），自动附上建议并建 bug
2. **分诊 Agent**：把 bug 推送到正确的团队 pod
3. **修复 Agent（`fix-doc-issues`）**：内置专业判断的质量门禁——是否该修、以哪份源文档为准、修改必须融入整页叙述（他的比喻：补墙不能只补一小块）、再由持新上下文的「对抗性」子代理复核、做前后对比测试

这三个 Agent 形成一个自动运行的闭环：日志分析 → 问题归类 → 文档修复 → 新日志继续分析。

他的 subagent 使用原则有两条值得单独记录：

第一，**给技能写目标而不是步骤清单**。「Agent 足够聪明，遇到障碍会自己绕过去，但只有在知道目标是什么的情况下。」过于详细的步骤反而会让 Agent 在步骤失败时卡死，而不是找替代路径。

第二，**每次运行结束加入自我改进循环**。让技能在完成任务后回顾本次遇到的摩擦，生成一份修改清单，汇入 `skill-improvements` 工作区，定期批量提交。多人共享一个技能时，这个循环的速度会成倍加快。

Tom Johnson 验证方式的诚实表述值得记下来：他认为内部技能的正式 eval 增益有限——「技能可能通过 eval 却仍完不成实际任务」。他依赖内置在技能里的校验流程加 SME 最终签核，而不是抽象的基准测试。

## passo.uno 的方案：先跑确定性工具，再让 LLM 过滤

Fabrizio Ferri Benedetti 的四层架构从另一个角度解决同一个问题，他的设计哲学是：**确定性工具跑在前面，LLM 只做过滤而不做发现**。

四层结构：

- **第一层（需求接收）**：交互式收集写作任务和上下文
- **第二层（本地写作辅助）**：写作过程中实时协助
- **第三层（CI 自动化治理）**：分两类——按需触发（PR review、Issue 范围界定、分诊标签）和定期扫描（frontmatter、风格、错别字、过时内容、跨页一致性）
- **第四层（MCP 知识服务器）**：回答关于已发布文档的问题（版本支持状态、两页内容是否矛盾）

第三层的具体实现：Vale（风格检查）、Lychee（链接验证）、Codespell（拼写）、git log（变更历史）这类确定性工具先跑一遍，把结果交给 LLM，让 LLM 在已知有问题的地方做判断，而不是让 LLM 自己扫全文找问题。这样成本低得多，准确率也更高。

他对整套系统最意外的总结：「我做的大部分工作，与其说是关于 AI，不如说是在它周围建造精密的管道和围栏。」工程投入主要在于决定什么时候调用模型、给它什么上下文、以及刻意不给它什么——而不是在模型本身。（作者主张，无独立数据支撑）

## 对抗性审查：subagent 最有价值的文档用途

Tom Johnson 在高级模式文章里专门讨论了用 subagent 做对抗性审查的机制，这是多 Agent 文档团队里证据最充分的实践：

做完一项文档任务后，派生一个**没有任何会话历史的 subagent**，让它从零审查输出。理由是：完成任务的 Agent 对自己的输出存在内在偏见，会找到更少的问题。这个模式可以扩展为「swarm」：多个角色专用的 Agent 形成流水线，前一个的输出是后一个的输入。

延伸模式是「逆向工程技能」：先找一份经人工认可的黄金输出，然后不断迭代技能定义，直到一个从未见过该输出的 subagent 能稳定复现它。这是把测试驱动开发（TDD）的方法论应用到技能编写上——黄金文件就是你的 eval 套件。

## 实现一个文档团队：最小可行架构

综合以上来源，一个覆盖文档全流程的多 Agent 团队的最小可行架构如下：

**Orchestrator（主 Agent）**：负责接收任务、分解工作、调度 subagent、综合输出。用 `SKILL.md` 定义，包含完整的流程逻辑和质量门禁。

**Research Agent**：读代码、读现有文档、读 changelog，输出结构化分析摘要。限制工具为 `Read, Grep, Glob`，不允许写操作。

**Writer Agent**：基于 Research Agent 的摘要起草文档。有写权限，但只允许操作 `docs/` 目录。

**Reviewer Agent**：fresh context，只拿到 Writer Agent 的输出，不看任何中间过程。用于对抗性审查。

**Governance Agent**（可选）：在 CI 流水线中运行，先跑 Vale/Lychee，再让 LLM 在有问题的地方做判断。

**关键约束**：「Single writer, many readers」——任何时候只允许一个 Agent 写文件，其他 Agent 只读。这条规则来自 `mnzralee/claude-multi-agent-architecture`，是防止并发写冲突的最简单机制。

## 共识与分歧

**有多方证据支持的结论**：

- subagent 比 agent team 更适合文档工作流（官方文档 + Tom Johnson 实践 + passo.uno 架构设计，三方独立一致）
- 对抗性审查（fresh context subagent 复核）能有效提升输出质量（Tom Johnson 有实际工作流案例，官方文档有机制说明）
- 确定性工具先跑、LLM 只做过滤的设计比纯 LLM 扫描更经济（passo.uno 有架构设计，Tom Johnson 有 cron 扫描实践，方向一致）

**尚有争议或证据不足的地方**：

- Agent Team 在文档场景是否有 subagent 不能覆盖的真实需求：目前没有文档领域的具体案例，官方文档的例子都是软件开发场景
- 多 Agent 文档团队的实际 token 成本：现有实践均未公布具体数字
- 自我改进循环的实际效果：Tom Johnson 有定性描述（团队共享时加速），但没有定量数据

**已知边界**：

- Agent Team 是实验性功能，不建议在生产流程中作为核心依赖
- 嵌套团队不支持（teammate 不能再派生 teammate），复杂工作流只能靠 subagent 层次结构解决
- 质量保证不能完全自动化——Tom Johnson 明确说 SME 签核是不可省略的环节

## 对 TC 从业者意味着什么

第一，从一个技能开始，不要从一个团队开始。Tom Johnson 花了相当长时间才从单一技能演进到三技能闭环，直接搭六个 Agent 的完整团队会在协调逻辑上耗尽所有精力。找一个重复最多的文档任务（发布说明、API diff、链接检查），先把它变成一个能稳定运行的技能。

第二，subagent 定义文件（`.claude/agents/` 目录下的 Markdown 文件）是团队的核心资产。每个 subagent 的 `description` 决定了 Orchestrator 什么时候会自动调用它，写好 description 比写好 instructions 更重要。

第三，质量门禁要写在技能里，不能依赖 Agent 自发的质量意识。具体做法参考 Tom Johnson 的 `fix-doc-issues`：是否该修、以哪份源文档为准、修改必须融入整页叙述、对抗性子代理复核、前后对比测试——每一条都是显式写在技能里的检查项。

第四，先跑确定性工具，再让 LLM 判断。在治理和审查环节，Vale/Lychee/git log 这类工具先扫一遍，把有问题的地方列出来，再让 Agent 在这个缩小的范围里做判断。这样成本低、准确率高，也让 Agent 的贡献可验证。

## 参考来源

| 来源 | 证据层级 | 链接 |
|---|---|---|
| Claude Code 官方文档：Agent Teams | 有规格说明（无案例数据） | [code.claude.com/docs/en/agent-teams](https://code.claude.com/docs/en/agent-teams) |
| Claude Code 官方文档：Subagents | 有规格说明（无案例数据） | [code.claude.com/docs/en/sub-agents](https://code.claude.com/docs/en/sub-agents) |
| Tom Johnson：WTD Australia 2026 演讲录像 | 有实际工作流案例，无定量数据 | [idratherbewriting.com/blog/wtd-australia-2026-building-skills](https://idratherbewriting.com/blog/wtd-australia-2026-building-skills) |
| Tom Johnson：Subagent 高级模式 | 有设计原理，有实践描述，无定量数据 | [idratherbewriting.com/ai/skills-advanced-patterns.html](https://idratherbewriting.com/ai/skills-advanced-patterns.html) |
| passo.uno：agentic workflows for docs | 作者主张，有架构设计，无独立验证 | [passo.uno/agentic-workflows-for-docs](https://passo.uno/agentic-workflows-for-docs/) |
| claude-code-documentation-crew | 有实现代码，早期项目，无效果验证 | [github.com/ssmirnovpro/claude-code-documentation-crew](https://github.com/ssmirnovpro/claude-code-documentation-crew) |
| mnzralee/claude-multi-agent-architecture | 有生产就绪模板，无文档场景案例 | [github.com/mnzralee/claude-multi-agent-architecture](https://github.com/mnzralee/claude-multi-agent-architecture) |

---

（调研日期：2026-12-18，覆盖来源 7 个）
