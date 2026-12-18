# 几十个开源仓库的文档团队，如何用 Multi-Agent 打通全流程

**结论先说**：用 Subagent 架构，选 Orchestrator-Workers 编排模式。Agent Teams 不适合这个场景，原因是你的文档任务是有头有尾的批处理工作，不是需要成员之间持续讨论的长期协作。

这篇文章针对这个具体现状展开：org 下几十个开源仓库，文档分散在飞书文档、GitHub Wiki 和 ReadTheDocs（Sphinx 构建，中英双语），由文档工程师团队统一维护。目标是用 Multi-Agent 自动化文档的扫描、起草、审查、翻译和发布，让文档工程师从重复性工作中解放出来，专注判断和审核。

---

## 先把概念说清楚

### Claude Code 是什么

Claude Code 是 Anthropic 提供的命令行工具（CLI），你在终端里输入 `claude` 就能启动它。它的核心能力是：能读写你的代码库文件、运行命令、调用工具，完成复杂的多步骤工程任务。

它不只是一个对话工具——它是一个**可以自主执行操作的 Agent**：你说「扫描所有仓库找出文档欠债」，它会自己规划步骤、读文件、运行 git 命令、整理结果，不需要你在旁边一步一步确认。

### 什么是 Subagent

当一个任务太大，单个 Agent 一次搞不定（比如要同时扫描 50 个仓库），Claude Code 允许主 Agent（Orchestrator）派生出多个**子 Agent（Subagent）**来分头完成。

每个 Subagent：
- 有自己独立的上下文窗口，不干扰主 Agent
- 有自己专属的工具权限（比如 Scanner 只读，Writer 才能写）
- 任务完成后把结果返回给主 Agent，然后销毁
- 多个 Subagent 可以**并行运行**（50 个仓库同时扫描）

用一个比喻：Orchestrator 是项目经理，Subagent 是接了具体任务的承包商。承包商各做各的，做完交付成果给项目经理，项目经理汇总后决定下一步。

### 什么是 Agent Teams

Agent Teams 是另一种模式：多个 Claude 实例像真实团队成员一样并行运行，彼此之间可以**直接发消息**（点对点私聊、广播、小组讨论），共享一份持久化的团队记忆，会话中断后还能接续。

适合「多个专家需要反复讨论才能收敛」的任务，比如：复杂架构方案的多视角评审、跨周期的科研协作。

### 为什么这个场景选 Subagent 不选 Agent Teams

核心区别不是「有没有 Orchestrator」——两种模式都可以有 Orchestrator。真正的区别是：

**Worker 之间能不能直接通信。**

