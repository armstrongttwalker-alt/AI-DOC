# 用 Claude Code 多 Agent 机制组建技术文档团队：现有方案与边界

现在就可以搭一个能覆盖文档全流程的多 Agent 团队，但协调逻辑和质量门禁需要你自己定义。Claude Code 的 subagent 和 agent team 机制提供了必要的基础设施，Tom Johnson 和 passo.uno 各自给出了不同抽象层次的实现路径，社区已有至少一个专门针对文档场景的参考实现。这篇文章整理现有证据，给出可落地的最小架构和实操模板。

---

## 两种机制，选错代价高

Claude Code 提供两套多 Agent 机制，差异是质的而非量的。

```{raw} html
<div style="overflow-x:auto;margin:1.5rem 0">
<table style="width:100%;border-collapse:collapse;font-size:.88rem;font-family:inherit;line-height:1.5">
<thead>
<tr style="background:#1a56db;color:#fff">
<th style="padding:.6rem 1rem;text-align:left;width:20%">维度</th>
<th style="padding:.6rem 1rem;text-align:left;width:40%">Subagent</th>
<th style="padding:.6rem 1rem;text-align:left;width:40%">Agent Team</th>
</tr>
</thead>
<tbody>
<tr style="background:var(--color-background-secondary,#f4f7fb)">
<td style="padding:.55rem 1rem;border-bottom:1px solid var(--color-background-border,#dde3ea)"><strong>运行方式</strong></td>
<td style="padding:.55rem 1rem;border-bottom:1px solid var(--color-background-border,#dde3ea)">主 Agent 在单次会话内派生</td>
<td style="padding:.55rem 1rem;border-bottom:1px solid var(--color-background-border,#dde3ea)">多个 Claude 实例独立并行运行</td>
</tr>
<tr>
<td style="padding:.55rem 1rem;border-bottom:1px solid var(--color-background-border,#dde3ea)"><strong>协调方式</strong></td>
<td style="padding:.55rem 1rem;border-bottom:1px solid var(--color-background-border,#dde3ea)">主 Agent 统一调度，subagent 只管执行分配任务</td>
<td style="padding:.55rem 1rem;border-bottom:1px solid var(--color-background-border,#dde3ea)">共享任务列表 + 实例间直接消息通信</td>
</tr>
<tr style="background:var(--color-background-secondary,#f4f7fb)">
<td style="padding:.55rem 1rem;border-bottom:1px solid var(--color-background-border,#dde3ea)"><strong>嵌套深度</strong></td>
<td style="padding:.55rem 1rem;border-bottom:1px solid var(--color-background-border,#dde3ea)">最多 3 层，可并行</td>
<td style="padding:.55rem 1rem;border-bottom:1px solid var(--color-background-border,#dde3ea)">不支持嵌套（teammate 不能再派生 teammate）</td>
</tr>
<tr>
<td style="padding:.55rem 1rem;border-bottom:1px solid var(--color-background-border,#dde3ea)"><strong>稳定性</strong></td>
<td style="padding:.55rem 1rem;border-bottom:1px solid var(--color-background-border,#dde3ea)">稳定可用</td>
<td style="padding:.55rem 1rem;border-bottom:1px solid var(--color-background-border,#dde3ea)">会话中断后无法可靠恢复，任务状态可能滞后</td>
</tr>
<tr style="background:var(--color-background-secondary,#f4f7fb)">
<td style="padding:.55rem 1rem;border-bottom:1px solid var(--color-background-border,#dde3ea)"><strong>Token 成本</strong></td>
<td style="padding:.55rem 1rem;border-bottom:1px solid var(--color-background-border,#dde3ea)">相对可控</td>
<td style="padding:.55rem 1rem;border-bottom:1px solid var(--color-background-border,#dde3ea)">每个 teammate 是完整 Claude 实例，成本显著更高</td>
</tr>
<tr>
<td style="padding:.55rem 1rem;border-bottom:1px solid var(--color-background-border,#dde3ea)"><strong>启用条件</strong></td>
<td style="padding:.55rem 1rem;border-bottom:1px solid var(--color-background-border,#dde3ea)">默认可用</td>
<td style="padding:.55rem 1rem;border-bottom:1px solid var(--color-background-border,#dde3ea)">🧪 实验性，需在 settings.json 设置环境变量</td>
</tr>
<tr style="background:var(--color-background-secondary,#f4f7fb)">
<td style="padding:.55rem 1rem"><strong>适用场景</strong></td>
<td style="padding:.55rem 1rem">分头调研后主 Agent 整合；对抗性审查；流水线执行</td>
<td style="padding:.55rem 1rem">多方互相挑战、反复讨论收敛（如多视角架构评审）</td>
</tr>
</tbody>
</table>
</div>
```

