# 几十个开源仓库的文档团队，该用哪种 Multi-Agent 模式落地

用 Subagent + Orchestrator-Workers 模式，不用 Agent Teams。这个结论对「多仓库 + 文档散布多源 + 中英双语」的场景有明确的证据支撑。核心问题不是选哪种 AI 架构，而是**先解决文档来源的可寻址性**——飞书文档、GitHub Wiki、ReadTheDocs 三处分散的内容，Agent 要能稳定读到，才谈得上自动化。

---

## 答案在架构选择之前：先解决来源可寻址性

用户场景有一个结构性问题：文档散布在三个互不相通的系统里。

- **飞书文档**：内部知识库，API 可读，但需要鉴权，格式是飞书私有 Docx
- **GitHub Wiki**：每个仓库自带，格式是 Markdown，但内容质量参差，与主分支代码没有强绑定
- **ReadTheDocs / Sphinx**：对外发布的权威版本，中英双语，有版本控制，但构建产物不直接对应源码位置

这三个来源在工程上属于不同的信任层级。飞书是「草稿和内部讨论」，GitHub Wiki 是「开发者便签」，ReadTheDocs 是「用户看到的权威版本」。在引入 Agent 之前，需要确认：**哪些内容是权威来源，哪些是派生内容**。如果这个问题没有答案，Agent 就会在三处内容之间反复比对、难以收敛。

passo.uno 的 Ferri Benedetti 把这个问题描述为「在 AI 周围建造精密的管道和围栏」——工程投入主要在于决定什么时候调用模型、给它什么上下文、以及刻意不给它什么。对多来源文档场景来说，这句话的具体含义是：**先建立来源优先级，再建 Agent**。

**建议的来源优先级**：

| 来源 | 角色 | Agent 的处理方式 |
|---|---|---|
| `docs/` 仓库 + Sphinx 源文件 | 权威来源（Single Source of Truth） | 可读可写，Agent 修改必须经 PR |
| GitHub Wiki | 开发者便签，只用于发现线索 | 只读，发现过时内容时建 Issue |
| 飞书文档 | 内部草稿和背景知识 | 只读，用于提取上下文，不直接同步到文档 |

---

## 选 Subagent，不选 Agent Teams

参考文档里的对比表已经明确：Agent Teams 的 token 成本约为普通聊天的 15 倍，且是实验性功能，会话中断后无法可靠恢复。

对几十个开源仓库的文档团队来说，选 Agent Teams 会带来两个不可接受的问题：一是**成本不可控**（每次运行跑完整团队，每个仓库一次扫描就是高额开支）；二是**状态不可靠**（开源项目通常靠 CI 驱动，CI 任务无法保持跨会话持久状态）。

选 Subagent 的理由同样明确：文档任务是「分头调研、主 Agent 整合」结构——跨仓库扫描可以并行，单仓库的分析可以串行，结果汇总到 Orchestrator 再决定下一步。Tom Johnson 的三齿轮闭环（见上一篇专题）已经验证了这种模式在实际文档工作中的稳定性。

**编排模式的选择**：参考文档里列出了 5 种模式，这个场景需要**两种模式的组合**：