```{raw} html
<div style="overflow-x:auto;margin:1.5rem 0">
<table style="width:100%;border-collapse:collapse;font-size:.88rem;font-family:inherit;line-height:1.6">
<thead>
<tr style="background:#1a56db;color:#fff">
<th style="padding:.6rem 1rem;text-align:left;width:28%">维度</th>
<th style="padding:.6rem 1rem;text-align:left;width:36%">Subagent</th>
<th style="padding:.6rem 1rem;text-align:left;width:36%">Agent Teams</th>
</tr>
</thead>
<tbody>
<tr style="background:var(--color-background-secondary,#f4f7fb)">
<td style="padding:.55rem 1rem;border-bottom:1px solid var(--color-background-border,#dde3ea)"><strong>Worker 间通信</strong></td>
<td style="padding:.55rem 1rem;border-bottom:1px solid var(--color-background-border,#dde3ea)">不能，只能和 Orchestrator 说话</td>
<td style="padding:.55rem 1rem;border-bottom:1px solid var(--color-background-border,#dde3ea)">可以，支持点对点/广播/小组讨论</td>
</tr>
<tr>
<td style="padding:.55rem 1rem;border-bottom:1px solid var(--color-background-border,#dde3ea)"><strong>状态</strong></td>
<td style="padding:.55rem 1rem;border-bottom:1px solid var(--color-background-border,#dde3ea)">无状态，任务完成即销毁</td>
<td style="padding:.55rem 1rem;border-bottom:1px solid var(--color-background-border,#dde3ea)">有状态，共享记忆，跨会话保持</td>
</tr>
<tr style="background:var(--color-background-secondary,#f4f7fb)">
<td style="padding:.55rem 1rem;border-bottom:1px solid var(--color-background-border,#dde3ea)"><strong>生命周期</strong></td>
<td style="padding:.55rem 1rem;border-bottom:1px solid var(--color-background-border,#dde3ea)">短，随任务开始和结束</td>
<td style="padding:.55rem 1rem;border-bottom:1px solid var(--color-background-border,#dde3ea)">长，持续运行</td>
</tr>
<tr>
<td style="padding:.55rem 1rem;border-bottom:1px solid var(--color-background-border,#dde3ea)"><strong>Token 成本</strong></td>
<td style="padding:.55rem 1rem;border-bottom:1px solid var(--color-background-border,#dde3ea)">相对可控</td>
<td style="padding:.55rem 1rem;border-bottom:1px solid var(--color-background-border,#dde3ea)">约 15 倍普通聊天成本</td>
</tr>
<tr style="background:var(--color-background-secondary,#f4f7fb)">
<td style="padding:.55rem 1rem;border-bottom:1px solid var(--color-background-border,#dde3ea)"><strong>稳定性</strong></td>
<td style="padding:.55rem 1rem;border-bottom:1px solid var(--color-background-border,#dde3ea)">稳定，适合 CI 自动化</td>
<td style="padding:.55rem 1rem;border-bottom:1px solid var(--color-background-border,#dde3ea)">实验性，会话中断后无法可靠恢复</td>
</tr>
<tr>
<td style="padding:.55rem 1rem"><strong>适用场景</strong></td>
<td style="padding:.55rem 1rem">分头干活、汇总给 Orchestrator 决策</td>
<td style="padding:.55rem 1rem">多方反复讨论才能收敛的复杂协作</td>
</tr>
</tbody>
</table>
</div>
```

**这个场景的文档任务结构是**：Scanner 扫描仓库 → 把结果给 Orchestrator → Orchestrator 决定要写哪些文档 → Writer 起草 → 把草稿给 Orchestrator → Orchestrator 交给 Reviewer 审查。整个链路里，Scanner 不需要直接告诉 Writer「我发现了什么」，Orchestrator 居中转达就够了。

Agent Teams 不适合的理由也因此很清楚：你的文档扫描是 CI 凌晨 2 点触发、任务结束、job 退出的无状态批处理。Agent Teams 的核心价值（跨会话持久状态、成员间直接讨论）在这里根本用不上，却要承担 15× 的成本和实验性功能的不稳定风险。

---

## 整体架构：五个角色，一条主线