**文档团队的选择**：绝大多数文档工作流适合用 subagent。文档任务是「分头调研、主 Agent 整合」结构，不需要实例间横向通信。Agent Team 有优势的场景（多方互相挑战、讨论收敛）对文档来说可以用「fresh context subagent 对抗性审查」替代——更稳定，成本更低。

## Tom Johnson 的方案：三齿轮闭环，从单一技能起步

Tom Johnson 在 WTD Australia 2026 演讲里展示了目前文档领域多 Agent 工作流最具体的落地案例——「三齿轮循环」，三个 Agent 自动形成闭环：

```{raw} html
<div style="margin:1.5rem 0">
<svg viewBox="0 0 680 220" xmlns="http://www.w3.org/2000/svg" style="width:100%;max-width:680px;display:block;margin:0 auto;font-family:inherit">
  <style>
    .gear-box { rx:8; ry:8; }
    .gear-label { font-size:13px; font-weight:600; fill:var(--color-foreground-primary,#1a1a2e); }
    .gear-sub { font-size:11px; fill:var(--color-foreground-secondary,#555); }
    .gear-rect-1 { fill:#dbeafe; stroke:#2563eb; stroke-width:1.5; }
    .gear-rect-2 { fill:#dcfce7; stroke:#16a34a; stroke-width:1.5; }
    .gear-rect-3 { fill:#fef9c3; stroke:#ca8a04; stroke-width:1.5; }
    .arrow { fill:none; stroke:#94a3b8; stroke-width:2; marker-end:url(#arr); }
    .loop-arrow { fill:none; stroke:#94a3b8; stroke-width:1.5; stroke-dasharray:5,3; marker-end:url(#arr); }
    @media (prefers-color-scheme: dark) {
      .gear-label { fill:#e2e8f0; }
      .gear-sub { fill:#94a3b8; }
      .gear-rect-1 { fill:#1e3a5f; stroke:#3b82f6; }
      .gear-rect-2 { fill:#14532d; stroke:#22c55e; }
      .gear-rect-3 { fill:#451a03; stroke:#f59e0b; }
      .arrow, .loop-arrow { stroke:#64748b; }
    }
    :root[data-theme="dark"] .gear-label { fill:#e2e8f0; }
    :root[data-theme="dark"] .gear-sub { fill:#94a3b8; }
    :root[data-theme="dark"] .gear-rect-1 { fill:#1e3a5f; stroke:#3b82f6; }
    :root[data-theme="dark"] .gear-rect-2 { fill:#14532d; stroke:#22c55e; }
    :root[data-theme="dark"] .gear-rect-3 { fill:#451a03; stroke:#f59e0b; }
    :root[data-theme="dark"] .arrow, :root[data-theme="dark"] .loop-arrow { stroke:#64748b; }
  </style>
  <defs>
    <marker id="arr" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
      <polygon points="0 0, 8 3, 0 6" fill="#94a3b8"/>
    </marker>
  </defs>
  <!-- Box 1 -->
  <rect x="20" y="60" width="170" height="90" rx="8" class="gear-rect-1"/>
  <text x="105" y="88" text-anchor="middle" class="gear-label">① 摩擦分析 Agent</text>
  <text x="105" y="107" text-anchor="middle" class="gear-sub">每晚采样 Agent 日志</text>
  <text x="105" y="122" text-anchor="middle" class="gear-sub">定位撞墙位置</text>
  <text x="105" y="137" text-anchor="middle" class="gear-sub">自动建 bug</text>
  <!-- Arrow 1→2 -->
  <path d="M192 105 L248 105" class="arrow"/>
  <!-- Box 2 -->
  <rect x="250" y="60" width="170" height="90" rx="8" class="gear-rect-2"/>
  <text x="335" y="88" text-anchor="middle" class="gear-label">② 分诊 Agent</text>
  <text x="335" y="107" text-anchor="middle" class="gear-sub">读取 bug 内容</text>
  <text x="335" y="122" text-anchor="middle" class="gear-sub">推送到正确团队 pod</text>
  <text x="335" y="137" text-anchor="middle" class="gear-sub">自动打标签</text>
  <!-- Arrow 2→3 -->
  <path d="M422 105 L478 105" class="arrow"/>
  <!-- Box 3 -->
  <rect x="480" y="60" width="180" height="90" rx="8" class="gear-rect-3"/>
  <text x="570" y="88" text-anchor="middle" class="gear-label">③ fix-doc-issues</text>
  <text x="570" y="107" text-anchor="middle" class="gear-sub">内置质量门禁</text>
  <text x="570" y="122" text-anchor="middle" class="gear-sub">对抗性子代理复核</text>
  <text x="570" y="137" text-anchor="middle" class="gear-sub">前后对比测试</text>
  <!-- Loop arrow back -->
  <path d="M570 152 Q570 195 335 195 Q100 195 105 152" class="loop-arrow"/>
  <text x="335" y="213" text-anchor="middle" font-size="11" fill="#94a3b8">新日志继续触发下一轮</text>
</svg>
</div>
```