```{raw} html
<div style="overflow-x:auto;margin:1.5rem 0">
<table style="width:100%;border-collapse:collapse;font-size:.88rem;font-family:inherit;line-height:1.5">
<thead>
<tr style="background:#1a56db;color:#fff">
<th style="padding:.6rem 1rem;text-align:left;width:22%">场景</th>
<th style="padding:.6rem 1rem;text-align:left;width:26%">适用模式</th>
<th style="padding:.6rem 1rem;text-align:left;width:52%">理由</th>
</tr>
</thead>
<tbody>
<tr style="background:var(--color-background-secondary,#f4f7fb)">
<td style="padding:.55rem 1rem;border-bottom:1px solid var(--color-background-border,#dde3ea)">跨几十个仓库扫描代码变更</td>
<td style="padding:.55rem 1rem;border-bottom:1px solid var(--color-background-border,#dde3ea)"><strong>Parallel Pattern</strong></td>
<td style="padding:.55rem 1rem;border-bottom:1px solid var(--color-background-border,#dde3ea)">各仓库独立，无依赖，并行最快</td>
</tr>
<tr>
<td style="padding:.55rem 1rem;border-bottom:1px solid var(--color-background-border,#dde3ea)">处理 Issue / PR 中的文档请求</td>
<td style="padding:.55rem 1rem;border-bottom:1px solid var(--color-background-border,#dde3ea)"><strong>Routing Pattern</strong></td>
<td style="padding:.55rem 1rem;border-bottom:1px solid var(--color-background-border,#dde3ea)">请求类型不同（新文档/更新/翻译/修复），路由到专用 Agent</td>
</tr>
<tr style="background:var(--color-background-secondary,#f4f7fb)">
<td style="padding:.55rem 1rem;border-bottom:1px solid var(--color-background-border,#dde3ea)">单篇文档的撰写/修订流程</td>
<td style="padding:.55rem 1rem;border-bottom:1px solid var(--color-background-border,#dde3ea)"><strong>Chain Pattern</strong></td>
<td style="padding:.55rem 1rem;border-bottom:1px solid var(--color-background-border,#dde3ea)">大纲 → 草稿 → 中英双语 → 审查，步骤有序依赖</td>
</tr>
<tr>
<td style="padding:.55rem 1rem">整体协调 + 质量门禁</td>
<td style="padding:.55rem 1rem"><strong>Orchestrator-Workers</strong></td>
<td style="padding:.55rem 1rem;border-bottom:1px solid var(--color-background-border,#dde3ea)">顶层调度，处理非确定性任务，支持迭代优化</td>
</tr>
</tbody>
</table>
</div>
```

---

## 整体架构：四层，从触发到发布