```{raw} html
<div style="margin:1.5rem 0">
<svg viewBox="0 0 700 380" xmlns="http://www.w3.org/2000/svg" style="width:100%;max-width:700px;display:block;margin:0 auto;font-family:inherit">
  <style>
    .at{font-size:12px;font-weight:700}.as{font-size:10.5px}
    @media(prefers-color-scheme:dark){
      .ao{fill:#1e3a5f;stroke:#3b82f6}.aw{fill:#14532d;stroke:#22c55e}
      .ar2{fill:#3b1f5e;stroke:#a855f7}.aat{fill:#e2e8f0}.aas{fill:#94a3b8}
      .aabox{stroke:#475569}
    }
    :root[data-theme="dark"] .ao{fill:#1e3a5f;stroke:#3b82f6}
    :root[data-theme="dark"] .aw{fill:#14532d;stroke:#22c55e}
    :root[data-theme="dark"] .ar2{fill:#3b1f5e;stroke:#a855f7}
    :root[data-theme="dark"] .aat{fill:#e2e8f0}
    :root[data-theme="dark"] .aas{fill:#94a3b8}
    :root[data-theme="dark"] .aabox{stroke:#475569}
  </style>
  <defs>
    <marker id="ma" markerWidth="7" markerHeight="5" refX="6" refY="2.5" orient="auto">
      <polygon points="0 0,7 2.5,0 5" fill="#94a3b8"/>
    </marker>
  </defs>

  <!-- Trigger -->
  <rect x="230" y="10" width="240" height="44" rx="7" fill="#eff6ff" stroke="#93c5fd" stroke-width="1.5"/>
  <text x="350" y="29" text-anchor="middle" font-size="12" font-weight="700" fill="#1e40af" class="aat">触发（CI 定时 / PR 事件 / 手动）</text>
  <text x="350" y="46" text-anchor="middle" font-size="10.5" fill="#374151" class="aas">GitHub Actions 或 claude 命令行</text>
  <line x1="350" y1="54" x2="350" y2="80" stroke="#94a3b8" stroke-width="1.5" marker-end="url(#ma)"/>

  <!-- Orchestrator -->
  <rect x="195" y="82" width="310" height="52" rx="7" fill="#dbeafe" stroke="#2563eb" stroke-width="2" class="ao"/>
  <text x="350" y="103" text-anchor="middle" font-size="12.5" font-weight="700" fill="#1e40af" class="aat">Orchestrator</text>
  <text x="350" y="122" text-anchor="middle" font-size="10.5" fill="#374151" class="aas">读取仓库注册表 · 分解任务 · 派生 Subagent · 综合结果 · 质量门禁</text>

  <!-- Arrows to 4 workers -->
  <line x1="240" y1="134" x2="80" y2="192" stroke="#94a3b8" stroke-width="1.5" marker-end="url(#ma)"/>
  <line x1="300" y1="134" x2="240" y2="192" stroke="#94a3b8" stroke-width="1.5" marker-end="url(#ma)"/>
  <line x1="400" y1="134" x2="460" y2="192" stroke="#94a3b8" stroke-width="1.5" marker-end="url(#ma)"/>
  <line x1="460" y1="134" x2="610" y2="192" stroke="#94a3b8" stroke-width="1.5" marker-end="url(#ma)"/>

  <!-- 4 Workers -->
  <rect x="10" y="194" width="145" height="72" rx="6" fill="#dcfce7" stroke="#16a34a" stroke-width="1.5" class="aw"/>
  <text x="82" y="214" text-anchor="middle" font-size="11.5" font-weight="700" fill="#15803d" class="aat">① Repo Scanner</text>
  <text x="82" y="230" text-anchor="middle" font-size="10" fill="#374151" class="aas">并行扫描各仓库</text>
  <text x="82" y="244" text-anchor="middle" font-size="10" fill="#374151" class="aas">识别代码变更</text>
  <text x="82" y="258" text-anchor="middle" font-size="10" fill="#374151" class="aas">🔒 只读工具</text>

  <rect x="168" y="194" width="145" height="72" rx="6" fill="#dcfce7" stroke="#16a34a" stroke-width="1.5" class="aw"/>
  <text x="240" y="214" text-anchor="middle" font-size="11.5" font-weight="700" fill="#15803d" class="aat">② Writer</text>
  <text x="240" y="230" text-anchor="middle" font-size="10" fill="#374151" class="aas">起草/修订文档</text>
  <text x="240" y="244" text-anchor="middle" font-size="10" fill="#374151" class="aas">基于 Scanner 摘要</text>
  <text x="240" y="258" text-anchor="middle" font-size="10" fill="#374151" class="aas">✏️ 写权限限 docs/</text>

  <rect x="387" y="194" width="145" height="72" rx="6" fill="#dcfce7" stroke="#16a34a" stroke-width="1.5" class="aw"/>
  <text x="460" y="214" text-anchor="middle" font-size="11.5" font-weight="700" fill="#15803d" class="aat">③ Reviewer</text>
  <text x="460" y="230" text-anchor="middle" font-size="10" fill="#374151" class="aas">Fresh context 对抗审查</text>
  <text x="460" y="244" text-anchor="middle" font-size="10" fill="#374151" class="aas">中英一致性检查</text>
  <text x="460" y="258" text-anchor="middle" font-size="10" fill="#374151" class="aas">🔒 只读工具</text>

  <rect x="545" y="194" width="145" height="72" rx="6" fill="#f3e8ff" stroke="#9333ea" stroke-width="1.5" class="ar2"/>
  <text x="617" y="214" text-anchor="middle" font-size="11.5" font-weight="700" fill="#7e22ce" class="aat">④ Translator</text>
  <text x="617" y="230" text-anchor="middle" font-size="10" fill="#374151" class="aas">中→英 或 英→中</text>
  <text x="617" y="244" text-anchor="middle" font-size="10" fill="#374151" class="aas">Chain 模式串行</text>
  <text x="617" y="258" text-anchor="middle" font-size="10" fill="#374151" class="aas">更新 source_commit</text>

  <!-- Return arrows -->
  <line x1="82" y1="266" x2="280" y2="310" stroke="#94a3b8" stroke-width="1" stroke-dasharray="4,3" marker-end="url(#ma)"/>
  <line x1="240" y1="266" x2="310" y2="310" stroke="#94a3b8" stroke-width="1" stroke-dasharray="4,3" marker-end="url(#ma)"/>
  <line x1="460" y1="266" x2="390" y2="310" stroke="#94a3b8" stroke-width="1" stroke-dasharray="4,3" marker-end="url(#ma)"/>
  <line x1="617" y1="266" x2="420" y2="310" stroke="#94a3b8" stroke-width="1" stroke-dasharray="4,3" marker-end="url(#ma)"/>

  <!-- Output -->
  <rect x="195" y="312" width="310" height="52" rx="7" fill="#fef9c3" stroke="#ca8a04" stroke-width="1.5"/>
  <text x="350" y="333" text-anchor="middle" font-size="12" font-weight="700" fill="#854d0e" class="aat">人工审核 → 合并 PR → RTD 自动构建</text>
  <text x="350" y="352" text-anchor="middle" font-size="10.5" fill="#374151" class="aas">文档工程师签核，不跳过</text>

  <!-- Single writer note -->
  <rect x="10" y="276" width="680" height="22" rx="4" fill="#fef2f2" stroke="#dc2626" stroke-width="1"/>
  <text x="350" y="291" text-anchor="middle" font-size="10.5" font-weight="700" fill="#991b1b">⚠ 任何时刻只有一个 Agent 持有 docs/ 写权限（Single Writer 原则）</text>
</svg>
</div>
```