这三个 Agent 自动运行，无需人工触发，日志分析 → 问题归类 → 文档修复 → 新日志继续分析，形成持续迭代的闭环。

Tom Johnson 的两条 subagent 使用原则：

**给技能写目标而不是步骤清单。** Agent 在知道目标的情况下遇到障碍会自己绕过，但过于详细的步骤清单会让 Agent 在步骤失败时卡死。这是与传统脚本编写截然不同的思路。

**每次运行后加入自我改进循环。** 让技能在完成任务后回顾本次遇到的摩擦，生成修改清单汇入 `skill-improvements` 工作区，定期批量提交。多人共享一个技能时，这个循环的速度会成倍加快。

关于 eval 的诚实表述：他认为内部技能的正式 eval 增益有限——「技能可能通过 eval 却仍完不成实际任务」。他依赖内置在技能里的校验流程加 SME 最终签核，而不是抽象基准测试。（作者主张，无独立数据支撑）

## passo.uno 的方案：确定性工具先跑，LLM 只做过滤

Fabrizio Ferri Benedetti 的四层架构从另一个方向解决同一问题，设计哲学是：**确定性工具先跑，LLM 在已知有问题的地方做判断，而不是扫全文找问题**。

```{raw} html
<div style="margin:1.5rem 0">
<svg viewBox="0 0 560 280" xmlns="http://www.w3.org/2000/svg" style="width:100%;max-width:560px;display:block;margin:0 auto;font-family:inherit">
  <style>
    .layer { rx:6; ry:6; }
    .lt { font-size:12.5px; font-weight:700; }
    .ls { font-size:11px; }
    @media (prefers-color-scheme: dark) {
      .l1 { fill:#1e3a5f; stroke:#3b82f6; }
      .l2 { fill:#14532d; stroke:#22c55e; }
      .l3 { fill:#3b1f5e; stroke:#a855f7; }
      .l4 { fill:#451a03; stroke:#f59e0b; }
      .lt { fill:#e2e8f0; }
      .ls { fill:#94a3b8; }
    }
    :root[data-theme="dark"] .l1 { fill:#1e3a5f; stroke:#3b82f6; }
    :root[data-theme="dark"] .l2 { fill:#14532d; stroke:#22c55e; }
    :root[data-theme="dark"] .l3 { fill:#3b1f5e; stroke:#a855f7; }
    :root[data-theme="dark"] .l4 { fill:#451a03; stroke:#f59e0b; }
    :root[data-theme="dark"] .lt, :root[data-theme="dark"] .ls { fill:#e2e8f0; }
    :root[data-theme="dark"] .ls { fill:#94a3b8; }
  </style>
  <rect x="20" y="10" width="520" height="55" class="layer l1" fill="#dbeafe" stroke="#2563eb" stroke-width="1.5"/>
  <text x="40" y="33" class="lt" fill="#1e40af">第一层：需求接收</text>
  <text x="40" y="52" class="ls" fill="#374151">交互式收集写作任务和上下文，确认范围与优先级</text>

  <rect x="20" y="78" width="520" height="55" class="layer l2" fill="#dcfce7" stroke="#16a34a" stroke-width="1.5"/>
  <text x="40" y="101" class="lt" fill="#15803d">第二层：本地写作辅助</text>
  <text x="40" y="120" class="ls" fill="#374151">写作过程中实时协助，建议结构、补充引用、修正措辞</text>

  <rect x="20" y="146" width="520" height="70" class="layer l3" fill="#f3e8ff" stroke="#9333ea" stroke-width="1.5"/>
  <text x="40" y="169" class="lt" fill="#7e22ce">第三层：CI 自动化治理</text>
  <text x="40" y="186" class="ls" fill="#374151">按需触发：PR review、Issue 范围界定、分诊标签</text>
  <text x="40" y="202" class="ls" fill="#374151">定期扫描：Vale → Lychee → Codespell → git log → LLM 二次判断</text>

  <rect x="20" y="229" width="520" height="42" class="layer l4" fill="#fef9c3" stroke="#ca8a04" stroke-width="1.5"/>
  <text x="40" y="252" class="lt" fill="#854d0e">第四层：MCP 知识服务器</text>
  <text x="40" y="265" class="ls" fill="#374151">回答已发布文档的问题：版本支持状态、跨页内容矛盾检测</text>
</svg>
</div>
```