```{raw} html
<div style="margin:1.5rem 0">
<svg viewBox="0 0 700 420" xmlns="http://www.w3.org/2000/svg" style="width:100%;max-width:700px;display:block;margin:0 auto;font-family:inherit">
  <style>
    .tl{font-size:12.5px;font-weight:700}
    .ts{font-size:11px}
    .ta{font-size:10.5px}
    @media(prefers-color-scheme:dark){
      .l1{fill:#1e3a5f;stroke:#3b82f6}
      .l2{fill:#14532d;stroke:#22c55e}
      .l3{fill:#3b1f5e;stroke:#a855f7}
      .l4{fill:#451a03;stroke:#f59e0b}
      .lc{fill:#1a1a2e;stroke:#475569}
      .tl,.ts,.ta{fill:#e2e8f0}
      .ts{fill:#94a3b8}
      .ar{stroke:#475569}
    }
    :root[data-theme="dark"] .l1{fill:#1e3a5f;stroke:#3b82f6}
    :root[data-theme="dark"] .l2{fill:#14532d;stroke:#22c55e}
    :root[data-theme="dark"] .l3{fill:#3b1f5e;stroke:#a855f7}
    :root[data-theme="dark"] .l4{fill:#451a03;stroke:#f59e0b}
    :root[data-theme="dark"] .lc{fill:#1a1a2e;stroke:#475569}
    :root[data-theme="dark"] .tl,:root[data-theme="dark"] .ts,:root[data-theme="dark"] .ta{fill:#e2e8f0}
    :root[data-theme="dark"] .ts{fill:#94a3b8}
    :root[data-theme="dark"] .ar{stroke:#475569}
  </style>
  <defs>
    <marker id="ar" markerWidth="7" markerHeight="5" refX="6" refY="2.5" orient="auto">
      <polygon points="0 0,7 2.5,0 5" fill="#94a3b8"/>
    </marker>
  </defs>

  <!-- Layer 0: Triggers -->
  <rect x="20" y="10" width="660" height="52" rx="7" fill="#eff6ff" stroke="#93c5fd" stroke-width="1.5" class="l1"/>
  <text x="350" y="31" text-anchor="middle" font-size="12" font-weight="700" fill="#1e40af" class="tl">触发层</text>
  <text x="120" y="50" text-anchor="middle" font-size="10.5" fill="#374151" class="ta">① PR/Issue 事件</text>
  <text x="280" y="50" text-anchor="middle" font-size="10.5" fill="#374151" class="ta">② Cron 定时扫描</text>
  <text x="440" y="50" text-anchor="middle" font-size="10.5" fill="#374151" class="ta">③ 文档工程师手动触发</text>
  <text x="600" y="50" text-anchor="middle" font-size="10.5" fill="#374151" class="ta">④ 新仓库 onboard</text>

  <line x1="350" y1="62" x2="350" y2="90" stroke="#94a3b8" stroke-width="1.5" marker-end="url(#ar)" class="ar"/>

  <!-- Layer 1: Orchestrator -->
  <rect x="200" y="92" width="300" height="52" rx="7" fill="#dbeafe" stroke="#2563eb" stroke-width="2" class="l1"/>
  <text x="350" y="113" text-anchor="middle" font-size="12" font-weight="700" fill="#1e40af" class="tl">Orchestrator Agent</text>
  <text x="350" y="132" text-anchor="middle" font-size="10.5" fill="#374151" class="ts">任务分解 · 路由分发 · 结果综合 · 质量门禁</text>

  <!-- Arrows to workers -->
  <line x1="240" y1="144" x2="100" y2="200" stroke="#94a3b8" stroke-width="1.5" marker-end="url(#ar)" class="ar"/>
  <line x1="300" y1="144" x2="260" y2="200" stroke="#94a3b8" stroke-width="1.5" marker-end="url(#ar)" class="ar"/>
  <line x1="400" y1="144" x2="440" y2="200" stroke="#94a3b8" stroke-width="1.5" marker-end="url(#ar)" class="ar"/>
  <line x1="460" y1="144" x2="590" y2="200" stroke="#94a3b8" stroke-width="1.5" marker-end="url(#ar)" class="ar"/>

  <!-- Worker Agents -->
  <rect x="20" y="202" width="155" height="68" rx="6" fill="#dcfce7" stroke="#16a34a" stroke-width="1.5" class="l2"/>
  <text x="97" y="222" text-anchor="middle" font-size="11.5" font-weight="700" fill="#15803d" class="tl">Repo Scanner</text>
  <text x="97" y="239" text-anchor="middle" font-size="10" fill="#374151" class="ts">并行扫描各仓库</text>
  <text x="97" y="254" text-anchor="middle" font-size="10" fill="#374151" class="ts">changelog / API diff</text>
  <text x="97" y="268" text-anchor="middle" font-size="10" fill="#374151" class="ts">只读工具</text>

  <rect x="185" y="202" width="155" height="68" rx="6" fill="#dcfce7" stroke="#16a34a" stroke-width="1.5" class="l2"/>
  <text x="262" y="222" text-anchor="middle" font-size="11.5" font-weight="700" fill="#15803d" class="tl">Writer Agent</text>
  <text x="262" y="239" text-anchor="middle" font-size="10" fill="#374151" class="ts">起草/修订文档</text>
  <text x="262" y="254" text-anchor="middle" font-size="10" fill="#374151" class="ts">Chain: 中文→英文</text>
  <text x="262" y="268" text-anchor="middle" font-size="10" fill="#374151" class="ts">写权限限 docs/ 目录</text>

  <rect x="350" y="202" width="155" height="68" rx="6" fill="#dcfce7" stroke="#16a34a" stroke-width="1.5" class="l2"/>
  <text x="427" y="222" text-anchor="middle" font-size="11.5" font-weight="700" fill="#15803d" class="tl">Reviewer Agent</text>
  <text x="427" y="239" text-anchor="middle" font-size="10" fill="#374151" class="ts">Fresh context 复核</text>
  <text x="427" y="254" text-anchor="middle" font-size="10" fill="#374151" class="ts">中英一致性检查</text>
  <text x="427" y="268" text-anchor="middle" font-size="10" fill="#374151" class="ts">只读工具</text>

  <rect x="515" y="202" width="165" height="68" rx="6" fill="#f3e8ff" stroke="#9333ea" stroke-width="1.5" class="l3"/>
  <text x="597" y="222" text-anchor="middle" font-size="11.5" font-weight="700" fill="#7e22ce" class="tl">Governance Agent</text>
  <text x="597" y="239" text-anchor="middle" font-size="10" fill="#374151" class="ts">CI 中运行</text>
  <text x="597" y="254" text-anchor="middle" font-size="10" fill="#374151" class="ts">Vale → Lychee → LLM</text>
  <text x="597" y="268" text-anchor="middle" font-size="10" fill="#374151" class="ts">定期扫描全库</text>

  <!-- Arrow to output -->
  <line x1="350" y1="272" x2="350" y2="308" stroke="#94a3b8" stroke-width="1.5" marker-end="url(#ar)" class="ar"/>

  <!-- Output layer -->
  <rect x="20" y="310" width="660" height="52" rx="7" fill="#fef9c3" stroke="#ca8a04" stroke-width="1.5" class="l4"/>
  <text x="350" y="331" text-anchor="middle" font-size="12" font-weight="700" fill="#854d0e" class="tl">输出层</text>
  <text x="120" y="350" text-anchor="middle" font-size="10.5" fill="#374151" class="ta">PR 到 docs/ 仓库</text>
  <text x="280" y="350" text-anchor="middle" font-size="10.5" fill="#374151" class="ta">Issue 到对应源仓库</text>
  <text x="450" y="350" text-anchor="middle" font-size="10.5" fill="#374151" class="ta">文档工程师审核 → RTD 自动构建</text>
  <text x="620" y="350" text-anchor="middle" font-size="10.5" fill="#374151" class="ta">中英双语同步</text>

  <!-- Single writer rule -->
  <rect x="20" y="378" width="660" height="30" rx="5" fill="#fef2f2" stroke="#dc2626" stroke-width="1.2"/>
  <text x="350" y="398" text-anchor="middle" font-size="11" font-weight="700" fill="#991b1b">⚠ Single writer 原则：任何时刻只有一个 Agent 持有 docs/ 写权限，其余只读</text>
</svg>
</div>
```