虚线箭头表示 Subagent 把结果返回给 Orchestrator。Orchestrator 决定：Scanner 发现的问题是否值得修、交给哪个 Writer、Writer 的草稿是否通过 Reviewer、翻译是否需要触发。这些判断都在 Orchestrator 层做，不下放给 Worker。

---

## 三个来源的处理策略

### docs/ 仓库（权威来源）

这是唯一可以写入的来源，也是 RTD 构建的输入。所有 Agent 生成的内容最终都要落到这里，通过 PR 由文档工程师审核合并。

Agent 权限：Orchestrator 和 Writer 有写权限，Scanner、Reviewer、Translator 只读。

### GitHub Wiki（线索来源，不写入）

开发者在 Wiki 上记笔记是习惯，强行禁止会引起抵触。正确的做法是把 Wiki 变成「发现工具」：每周 Repo Scanner 扫描各仓库 Wiki 的更新，把「Wiki 有但 docs/ 没有」或「Wiki 和 docs/ 内容矛盾」的情况建成 Issue，分配给文档工程师处理。

Agent 不直接修改 Wiki。理由：Wiki 是开发者自己的空间，Agent 修改会破坏他们的信任，而且 Wiki 格式和质量参差不齐，不适合直接同步。

### 飞书文档（背景知识库，不写入）

飞书文档里有很多内部背景知识（设计决策、历史上下文、会议结论），这些对写好文档很有价值，但不适合直接发布。

处理方式：通过飞书 MCP Server 读取指定文档，把内容向量化后存入知识库，Writer Agent 在起草时可以查询这个知识库获取背景，但不直接把飞书内容复制到文档里。

### 中英双语同步

这是技术复杂度最高的部分。需要在每个文档文件的 frontmatter 里记录**版本绑定信息**：

```yaml
---
title: "API Reference: User Management"
title_zh: "API 参考：用户管理"
source_commit: "a3f9c12"      # 上次同步时的 commit hash
last_synced: "2026-12-18"
lang: en
counterpart: api-user-mgmt.md # 对应语言的文件名
---
```