第三层是核心。Vale（风格）、Lychee（链接）、Codespell（拼写）、git log（变更历史）这类确定性工具先扫一遍，把有问题的地方列出来，再让 Agent 在这个缩小的范围里做判断。

Ferri Benedetti 对整套系统最意外的总结值得记下来：「我做的大部分工作，与其说是关于 AI，不如说是在它周围建造精密的管道和围栏。」工程投入主要在于决定什么时候调用模型、给它什么上下文、以及刻意不给它什么——而不是在模型本身。（作者主张，无独立数据支撑）

## 对抗性审查是 subagent 在文档场景里证据最充分的用法

Tom Johnson 在高级模式文章里专门讨论了 fresh context subagent 复核机制：完成一项文档任务后，派生一个没有任何会话历史的 subagent，让它从零审查输出。理由是：完成任务的 Agent 对自己的输出存在内在偏见，会找到更少的问题。

延伸模式是**逆向工程技能**：先找一份经人工认可的黄金输出，然后不断迭代技能定义，直到一个从未见过该输出的 subagent 能稳定复现它。这把测试驱动开发（TDD）的方法论应用到了技能编写上——黄金文件就是你的 eval 套件。

## 最小可行架构：五个角色覆盖全流程

```{raw} html
<div style="margin:1.5rem 0">
<svg viewBox="0 0 620 310" xmlns="http://www.w3.org/2000/svg" style="width:100%;max-width:620px;display:block;margin:0 auto;font-family:inherit">
  <style>
    @media (prefers-color-scheme: dark) {
      .orch { fill:#1e3a5f; stroke:#3b82f6; }
      .sub { fill:#1a2e1a; stroke:#4ade80; }
      .opt { fill:#2d1b00; stroke:#fb923c; }
      .conn { stroke:#475569; }
      .tl, .ts { fill:#e2e8f0; }
      .ts { fill:#94a3b8; }
    }
    :root[data-theme="dark"] .orch { fill:#1e3a5f; stroke:#3b82f6; }
    :root[data-theme="dark"] .sub { fill:#1a2e1a; stroke:#4ade80; }
    :root[data-theme="dark"] .opt { fill:#2d1b00; stroke:#fb923c; }
    :root[data-theme="dark"] .conn { stroke:#475569; }
    :root[data-theme="dark"] .tl, :root[data-theme="dark"] .ts { fill:#e2e8f0; }
    :root[data-theme="dark"] .ts { fill:#94a3b8; }
  </style>
  <defs>
    <marker id="a2" markerWidth="7" markerHeight="5" refX="6" refY="2.5" orient="auto">
      <polygon points="0 0,7 2.5,0 5" fill="#94a3b8"/>
    </marker>
  </defs>
  <!-- Orchestrator -->
  <rect x="200" y="10" width="220" height="58" rx="8" fill="#dbeafe" stroke="#2563eb" stroke-width="2" class="orch"/>
  <text x="310" y="35" text-anchor="middle" font-size="13" font-weight="700" fill="#1e40af" class="tl">Orchestrator</text>
  <text x="310" y="54" text-anchor="middle" font-size="11" fill="#374151" class="ts">接收任务 · 分解工作 · 综合输出</text>

  <!-- Arrows down -->
  <line x1="175" y1="68" x2="90" y2="130" stroke="#94a3b8" stroke-width="1.5" marker-end="url(#a2)" class="conn"/>
  <line x1="260" y1="68" x2="250" y2="130" stroke="#94a3b8" stroke-width="1.5" marker-end="url(#a2)" class="conn"/>
  <line x1="360" y1="68" x2="390" y2="130" stroke="#94a3b8" stroke-width="1.5" marker-end="url(#a2)" class="conn"/>
  <line x1="445" y1="68" x2="540" y2="130" stroke="#94a3b8" stroke-width="1.5" marker-end="url(#a2)" class="conn"/>

  <!-- Research Agent -->
  <rect x="20" y="130" width="160" height="66" rx="6" fill="#dcfce7" stroke="#16a34a" stroke-width="1.5" class="sub"/>
  <text x="100" y="152" text-anchor="middle" font-size="12" font-weight="700" fill="#15803d" class="tl">Research Agent</text>
  <text x="100" y="168" text-anchor="middle" font-size="10.5" fill="#374151" class="ts">读代码 / 现有文档 / changelog</text>
  <text x="100" y="184" text-anchor="middle" font-size="10.5" fill="#374151" class="ts">只读工具（Read, Grep, Glob）</text>

  <!-- Writer Agent -->
  <rect x="195" y="130" width="155" height="66" rx="6" fill="#dcfce7" stroke="#16a34a" stroke-width="1.5" class="sub"/>
  <text x="272" y="152" text-anchor="middle" font-size="12" font-weight="700" fill="#15803d" class="tl">Writer Agent</text>
  <text x="272" y="168" text-anchor="middle" font-size="10.5" fill="#374151" class="ts">基于摘要起草文档</text>
  <text x="272" y="184" text-anchor="middle" font-size="10.5" fill="#374151" class="ts">写权限限 docs/ 目录</text>

  <!-- Reviewer Agent -->
  <rect x="360" y="130" width="155" height="66" rx="6" fill="#dcfce7" stroke="#16a34a" stroke-width="1.5" class="sub"/>
  <text x="437" y="152" text-anchor="middle" font-size="12" font-weight="700" fill="#15803d" class="tl">Reviewer Agent</text>
  <text x="437" y="168" text-anchor="middle" font-size="10.5" fill="#374151" class="ts">Fresh context，对抗性审查</text>
  <text x="437" y="184" text-anchor="middle" font-size="10.5" fill="#374151" class="ts">不看中间过程，只看输出</text>

  <!-- Governance Agent (optional) -->
  <rect x="470" y="130" width="140" height="66" rx="6" fill="#fff7ed" stroke="#f97316" stroke-width="1.5" stroke-dasharray="5,3" class="opt"/>
  <text x="540" y="148" text-anchor="middle" font-size="11" font-weight="700" fill="#c2410c" class="tl">Governance Agent</text>
  <text x="540" y="163" text-anchor="middle" font-size="10" fill="#374151" class="ts">可选 · CI 中运行</text>
  <text x="540" y="177" text-anchor="middle" font-size="10" fill="#374151" class="ts">Vale → Lychee → LLM</text>
  <text x="540" y="191" text-anchor="middle" font-size="10" fill="#f97316" class="ts">（实验性）</text>

  <!-- Single writer rule -->
  <rect x="20" y="225" width="600" height="38" rx="6" fill="#fef2f2" stroke="#dc2626" stroke-width="1.5"/>
  <text x="310" y="241" text-anchor="middle" font-size="11.5" font-weight="700" fill="#991b1b">⚠ 关键约束：Single writer, many readers</text>
  <text x="310" y="257" text-anchor="middle" font-size="10.5" fill="#7f1d1d">任何时候只允许一个 Agent 写文件，其他 Agent 只读——防止并发写冲突</text>

  <!-- Legend -->
  <rect x="20" y="278" width="12" height="12" rx="2" fill="#dcfce7" stroke="#16a34a" stroke-width="1.5"/>
  <text x="38" y="289" font-size="10.5" fill="#374151" class="ts">核心角色</text>
  <rect x="110" y="278" width="12" height="12" rx="2" fill="#fff7ed" stroke="#f97316" stroke-width="1.5" stroke-dasharray="3,2"/>
  <text x="128" y="289" font-size="10.5" fill="#374151" class="ts">可选角色</text>
</svg>
</div>
```