---

## 最难的部分：中英双语的同步策略

双语文档是这个场景里技术复杂度最高的问题。有两种主流策略，选哪种取决于团队的写作习惯：

**策略 A：中文为主，英文由 Chain 生成**

适合文档工程师主要用中文写作的团队。Writer Agent 完成中文稿后，自动派生一个 Translation subagent，把中文稿翻译成英文，再由 Reviewer Agent 做双语一致性检查。这个链路用参考文档里的 Chain Pattern 实现。

**策略 B：英文为主，中文同步**

适合面向国际开发者、英文是权威版本的项目。逻辑相同，方向相反。

**无论哪种策略，都需要一个显式的「版本绑定」机制**：中英两个文件必须记录它们对应的源文件 commit hash，否则 Agent 无法判断哪个版本更新、哪个需要同步。Tom Johnson 的文档改进循环验证了一个相关发现：「build log 里引用的来源，约有 1/5 从未出现在实际 action history 里」，说明 Agent 在没有明确版本锚点时会产生幻觉引用。

实现方式：在每个文档文件的 frontmatter 里加一个 `source_commit` 字段，Agent 更新文件时必须同步更新这个字段，Reviewer Agent 检查时把它作为硬性校验项。

---

## CI 治理：确定性工具先跑，LLM 只做过滤

passo.uno 的架构在多仓库场景里有一个额外优势：**同一套 CI workflow 可以跨所有仓库复用**。几十个仓库不需要分别配置 Agent，只需要在 org 层面建一个共享的 GitHub Actions workflow，各仓库通过 `uses:` 引用它。

推荐的 CI 执行顺序：