Repo Scanner 检查双语同步时，只需要 `git log {source_commit}..HEAD` 计算出哪些文件有变更，不需要比较全文内容。没有这个字段，Agent 只能靠猜测判断哪个语言版本更新——Tom Johnson 的实验发现这种情况下约 1/5 的 Agent 引用是幻觉（引用了实际没有读过的来源）。

---

## 落地步骤：从零开始，六周上线

### 准备工作（第 1 周）：建注册表，不写代码

**这一周不碰 Claude Code，只整理现状。**

在 docs 仓库根目录建 `.claude/repo-registry.json`：

```json
[
  {
    "repo": "your-org/repo-a",
    "docs_path": "docs/repo-a/",
    "wiki_url": "https://github.com/your-org/repo-a/wiki",
    "source_commit": "HEAD",
    "last_synced": "2026-12-18",
    "has_bilingual": true,
    "lang_primary": "zh"
  }
]
```

每个仓库填一条。`source_commit` 先填 `HEAD`，意思是「从今天开始追踪」。

**这张表就是整个系统的配置核心。** Orchestrator 读它来知道要扫描哪些仓库、文档在哪里、双语主语言是什么。

---

### 第 2 周：安装 Claude Code，跑第一个 Subagent

**安装 Claude Code：**

```bash
npm install -g @anthropic-ai/claude-code
claude  # 启动，按提示登录
```

**在 docs 仓库建第一个 Subagent 定义文件：**

```
docs-repo/
  .claude/
    agents/
      repo-scanner.md   ← 新建这个文件
```

`.claude/agents/repo-scanner.md` 内容：

```markdown
---
name: repo-scanner
description: 扫描单个仓库自上次同步（source_commit）后的代码变更，
  找出影响公开文档的变更，输出 JSON 报告。
  当 Orchestrator 需要检查某个仓库是否有文档欠债时调用。
tools: Read, Grep, Glob, Bash
---

## 任务

分析指定仓库自上次文档同步后的代码变更，输出需要更新文档的变更列表。

## 输入参数

- repo_path：仓库本地路径
- source_commit：上次同步的 commit hash

## 步骤

1. 运行 `git log {source_commit}..HEAD --oneline` 获取变更列表
2. 筛选影响公开 API、CLI 参数、配置项的变更（排除 test/、.github/、ci/ 目录）
3. 对每个相关变更，在 docs/ 目录找对应的文档文件
4. 输出 JSON 格式的报告

## 输出格式

{
  "repo": "org/repo-name",
  "scanned_commits": 15,
  "updates_needed": [
    {
      "commit": "abc123",
      "change": "新增 --dry-run 参数到 deploy 命令",
      "affected_docs": ["docs/cli/deploy.md"],
      "priority": "high"
    }
  ]
}

## 注意

- 只报告影响用户可见功能的变更，不报告内部重构
- priority: high = 新增功能或破坏性变更；low = 小修小补
```

**验证 Subagent 能跑起来：**

在 Claude Code 里输入：

```
请用 repo-scanner 扫描 ../repo-a 仓库，source_commit 是 HEAD~5
```

Claude Code 会自动识别 `.claude/agents/repo-scanner.md`，派生 Subagent 执行，把结果返回给你。如果正常返回 JSON，说明 Subagent 机制工作正常。

---

### 第 3 周：写 Orchestrator 技能，扫描所有仓库

**在 docs 仓库建 Orchestrator 技能文件：**

```
docs-repo/
  .claude/
    agents/
      repo-scanner.md
    skills/
      scan-all-repos.md   ← 新建这个文件
```

`.claude/skills/scan-all-repos.md` 内容：

```markdown
---
name: scan-all-repos
description: 读取仓库注册表，并行扫描所有仓库的文档欠债，
  汇总结果，对有欠债的仓库建 GitHub Issue。
---

## 步骤

1. 读取 .claude/repo-registry.json 获取仓库列表
2. 对每个仓库，派生一个 repo-scanner Subagent 并行执行
3. 等待所有 Subagent 返回结果
4. 过滤出 updates_needed 不为空的仓库
5. 对每个有文档欠债的仓库，建 GitHub Issue：
   - 标题：「[文档欠债] {repo} 有 {n} 处需要更新」
   - 内容：列出具体变更和受影响的文档文件
   - 标签：docs-debt
6. 输出汇总报告：扫描了多少仓库、发现多少欠债、建了多少 Issue
```