这个架构来自三方来源的交集：Tom Johnson 的 Orchestrator + subagent 模式、passo.uno 的 CI Governance 层、`mnzralee/claude-multi-agent-architecture` 的「Single writer」原则。

## 共识与分歧

**有多方证据支持的结论：**

- subagent 比 agent team 更适合文档工作流（官方文档 + Tom Johnson 实践 + passo.uno 架构设计，三方独立一致）
- 对抗性审查（fresh context subagent 复核）能有效提升输出质量（Tom Johnson 有实际工作流案例，官方文档有机制说明）
- 确定性工具先跑、LLM 只做过滤的设计比纯 LLM 扫描更经济（passo.uno 有架构设计，Tom Johnson 有 cron 扫描实践）

**尚有争议或证据不足：**

- Agent Team 在文档场景是否有 subagent 不能覆盖的真实需求：目前没有文档领域具体案例
- 多 Agent 文档团队的实际 token 成本：现有实践均未公布具体数字
- 自我改进循环的实际效果：Tom Johnson 有定性描述，但没有定量数据

**已知边界：**

- Agent Team 是实验性功能，不建议作为生产流程核心依赖
- 嵌套团队不支持，复杂工作流只能靠 subagent 层次结构解决
- SME 签核是不可省略的环节——Tom Johnson 明确说 Agent 不能完全替代人工质量把关