```{raw} html
<div style="margin:1.5rem 0">
<svg viewBox="0 0 660 110" xmlns="http://www.w3.org/2000/svg" style="width:100%;max-width:660px;display:block;margin:0 auto;font-family:inherit">
  <style>
    @media(prefers-color-scheme:dark){
      .s1{fill:#1e3a5f;stroke:#3b82f6}.s2{fill:#14532d;stroke:#22c55e}
      .s3{fill:#3b1f5e;stroke:#a855f7}.s4{fill:#451a03;stroke:#f59e0b}
      .stl{fill:#e2e8f0}.sts{fill:#94a3b8}.sar{stroke:#475569}
    }
    :root[data-theme="dark"] .s1{fill:#1e3a5f;stroke:#3b82f6}
    :root[data-theme="dark"] .s2{fill:#14532d;stroke:#22c55e}
    :root[data-theme="dark"] .s3{fill:#3b1f5e;stroke:#a855f7}
    :root[data-theme="dark"] .s4{fill:#451a03;stroke:#f59e0b}
    :root[data-theme="dark"] .stl{fill:#e2e8f0}
    :root[data-theme="dark"] .sts{fill:#94a3b8}
    :root[data-theme="dark"] .sar{stroke:#475569}
  </style>
  <defs>
    <marker id="sa" markerWidth="6" markerHeight="5" refX="5" refY="2.5" orient="auto">
      <polygon points="0 0,6 2.5,0 5" fill="#94a3b8"/>
    </marker>
  </defs>
  <rect x="10" y="25" width="130" height="60" rx="6" fill="#dbeafe" stroke="#2563eb" stroke-width="1.5" class="s1"/>
  <text x="75" y="50" text-anchor="middle" font-size="11.5" font-weight="700" fill="#1e40af" class="stl">① Vale</text>
  <text x="75" y="67" text-anchor="middle" font-size="10" fill="#374151" class="sts">风格 / 术语规则</text>
  <text x="75" y="80" text-anchor="middle" font-size="10" fill="#374151" class="sts">→ JSON 报告</text>

  <line x1="142" y1="55" x2="168" y2="55" stroke="#94a3b8" stroke-width="1.5" marker-end="url(#sa)" class="sar"/>

  <rect x="170" y="25" width="130" height="60" rx="6" fill="#dbeafe" stroke="#2563eb" stroke-width="1.5" class="s1"/>
  <text x="235" y="50" text-anchor="middle" font-size="11.5" font-weight="700" fill="#1e40af" class="stl">② Lychee</text>
  <text x="235" y="67" text-anchor="middle" font-size="10" fill="#374151" class="sts">死链检测</text>
  <text x="235" y="80" text-anchor="middle" font-size="10" fill="#374151" class="sts">→ JSON 报告</text>

  <line x1="302" y1="55" x2="328" y2="55" stroke="#94a3b8" stroke-width="1.5" marker-end="url(#sa)" class="sar"/>

  <rect x="330" y="25" width="140" height="60" rx="6" fill="#dcfce7" stroke="#16a34a" stroke-width="1.5" class="s2"/>
  <text x="400" y="46" text-anchor="middle" font-size="11.5" font-weight="700" fill="#15803d" class="stl">③ 双语一致性检查</text>
  <text x="400" y="63" text-anchor="middle" font-size="10" fill="#374151" class="sts">source_commit 比对</text>
  <text x="400" y="78" text-anchor="middle" font-size="10" fill="#374151" class="sts">→ 过期文件列表</text>

  <line x1="472" y1="55" x2="498" y2="55" stroke="#94a3b8" stroke-width="1.5" marker-end="url(#sa)" class="sar"/>

  <rect x="500" y="25" width="145" height="60" rx="6" fill="#f3e8ff" stroke="#9333ea" stroke-width="1.5" class="s3"/>
  <text x="572" y="46" text-anchor="middle" font-size="11.5" font-weight="700" fill="#7e22ce" class="stl">④ LLM 二次判断</text>
  <text x="572" y="63" text-anchor="middle" font-size="10" fill="#374151" class="sts">仅处理有问题的行</text>
  <text x="572" y="78" text-anchor="middle" font-size="10" fill="#374151" class="sts">→ 修改建议 / PR</text>
</svg>
</div>
```

LLM 只在第四步介入，处理前三步已经定位到的问题，不做全文扫描。这是 passo.uno 架构的核心设计，也是 DocsFab 三段式（gather evidence → bounded workflow → findings）的相同逻辑。

---

## GitHub Wiki 和飞书文档的处理策略

**GitHub Wiki**：只用作「发现线索」的来源，不用作权威内容。建议配置一个每周运行的 Repo Scanner，扫描各仓库 Wiki 的最近更新，检查：
1. Wiki 内容是否与 `docs/` 仓库存在矛盾
2. Wiki 里是否有 `docs/` 仓库缺失的内容

如果发现矛盾或缺失，建 Issue 到对应仓库，不让 Agent 直接修改 Wiki。理由是 Wiki 是开发者自己维护的，Agent 修改会破坏他们的信任。

**飞书文档**：只用于提取背景知识，不直接同步到文档。建议配置一个 MCP Knowledge Server（passo.uno 架构的第四层），通过飞书 API 读取指定文档，把内容向量化后存入知识库，供 Writer Agent 在起草时查询背景。飞书文档不是输出目标，只是输入来源。

Tom Johnson 在聊天日志分析那篇里报告了一个相关发现：Agent 读文档时经常引用从未实际访问的来源（约 1/5 的 build log 引用是幻觉）。给飞书文档内容加来源标记（文档 ID + 更新时间），可以让 Reviewer Agent 核查引用真实性。

---

## 新仓库 Onboard 流程

几十个仓库会持续增加新仓库，需要一个标准化的 onboard 流程。这是 Routing Pattern 的典型用场。