触发方式：在 Claude Code 里输入 `/scan-all-repos`，或者直接说「帮我扫描所有仓库的文档欠债」。

---

### 第 4 周：加 Writer 和 Reviewer

**Writer Subagent** `.claude/agents/writer.md`：

```markdown
---
name: writer
description: 根据 Repo Scanner 的变更报告，起草或修订对应的文档文件。
  当 Orchestrator 需要更新某个文档时调用。接收变更描述和文档路径作为输入。
tools: Read, Write, Glob
---

## 任务

根据提供的代码变更描述，修订指定的文档文件。

## 约束

- 只修改 docs/ 目录下的文件
- 修改必须融入现有文档的叙述结构，不能只在末尾追加
- 保留原文档的写作风格和术语
- 修改完成后，在文件 frontmatter 更新 last_synced 日期

## 输出

修改后的文档内容 + 一份修改说明（改了什么、为什么这样改）
```

**Reviewer Subagent** `.claude/agents/reviewer.md`：

```markdown
---
name: reviewer
description: 对 Writer 生成的文档草稿做对抗性审查。
  以 fresh context 独立评审，不看任何中间过程，只看最终输出。
  当 Orchestrator 需要验证文档质量时调用。
tools: Read, Grep
---

## 审查清单

1. 技术准确性：每个代码示例是否可运行？参数是否与代码一致？
2. 完整性：新增功能的所有使用场景是否都有说明？
3. 结构融合：修改部分是否自然融入周围段落，还是像孤立补丁？
4. 读者视角：一个首次阅读的开发者，是否能在不查其他文档的情况下完成任务？

## 输出格式

每条问题：文件路径:行号 | 问题描述 | 修改建议
无问题：「LGTM: {文件名}」
```

---

### 第 5 周：加双语翻译

**Translator Subagent** `.claude/agents/translator.md`：

```markdown
---
name: translator
description: 把文档从主语言翻译到另一种语言，更新 counterpart 文件和 source_commit 字段。
  当 Writer 完成一份文档、需要同步另一个语言版本时调用。
tools: Read, Write
---

## 任务

翻译指定文档文件，更新对应语言版本。

## 步骤

1. 读取源文件（主语言版本）
2. 读取 frontmatter 里的 counterpart 字段，找到目标文件
3. 翻译内容（保留代码块、URL、文件路径原文不翻译）
4. 更新目标文件
5. 在目标文件的 frontmatter 更新：
   - source_commit：设为当前 HEAD
   - last_synced：设为今天日期

## 翻译原则

- 技术术语优先用行业通用译法（参考现有文档里的术语）
- 代码块、命令行示例、URL 保持原文
- 语气与原文一致（有些文档是正式的，有些是口语化的）
```

---

### 第 6 周：接入 CI 实现自动触发

在 docs 仓库建 GitHub Actions workflow：

```yaml
# .github/workflows/doc-sync.yml
name: 文档同步

on:
  schedule:
    - cron: '0 2 * * 1'    # 每周一凌晨 2 点
  workflow_dispatch:         # 允许手动触发

jobs:
  scan-and-update:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0    # 需要完整 git 历史做 diff

      - name: 安装 Claude Code
        run: npm install -g @anthropic-ai/claude-code

      - name: 扫描文档欠债
        env:
          ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}
        run: claude --skill scan-all-repos --non-interactive

      - name: 上传扫描报告
        uses: actions/upload-artifact@v4
        with:
          name: doc-scan-report
          path: .claude/scan-report.json
```

需要在 GitHub 仓库的 Settings → Secrets 里加一个 `ANTHROPIC_API_KEY`。

---

## 完整信息流