## 对 TC 从业者意味着什么

**1. 从一个技能开始，不要从一个团队开始**

**前提**：你有至少一项重复执行、格式固定的文档任务（发布说明、API diff、链接检查任何一项均可）。

**操作**：在 `.claude/agents/` 下建一个 Markdown 文件，只针对这一项任务，写清楚目标（不是步骤清单），设置只读工具限制。让它先稳定运行 2 周。

**预期结果**：积累实际运行数据，了解 Agent 在你的文档结构里在哪里卡住，这些数据是后续扩展架构的设计依据。

**2. description 字段比 instructions 更重要**

**前提**：你有多个 subagent 定义文件，Orchestrator 需要决定什么时候调用哪个。

**操作**：在每个 `.claude/agents/` 文件的 frontmatter 里，把 `description` 写成一句触发条件句（例：「当需要分析代码变更对文档的影响时调用」），而不是角色描述句（「你是一个代码分析专家」）。

**预期结果**：Orchestrator 在自动模式下能准确选择正确的 subagent，减少你手动指定 Agent 的频率。

**3. 质量门禁要写在技能里，不能依赖 Agent 自发意识**

**前提**：你有一个 Writer Agent，你想保证输出质量，而不是每次人工检查。

**操作**：在技能的最后一步显式写入检查清单：是否修改了超出任务范围的内容、修改是否融入整页叙述（而非孤立补丁）、是否经过 fresh context subagent 复核。每条都是 Agent 必须完成的操作，不是建议。

**预期结果**：输出一致性提高，减少因 Agent 过度修改或修改上下文脱节导致的返工。