```{raw} html
<div style="margin:1.5rem 0">
<svg viewBox="0 0 620 170" xmlns="http://www.w3.org/2000/svg" style="width:100%;max-width:620px;display:block;margin:0 auto;font-family:inherit">
  <style>
    @media(prefers-color-scheme:dark){
      .ob1{fill:#1e3a5f;stroke:#3b82f6}.ob2{fill:#14532d;stroke:#22c55e}
      .ob3{fill:#451a03;stroke:#f59e0b}.obtl{fill:#e2e8f0}.obts{fill:#94a3b8}
    }
    :root[data-theme="dark"] .ob1{fill:#1e3a5f;stroke:#3b82f6}
    :root[data-theme="dark"] .ob2{fill:#14532d;stroke:#22c55e}
    :root[data-theme="dark"] .ob3{fill:#451a03;stroke:#f59e0b}
    :root[data-theme="dark"] .obtl{fill:#e2e8f0}
    :root[data-theme="dark"] .obts{fill:#94a3b8}
  </style>
  <defs>
    <marker id="oa" markerWidth="7" markerHeight="5" refX="6" refY="2.5" orient="auto">
      <polygon points="0 0,7 2.5,0 5" fill="#94a3b8"/>
    </marker>
  </defs>

  <rect x="10" y="55" width="140" height="60" rx="6" fill="#dbeafe" stroke="#2563eb" stroke-width="1.5" class="ob1"/>
  <text x="80" y="78" text-anchor="middle" font-size="11" font-weight="700" fill="#1e40af" class="obtl">新仓库创建</text>
  <text x="80" y="95" text-anchor="middle" font-size="10" fill="#374151" class="obts">触发 org webhook</text>
  <text x="80" y="108" text-anchor="middle" font-size="10" fill="#374151" class="obts">或 Cron 检测</text>

  <line x1="152" y1="85" x2="178" y2="85" stroke="#94a3b8" stroke-width="1.5" marker-end="url(#oa)"/>

  <rect x="180" y="30" width="150" height="110" rx="6" fill="#dcfce7" stroke="#16a34a" stroke-width="1.5" class="ob2"/>
  <text x="255" y="52" text-anchor="middle" font-size="11" font-weight="700" fill="#15803d" class="obtl">Onboard Agent</text>
  <text x="255" y="70" text-anchor="middle" font-size="10" fill="#374151" class="obts">① 读取 README</text>
  <text x="255" y="85" text-anchor="middle" font-size="10" fill="#374151" class="obts">② 生成文档脚手架</text>
  <text x="255" y="100" text-anchor="middle" font-size="10" fill="#374151" class="obts">③ 注册到 docs/ 索引</text>
  <text x="255" y="115" text-anchor="middle" font-size="10" fill="#374151" class="obts">④ 配置双语 frontmatter</text>
  <text x="255" y="130" text-anchor="middle" font-size="10" fill="#374151" class="obts">⑤ 开 PR 供工程师审核</text>

  <line x1="332" y1="85" x2="358" y2="85" stroke="#94a3b8" stroke-width="1.5" marker-end="url(#oa)"/>

  <rect x="360" y="30" width="150" height="110" rx="6" fill="#fef9c3" stroke="#ca8a04" stroke-width="1.5" class="ob3"/>
  <text x="435" y="52" text-anchor="middle" font-size="11" font-weight="700" fill="#854d0e" class="obtl">生成物</text>
  <text x="435" y="70" text-anchor="middle" font-size="10" fill="#374151" class="obts">docs/{repo}/index.md</text>
  <text x="435" y="85" text-anchor="middle" font-size="10" fill="#374151" class="obts">docs/{repo}/index_en.md</text>
  <text x="435" y="100" text-anchor="middle" font-size="10" fill="#374151" class="obts">.claude/agents/ 配置</text>
  <text x="435" y="115" text-anchor="middle" font-size="10" fill="#374151" class="obts">PR 通知文档工程师</text>

  <line x1="512" y1="85" x2="538" y2="85" stroke="#94a3b8" stroke-width="1.5" marker-end="url(#oa)"/>

  <rect x="540" y="55" width="70" height="60" rx="6" fill="#f0fdf4" stroke="#16a34a" stroke-width="1.5"/>
  <text x="575" y="80" text-anchor="middle" font-size="10.5" font-weight="700" fill="#15803d" class="obtl">人工</text>
  <text x="575" y="96" text-anchor="middle" font-size="10.5" font-weight="700" fill="#15803d" class="obtl">审核</text>
  <text x="575" y="111" text-anchor="middle" font-size="10" fill="#374151" class="obts">合并 PR</text>
</svg>
</div>
```

---

## 共识与分歧