```{raw} html
<div style="margin:1.5rem 0">
<svg viewBox="0 0 680 200" xmlns="http://www.w3.org/2000/svg" style="width:100%;max-width:680px;display:block;margin:0 auto;font-family:inherit">
  <style>
    @media(prefers-color-scheme:dark){
      .fl{fill:#1e3a5f;stroke:#3b82f6}.fw{fill:#14532d;stroke:#22c55e}
      .fr{fill:#3b1f5e;stroke:#a855f7}.ft{fill:#451a03;stroke:#f59e0b}
      .fh{fill:#1a1a2e;stroke:#475569}.flt{fill:#e2e8f0}.fls{fill:#94a3b8}
    }
    :root[data-theme="dark"] .fl{fill:#1e3a5f;stroke:#3b82f6}
    :root[data-theme="dark"] .fw{fill:#14532d;stroke:#22c55e}
    :root[data-theme="dark"] .fr{fill:#3b1f5e;stroke:#a855f7}
    :root[data-theme="dark"] .ft{fill:#451a03;stroke:#f59e0b}
    :root[data-theme="dark"] .fh{fill:#1a1a2e;stroke:#475569}
    :root[data-theme="dark"] .flt{fill:#e2e8f0}
    :root[data-theme="dark"] .fls{fill:#94a3b8}
  </style>
  <defs>
    <marker id="fa" markerWidth="6" markerHeight="5" refX="5" refY="2.5" orient="auto">
      <polygon points="0 0,6 2.5,0 5" fill="#94a3b8"/>
    </marker>
  </defs>

  <rect x="5" y="70" width="90" height="52" rx="5" fill="#eff6ff" stroke="#93c5fd" stroke-width="1.5"/>
  <text x="50" y="92" text-anchor="middle" font-size="10.5" font-weight="700" fill="#1e40af" class="flt">各源仓库</text>
  <text x="50" y="108" text-anchor="middle" font-size="9.5" fill="#374151" class="fls">代码变更</text>

  <line x1="97" y1="96" x2="118" y2="96" stroke="#94a3b8" stroke-width="1.5" marker-end="url(#fa)"/>

  <rect x="120" y="70" width="90" height="52" rx="5" fill="#dcfce7" stroke="#16a34a" stroke-width="1.5" class="fw"/>
  <text x="165" y="92" text-anchor="middle" font-size="10.5" font-weight="700" fill="#15803d" class="flt">Scanner</text>
  <text x="165" y="108" text-anchor="middle" font-size="9.5" fill="#374151" class="fls">变更报告 JSON</text>

  <line x1="212" y1="96" x2="233" y2="96" stroke="#94a3b8" stroke-width="1.5" marker-end="url(#fa)"/>

  <rect x="235" y="55" width="100" height="82" rx="5" fill="#dbeafe" stroke="#2563eb" stroke-width="2" class="fl"/>
  <text x="285" y="78" text-anchor="middle" font-size="10.5" font-weight="700" fill="#1e40af" class="flt">Orchestrator</text>
  <text x="285" y="94" text-anchor="middle" font-size="9" fill="#374151" class="fls">判断 → 分派</text>
  <text x="285" y="108" text-anchor="middle" font-size="9" fill="#374151" class="fls">综合 → 决策</text>
  <text x="285" y="122" text-anchor="middle" font-size="9" fill="#374151" class="fls">质量门禁</text>

  <line x1="337" y1="80" x2="358" y2="80" stroke="#94a3b8" stroke-width="1.5" marker-end="url(#fa)"/>
  <line x1="337" y1="116" x2="358" y2="116" stroke="#94a3b8" stroke-width="1.5" marker-end="url(#fa)"/>

  <rect x="360" y="55" width="90" height="52" rx="5" fill="#dcfce7" stroke="#16a34a" stroke-width="1.5" class="fw"/>
  <text x="405" y="77" text-anchor="middle" font-size="10.5" font-weight="700" fill="#15803d" class="flt">Writer</text>
  <text x="405" y="93" text-anchor="middle" font-size="9.5" fill="#374151" class="fls">起草文档草稿</text>

  <rect x="360" y="115" width="90" height="52" rx="5" fill="#f3e8ff" stroke="#9333ea" stroke-width="1.5" class="fr"/>
  <text x="405" y="137" text-anchor="middle" font-size="10.5" font-weight="700" fill="#7e22ce" class="flt">Translator</text>
  <text x="405" y="153" text-anchor="middle" font-size="9.5" fill="#374151" class="fls">翻译另一语言</text>

  <line x1="452" y1="80" x2="468" y2="96" stroke="#94a3b8" stroke-width="1.5" marker-end="url(#fa)"/>
  <line x1="452" y1="141" x2="468" y2="120" stroke="#94a3b8" stroke-width="1.5" marker-end="url(#fa)"/>

  <rect x="470" y="70" width="90" height="52" rx="5" fill="#dcfce7" stroke="#16a34a" stroke-width="1.5" class="fw"/>
  <text x="515" y="92" text-anchor="middle" font-size="10.5" font-weight="700" fill="#15803d" class="flt">Reviewer</text>
  <text x="515" y="108" text-anchor="middle" font-size="9.5" fill="#374151" class="fls">对抗性审查</text>

  <line x1="562" y1="96" x2="578" y2="96" stroke="#94a3b8" stroke-width="1.5" marker-end="url(#fa)"/>

  <rect x="580" y="70" width="94" height="52" rx="5" fill="#fef9c3" stroke="#ca8a04" stroke-width="1.5" class="ft"/>
  <text x="627" y="90" text-anchor="middle" font-size="10.5" font-weight="700" fill="#854d0e" class="flt">PR → 人工</text>
  <text x="627" y="106" text-anchor="middle" font-size="9.5" fill="#374151" class="fls">工程师签核</text>

  <!-- Labels at bottom -->
  <text x="50" y="155" text-anchor="middle" font-size="9" fill="#6b7280">GitHub</text>
  <text x="165" y="155" text-anchor="middle" font-size="9" fill="#6b7280">Subagent</text>
  <text x="285" y="162" text-anchor="middle" font-size="9" fill="#6b7280">技能文件</text>
  <text x="405" y="192" text-anchor="middle" font-size="9" fill="#6b7280">Subagents</text>
  <text x="515" y="155" text-anchor="middle" font-size="9" fill="#6b7280">Subagent</text>
  <text x="627" y="155" text-anchor="middle" font-size="9" fill="#6b7280">GitHub PR</text>
</svg>
</div>
```