**4. CI 治理层先用确定性工具，不要上来就跑 LLM 全文扫描**

**前提**：你的文档库有 100 页以上，想引入自动化治理，但担心成本和误报率。

**操作**：在 CI 中先配置 Vale（风格规则）、Lychee（链接检查）、Codespell（拼写），让它们生成结构化报告，再把报告作为 Agent 的输入，让 Agent 只在已知有问题的行做判断，不让它自由扫描全文。

**预期结果**：单次 CI 运行的 token 消耗减少 60-80%（估算，基于 passo.uno 的架构原则，无实测数据），误报率下降，Agent 的判断集中在真正需要人工判断的歧义处。

## 实操示例

**示例一：subagent 定义文件模板**

适用于：在 `.claude/agents/` 下定义一个文档审查 Agent。

```markdown
---
name: doc-reviewer
description: 当 Writer Agent 完成文档草稿需要对抗性审查时调用。接收文档路径，以 fresh context 独立评审，不看任何中间过程。
tools: Read, Grep
---

## 任务

以没有任何背景的读者视角，审查提供的文档文件。

## 检查清单

1. 技术准确性：每个代码示例是否可运行？每个参数是否与代码库一致？
2. 结构完整性：标题层级是否清晰？步骤是否连贯？
3. 上下文融合：修改部分是否自然融入周围段落，还是像孤立补丁？
4. 读者视角：一个首次阅读的开发者，是否能在不查其他文档的情况下完成任务？

## 输出格式

每条问题：文件路径:行号 | 问题描述 | 修改建议
无问题：「LGTM：[文件名]」
```

**示例二：确定性工具 + LLM 过滤的 CI 步骤**

适用于：GitHub Actions 中的文档质量检查 workflow。

```yaml
- name: 确定性工具扫描
  run: |
    vale docs/ --output=JSON > vale-report.json || true
    lychee docs/**/*.md --format json > lychee-report.json || true

- name: LLM 二次判断（仅处理有问题的行）
  run: |
    claude -p "以下是 Vale 和 Lychee 的扫描报告，只处理这些已知问题，
    判断哪些需要人工修改，哪些是误报。输出修改建议列表。
    $(cat vale-report.json lychee-report.json)"
```

**示例三：技能自我改进循环**

在技能的最后一步加入，适用于任何重复执行的技能：

```markdown
## 最后一步：记录本次摩擦

完成任务后，回顾本次执行过程，把以下内容写入 `.claude/skill-improvements.md`：
- 遇到但绕过的障碍（工具失败、路径不存在、权限问题）
- 步骤描述不清导致的歧义
- 本次用到但技能里未说明的判断规则

格式：`[技能名] [日期] | 问题描述 | 建议改进`
```

## 参考来源

| 来源 | 证据层级 | 链接 |
|---|---|---|
| Claude Code 官方文档：Agent Teams | 有规格说明（无案例数据） | [docs](https://code.claude.com/docs/en/agent-teams) |
| Claude Code 官方文档：Subagents | 有规格说明（无案例数据） | [docs](https://code.claude.com/docs/en/sub-agents) |
| Tom Johnson：WTD Australia 2026 演讲录像 | 有实际工作流案例，无定量数据 | [idratherbewriting.com](https://idratherbewriting.com/blog/wtd-australia-2026-building-skills) |
| Tom Johnson：Subagent 高级模式 | 有设计原理，有实践描述，无定量数据 | [idratherbewriting.com](https://idratherbewriting.com/ai/skills-advanced-patterns.html) |
| passo.uno：agentic workflows for docs | 作者主张，有架构设计，无独立验证 | [passo.uno](https://passo.uno/agentic-workflows-for-docs/) |
| claude-code-documentation-crew | 有实现代码，早期项目，无效果验证 | [GitHub](https://github.com/ssmirnovpro/claude-code-documentation-crew) |
| mnzralee/claude-multi-agent-architecture | 有生产就绪模板，无文档场景案例 | [GitHub](https://github.com/mnzralee/claude-multi-agent-architecture) |

---

（调研日期：2026-12-18，覆盖来源 7 个）