**有多方证据支持的结论：**

- 对多仓库文档场景，Subagent + Orchestrator-Workers 是唯一经过实际验证的选择。Agent Teams 的 15× token 成本和实验性状态使其不适合作为 CI 核心依赖。（参考文档 + Tom Johnson 实践 + passo.uno 架构，三方一致）
- 确定性工具先跑、LLM 只处理已定位问题，是治理层的正确设计。（passo.uno 有架构设计，Tom Johnson 有实践案例，DocsFab 有相同三段式设计）
- 双语文档需要显式的版本绑定机制（`source_commit` 字段），否则 Agent 会产生幻觉引用。（Tom Johnson 的 feedback loop 实验有直接数据：约 1/5 的 build log 引用从未实际发生）

**证据不足或尚无案例的地方：**

- 跨几十个仓库的 Parallel Subagent 在实际 token 成本上会达到多少：没有开源项目公开过这个数字
- 飞书 MCP Knowledge Server 的实际效果：飞书 API 读取 + 向量化的完整链路有技术可行性，但文档场景里没有公开案例
- 双语审查 Agent 的准确率：中英文档一致性判断属于 Agent 擅长的任务，但无定量数据

**已知的不可绕过的约束：**

- 文档工程师的人工审核不能省略。DocsFab、Tom Johnson 和 passo.uno 三方在这点上一致：Agent 生成草稿，人工签核，不直接合并。
- Wiki 和飞书文档不能作为 Agent 写入目标，只能作为读取来源。

---

## 对 TC 从业者意味着什么

**1. 第一个月：只做来源整理，不写一行 Agent 代码**

**前提**：你有几十个仓库，文档散布在飞书、Wiki 和 RTD，还没有清晰的「哪里是权威版本」。

**操作**：用一周时间建一份来源地图——每个仓库填一张表：文档在哪里（docs/ 仓库 / GitHub Wiki / 飞书），哪个是对外发布的权威版本，中英文各在哪个文件，最近一次由人工更新是什么时候。这张表就是 Orchestrator Agent 的配置文件雏形。

**预期结果**：在开始构建 Agent 之前，你会发现哪些仓库根本没有文档、哪些 Wiki 和 RTD 内容矛盾、双语同步已经滞后了多久。这些发现比任何 Agent 都更有价值，因为它们决定了 Agent 要解决什么问题。

**2. 在所有文档 frontmatter 加 `source_commit` 字段**

**前提**：你有双语文档，英文和中文文件分开存放，需要追踪它们的同步状态。

**操作**：在每个文档文件的 YAML frontmatter 里加两个字段：`source_commit`（上次同步时对应的源文件 git commit hash）和 `last_synced`（同步日期）。可以写一个脚本批量给现有文件加上这两个字段，初始值设为当前 HEAD。

**预期结果**：双语同步问题从「不知道哪个版本更新」变成「可以用 git log 精确计算哪些文件需要同步」。这是给 Agent 提供可靠输入的前提，没有这个字段，Agent 只能猜测同步状态。

**3. 在 org 层面建一个共享的文档治理 workflow**

**前提**：你有至少 5 个仓库需要文档质量检查，分别配置成本太高。

**操作**：在 org 下建一个 `.github/workflows/doc-governance.yml` 的共享 workflow，包含 Vale + Lychee + 双语一致性检查三个步骤。各仓库通过 `uses: {org}/.github/.github/workflows/doc-governance.yml@main` 引用，不需要各自维护。

**预期结果**：新仓库加入时自动继承治理规则，Vale 术语表统一在 org 层面维护，所有仓库共享同一套规范，文档工程师只需要维护一个 workflow。

**4. 把 GitHub Wiki 变成「Issue 生成器」而不是「写入目标」**

**前提**：你的开发者有在 GitHub Wiki 上记录内容的习惯，但这些内容没有进入正式文档。

**操作**：配置一个每周运行的 Repo Scanner Agent，扫描各仓库 Wiki 的最近 7 天更新，把发现的「RTD 文档里缺失的内容」和「Wiki 与 RTD 的矛盾点」整理成 Issue，自动打 `docs:wiki-gap` 标签，分配给文档工程师。Agent 不直接修改 Wiki。

**预期结果**：把开发者自发写在 Wiki 上的内容，变成文档工程师的工作队列。Wiki 的内容不会丢失，但进入正式文档的决策权留在人手里。

---

## 实操示例