---

## 共识与分歧

**有多方证据支持的结论：**

- Subagent 比 Agent Teams 更适合文档场景（参考文档机制对比 + Tom Johnson 实践 + passo.uno 架构设计，三方独立一致）
- 双语文档需要显式版本绑定（`source_commit`），否则约 1/5 的 Agent 引用会是幻觉（Tom Johnson 实验有数据）
- 确定性工具先跑、LLM 只做过滤，是 CI 治理层的正确设计（passo.uno 有架构设计，DocsFab 有相同三段式设计）

**目前没有公开案例的部分：**

- 跨 50 个仓库并行 Subagent 的实际 token 成本：没有开源项目公布过这个数字
- 飞书 MCP + 向量化知识库的文档场景效果：技术可行，无文档团队公开案例

**不可绕过的约束：**

- 文档工程师的人工审核不能省略。Agent 生成草稿，人工签核后才合并。
- GitHub Wiki 和飞书文档只能作为读取来源，不能作为 Agent 写入目标。

---

## 参考来源

| 来源 | 证据层级 | 链接 |
|---|---|---|
| 参考文档《Claude 的两种 Multi-Agent 架构》 | 有规格说明（无案例数据） | 用户提供 |
| Tom Johnson：Building machines that work | 有实际工作流案例，无定量数据 | [idratherbewriting.com](https://idratherbewriting.com/blog/building-machines-skills-for-tech-comm-workflows) |
| Tom Johnson：Achieving a feedback improvement loop | 有实验数据（1/5 幻觉引用率） | [idratherbewriting.com](https://idratherbewriting.com/blog/improvement-feedback-loop-docs) |
| passo.uno：agentic workflows for docs | 作者主张，有架构设计，无独立验证 | [passo.uno](https://passo.uno/agentic-workflows-for-docs/) |
| NVIDIA DocsFab | 有实现代码，alpha 阶段，无效果数据 | [GitHub](https://github.com/NVIDIA-AI-Blueprints/docsfab) |

---

（调研日期：2026-12-18，覆盖来源 5 个，含用户提供参考文档 1 份）