**示例一：双语文档 frontmatter 模板**

```yaml
---
title: "API Reference: User Management"
title_zh: "API 参考：用户管理"
source_commit: "a3f9c12"      # 上次同步时的源文件 commit hash
last_synced: "2026-12-18"
lang: en                       # 当前文件语言
counterpart: api-user-mgmt.md  # 对应语言的文件名
---
```

Agent 检查双语同步时，只需要比对 `source_commit` 和当前 HEAD，不需要比较全文内容。

**示例二：org 级共享治理 workflow**

```yaml
# .github/workflows/doc-governance.yml（放在 org 的 .github 仓库）
name: Doc Governance
on:
  pull_request:
    paths: ['docs/**']
  schedule:
    - cron: '0 2 * * 1'   # 每周一凌晨 2 点全库扫描

jobs:
  governance:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Vale 风格检查
        uses: errata-ai/vale-action@v2
        with:
          files: docs/
          reporter: github-pr-review
          fail_on_error: false     # 只报告，不阻断合并

      - name: Lychee 链接检查
        uses: lycheeverse/lychee-action@v1
        with:
          args: docs/**/*.md --format json --output lychee-report.json

      - name: 双语同步检查
        run: |
          python scripts/check-sync.py --report sync-report.json

      - name: LLM 二次判断（仅处理有问题的文件）
        if: ${{ steps.vale.outputs.alerts > 0 || steps.lychee.outputs.exit_code != 0 }}
        run: |
          claude -p "以下是 Vale 和 Lychee 的报告，只处理这些已知问题。
          判断哪些需要人工修改，哪些是误报。输出修改建议。
          $(cat lychee-report.json sync-report.json)" > agent-suggestions.md

      - name: 上传报告
        uses: actions/upload-artifact@v4
        with:
          name: doc-governance-report
          path: |
            lychee-report.json
            sync-report.json
            agent-suggestions.md
```

各仓库的 workflow 文件只需要两行：

```yaml
jobs:
  doc-check:
    uses: {your-org}/.github/.github/workflows/doc-governance.yml@main
```

**示例三：Repo Scanner subagent 定义**

```markdown
---
name: repo-scanner
description: 当 Orchestrator 需要扫描某个仓库的代码变更、检查是否有需要更新文档的 changelog 或 API diff 时调用。每次只处理一个仓库。
tools: Read, Grep, Glob, Bash
---

## 任务

分析指定仓库自上次文档同步（source_commit）以来的代码变更，
输出需要更新文档的变更列表。

## 输入

- 仓库路径：{repo_path}
- 上次同步 commit：{source_commit}

## 步骤

1. `git log {source_commit}..HEAD --oneline` 获取变更列表
2. 筛选影响公开 API、配置项、CLI 命令的变更（排除测试、CI 配置）
3. 对每个相关变更，找到 docs/ 里对应的文档文件
4. 输出结构化报告：{repo} | {commit} | {变更描述} | {需要更新的文档文件}

## 输出格式

```json
{
  "repo": "org/repo-name",
  "scanned_commits": 23,
  "doc_updates_needed": [
    {
      "commit": "abc123",
      "change": "新增 --dry-run 参数到 deploy 命令",
      "affected_docs": ["docs/cli/deploy.md", "docs/cli/deploy_en.md"],
      "priority": "high"
    }
  ]
}
```

## 参考来源

| 来源 | 证据层级 | 链接 |
|---|---|---|
| 参考文档《Claude的两种Multi-Agent架构》 | 有规格说明（无案例数据） | 用户提供 |
| Tom Johnson：Building machines that work with other machines | 有实际工作流案例，无定量数据 | [idratherbewriting.com](https://idratherbewriting.com/blog/building-machines-skills-for-tech-comm-workflows) |
| Tom Johnson：Achieving a feedback improvement loop | 有实验数据（1/5 幻觉引用率） | [idratherbewriting.com](https://idratherbewriting.com/blog/improvement-feedback-loop-docs) |
| passo.uno：agentic workflows for docs | 作者主张，有架构设计，无独立验证 | [passo.uno](https://passo.uno/agentic-workflows-for-docs/) |
| NVIDIA DocsFab | 有实现代码，alpha 阶段，无效果数据 | [GitHub](https://github.com/NVIDIA-AI-Blueprints/docsfab) |

---

（调研日期：2026-12-18，覆盖来源 5 个，含用户提供参考文档 1 份）
