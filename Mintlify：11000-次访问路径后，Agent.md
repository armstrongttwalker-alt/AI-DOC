---
created: 2026-12-17T14:22:48 (UTC +08:00)
tags: []
source: https://mp.weixin.qq.com/s/LUFcS1MahPVvy1mHpvurmQ
author: 睿齐
---

# Mintlify：11000 次访问路径后，Agent

> ## Excerpt
> 文档站的大部分流量已经不再是人在读，而是 Agent 在消费。

---
大家好，我是睿齐。

今年 12 月，Mintlify 和 Ora 的研究团队发布了一项针对 Agent 如何消费文档的观察。他们追踪了 20 多个文档站上超过 11,000 次 Agent 访问路径，试图回答一个问题：Agent 在文档里到底在找什么？

![Image](mintlify11000-%E6%AC%A1%E8%AE%BF%E9%97%AE%E8%B7%AF%E5%BE%84%E5%90%8E/640.webp)

**文档正在被接口化**

Agent 在找的不是漂亮的段落，而是能导航到答案的结构。Mintlify 在自己的数据里提到：

![Image](mintlify11000-%E6%AC%A1%E8%AE%BF%E9%97%AE%E8%B7%AF%E5%BE%84%E5%90%8E/640.1.webp)

换句话说，文档站的大部分流量已经不再是人在读，而是 Agent 在消费。

这 11,000 次访问来自 Mintlify 托管的站点，样本有边界，不能外推成"所有文档站都如此"。但它指出了一个清晰的方向：文档工程正在从"页面写作"转向"接口设计"——如果你的文档不能被 Agent 解析和跟随，那么写得再顺也白搭。

Mintlify 的研究把这种现象描述为"文档的接口化"。

十几年前，API 文档从"给开发者看的说明"变成"给程序调用的接口描述"。Swagger、OpenAPI 这些规范的出现，让文档不只是"读"的，还可以"执行"。今天，Agent 正在做类似的事——它不只是来"了解"你的产品，它是来"完成一件事"的：部署、配置、调试、集成。文档必须能够支撑它把这件事做完。

这意味着，写文档的人需要开始像设计接口一样设计文档：信息分块清晰、元数据内聚、导航可预测。

![Image](mintlify11000-%E6%AC%A1%E8%AE%BF%E9%97%AE%E8%B7%AF%E5%BE%84%E5%90%8E/640.2.webp)

**收益不在多写内容，而在约束位置**

一个反直觉的发现是：给页面加很多"给 Agent 看"的注释，效果并不好。

Mintlify 的工程团队最初也想过这个方向。他们给编码 Agent 做了一个 CLI，希望 Agent 能按最新指引操作。结果没什么效果。后来他们改了一行 AGENTS.md 里的指令，把约束收紧，Claude Sonnet 在最难任务上的通过率从约五分之一提升到几乎每次都能过。

这个数字来自 Mintlify 内部任务集，不能说明所有 Agent 任务都有同样提升。但 Mintlify 公布的对比表很有说服力：

![Image](mintlify11000-%E6%AC%A1%E8%AE%BF%E9%97%AE%E8%B7%AF%E5%BE%84%E5%90%8E/640.3.webp)

同样，Mintlify 的原话是：

![Image](mintlify11000-%E6%AC%A1%E8%AE%BF%E9%97%AE%E8%B7%AF%E5%BE%84%E5%90%8E/640.4.webp)

这说明，收益不在"多写内容"，而在"把约束放在 Agent 一定会读的位置"。

页面注释的问题在于，它可能被提示注入过滤掉，或者在摘要抓取中丢失。你写了很多，Agent 根本没读到。相反，AGENTS.md 这类文件是 Agent 的"必读入口"——就像人的"快速开始"一样，Agent 会优先消费。

另一个值得注意的方向是 Markdown 镜像。Tom Johnson 提到，把弃用状态、可用性、版本等顶层页注，以内联方式带进每一个独立 chunk，是避免"拆块丢上下文"的关键。当 Agent 只取走文档的一小块时，它仍然能判断这块内容是否仍然有效、适用于哪个版本、是否已被弃用。

![Image](mintlify11000-%E6%AC%A1%E8%AE%BF%E9%97%AE%E8%B7%AF%E5%BE%84%E5%90%8E/640.5.webp)

这再次说明，文档工程的关键不是写更多，而是让每一部分信息在独立被消费时仍然完整。

**工具与操作手册正在合并发货**

如果文档正在变成接口，那么"怎么用"和"用什么"的边界也在模糊。

Anthropic 最近在 MCP 发布两周年时推出了 Skills over MCP。简单来说，MCP server 现在可以随工具一起分发 skills，而且 skills 会随 server 更新同步更新。

![Image](mintlify11000-%E6%AC%A1%E8%AE%BF%E9%97%AE%E8%B7%AF%E5%BE%84%E5%90%8E/640.6.webp)

这带来什么变化？

过去，一个工具的使用方法通常写在文档站里，工具本身在另一个地方分发。用户要先拿到工具，再去文档站查怎么用。现在，"工具"和"操作手册"可以一起发货：server 里既有可调用能力，也有告诉 Agent 怎么用的技能定义。

这对做文档、做产品的人来说，意味着竞争点变了。可卖的不再是"我能不能生成 Markdown"，而是"我是否把约束放在了 Agent 必读的位置，并且可以度量效果"。

**对 TC 从业者意味着什么**

对一线技术文档和内容工程师来说，最直接的改变是：你不再只写给"人"看，你还要设计给 Agent 消费的接口。

这并不意味着写作变得不重要，而是写作的目标变了。好的语言、清晰的结构依然是基础，但仅有这些不够。你还需要考虑：

-   文档是否能被切分成独立的、自包含的 chunk？
    
-   每个 chunk 是否携带了版本、可用性、弃用状态等元数据？
    
-   硬约束是放在 Agent 会读的位置，还是藏在正文注释里？
    

可以立刻做三件事：

**第一，为文档生成结构化的 Markdown 镜像。**

不要只把精力放在渲染后的 HTML 页面上。准备一份结构化的 Markdown 版本，让 Agent 可以直接解析和索引。

**第二，把 chunk 级元数据内联到每一块。**

弃用状态、可用性、版本、适用平台——这些信息原本可能在页面顶部，Agent 拆块后读不到。把它们内联到每一块里，保证 Agent 取走任何一块都能获得完整上下文。

**第三，把硬约束从正文注释移到 Agent 必读入口。**

比如 AGENTS.md 或技能入口。正文注释容易被过滤或丢失，而 Agent 入口文件是被明确消费的。

**总结**

文档工程师的角色正在从"内容的搬运工"变成"信息接口的设计师"。

这不是说我们要放弃对人读者的关注，而是说，未来的文档必须同时服务两类"消费者"：人和 Agent。前者需要可读性，后者需要可消费性。

当 Agent 开始照着文档把事做完，文档的验收标准就不再是"写得好不好"，而是"它能不能被照着做完"。

这或许是技术文档领域近几年来最大的范式转移。

**可复用清单**

-   为文档生成结构化 Markdown 镜像，作为 Agent 可解析接口
    
-   把 chunk 级元数据（版本、可用性、弃用状态）内联到每一块
    
-   把硬约束从正文注释移到 AGENTS.md / 技能入口等 Agent 必读位置
    
-   引用厂商自报数据时加样本限制，不可外推
    

**参考资料**

-   Mintlify × Ora: How do agents use documentation
    
-   Mintlify: We gave agents better instructions
    
-   Anthropic: MCP servers can now ship skills, run tasks
    
-   Tom Johnson: Should you put agent-directed notes in your docs?
    
-   Tom Johnson: Agent readability: Carrying over top-level page notes into independent chunks
    

**说明**

考虑到公众号对正文外链的限制，文章不附网页链接，如果有感兴趣的文章，按作者和标题检索即可查找原文。

**延伸阅读**

除了本文重点讨论的研究，近期技术写作 / 文档工程博客圈还有不少相关更新。在此特别感谢王朝晖老师慷慨分享行业专家博客列表，借助与 AI 的帮助，使定期观察行业动态成为可能。

**AI × 文档工程**

**作者**：Tom Johnson

**文章**：A list of things going on in my AI-related world

**概述**：盘点 .md 镜像、llms.txt、Developer Knowledge API、agentic 流量追踪等并行项目。

**作者**：Tom Johnson

**文章**：Should you put agent-directed notes in your docs?

**概述**：多数面向 agent 的页面注释没必要，Markdown 镜像才是例外。

**作者**：Tom Johnson

**文章**：Rediscovering the quick reference for a new audience: agents**

概述**：为 API 新增「给 agent 看的」速查页：要点、配置、常见错误。

**作者**：Tom Johnson

**文章**：Agent readability: Carrying over top-level page notes into independent chunks

**概述**：内容分块后，如何把弃用状态、可用性、版本等页注带进每个独立 chunk。

**作者**：CoffeeCup.tech

**文章**：From a Chat Artifact to the Agent Harness

****概述****：与 Claude 协作，把对话里的动效原型打磨成可复用的 agent harness。

**作者**：Gaurav Trivedi

**文章**：I Built Work Hub to Keep Tabs on My Work

**概述**：自建 Work Hub 跟踪 Claude Code 中的承诺、Jira 建议与延期理由。

**文档工程与方法**

**作者**：This is important

**文章**：Why documentation won't go fully headless

**概述**：回应「文档是否会全面 headless」：不会，理由与内容承载方式有关。

**作者**：Passo.uno

**文章**：Protecting Docs Taste at Scale

**概述**：写作变廉价后该守住什么：诚实与品味。

**作者**：Tom Johnson

**文章**：A three-phase path to reinventing the tech comm career

**概述**：把 5 天例行文档工作压到 1 天后，如何重构 TC 职业。

**作者**：Tom Johnson

**文章**：Documentation at Scale with Andrew Etter

**概述**：谈规模化文档、Markdown 简洁性以及文档团队存在的问责理由。

今天的分享，就是这些内容，后续我们也会尽量每月定期进行行业观察。如果你喜欢这篇文章，觉得有所启发和帮助，记得点赞和分享；如果你也在思考如何让 AI Agent 更好地辅助文档开发，欢迎留言给我。

![图片](mintlify11000-%E6%AC%A1%E8%AE%BF%E9%97%AE%E8%B7%AF%E5%BE%84%E5%90%8E/640.gif)

同类推荐：

[AI辅助技术文档开发：从需求登记，到文档发布 | 技术传播](https://mp.weixin.qq.com/s?__biz=MzU3OTM4OTkzNQ==&mid=2247488492&idx=1&sn=dbdbefa2b01b5690aef6bbb6a6d3b58f&scene=21#wechat_redirect)

[AI编程蜜月期过后：技术债加速累积的困局与破局 | AI实践](https://mp.weixin.qq.com/s?__biz=MzU3OTM4OTkzNQ==&mid=2247488449&idx=1&sn=901e5aa927e546d4b2ccbdf4b8c424f2&scene=21#wechat_redirect)

[从“代码搬运工”到“技术决策者” | AI实践](https://mp.weixin.qq.com/s?__biz=MzU3OTM4OTkzNQ==&mid=2247488435&idx=1&sn=7a56bd3d05e2a0458783260f21fb725e&scene=21#wechat_redirect)

[META：AI 工程化落地的自主生长秩序 | Canopy·帷](https://mp.weixin.qq.com/s?__biz=MzU3OTM4OTkzNQ==&mid=2247488243&idx=1&sn=bcd5b7955b86e742034596eca3bc1f74&scene=21#wechat_redirect)

[hexa-product：从产品设计到需求下发 | HEXACANOPY](https://mp.weixin.qq.com/s?__biz=MzU3OTM4OTkzNQ==&mid=2247488236&idx=1&sn=ca0f97af3ebb10761664cffcac9a3587&scene=21#wechat_redirect)

[Canopy·帷：用上帝视角俯瞰整个 AI 实践的系统架构 | AI 实践](https://mp.weixin.qq.com/s?__biz=MzU3OTM4OTkzNQ==&mid=2247488200&idx=1&sn=bbf56ed2e7915c14de43a74414bf7a46&scene=21#wechat_redirect)

[自己开发自己用，AI技能包开发的狗食原则 | HEXACANOPY](https://mp.weixin.qq.com/s?__biz=MzU3OTM4OTkzNQ==&mid=2247488183&idx=1&sn=96085d57f5079c349ef448c3f8c5c681&scene=21#wechat_redirect)

[hexa-requirement：从需求分解到迭代执行 | HEXACANOPY](https://mp.weixin.qq.com/s?__biz=MzU3OTM4OTkzNQ==&mid=2247488166&idx=1&sn=039bc7a6decef3b1baa88ad30b8cabd4&scene=21#wechat_redirect)

[hexa-task：我的第一款Agent插件产品 | HEXACANOPY](https://mp.weixin.qq.com/s?__biz=MzU3OTM4OTkzNQ==&mid=2247488149&idx=1&sn=f93e636e695c94f7033f67bb709e78df&scene=21#wechat_redirect)

[观点：在AI时代，对人来说什么能力更重要 | AI实践](https://mp.weixin.qq.com/s?__biz=MzU3OTM4OTkzNQ==&mid=2247487842&idx=1&sn=b590716dcfa3c3038de909371cc289e2&scene=21#wechat_redirect)

[AI辅助管理：将零散笔记整理为结构化MOC目录 | Obsidian实践](https://mp.weixin.qq.com/s?__biz=MzU3OTM4OTkzNQ==&mid=2247487936&idx=1&sn=016507de317b515914537c6ce0ccfd34&scene=21#wechat_redirect)

[AI实践：从PDF文件提取非标准数据表格 | 技术传播](https://mp.weixin.qq.com/s?__biz=MzU3OTM4OTkzNQ==&mid=2247487921&idx=1&sn=918fdee4383c0d36f4c967c2b90416af&scene=21#wechat_redirect)

[我的AI指令写作教练和优化助手 | AI实践](https://mp.weixin.qq.com/s?__biz=MzU3OTM4OTkzNQ==&mid=2247487907&idx=1&sn=9848894ff1a9db852214f94f6d0cfe96&scene=21#wechat_redirect)

[AI辅助编程：Sphinx文档工程自动化发布脚本 | 技术传播](https://mp.weixin.qq.com/s?__biz=MzU3OTM4OTkzNQ==&mid=2247487798&idx=1&sn=419e8eee264734353476d62f41dd1a80&scene=21#wechat_redirect)

[工程实践：抵制Word排版，从改进工作流做起 | 技术传播](https://mp.weixin.qq.com/s?__biz=MzU3OTM4OTkzNQ==&mid=2247487860&idx=1&sn=23a9ab3a444cb38bac2453103805f822&scene=21#wechat_redirect)

[关于语言模型私有化部署的讨论 | AIGC实践](https://mp.weixin.qq.com/s?__biz=MzU3OTM4OTkzNQ==&mid=2247487243&idx=1&sn=1824a3e9cedd0a5585436ef0fdea3e83&scene=21#wechat_redirect)

[Upscayl：开源AI图像放大增强工具 | AIGC实践](https://mp.weixin.qq.com/s?__biz=MzU3OTM4OTkzNQ==&mid=2247487256&idx=1&sn=0038a45346534d7e3ebfadc72eee2977&scene=21#wechat_redirect)

[关于AIGC时代中TC实践与机遇的一点个人思考 | AIGC实践](https://mp.weixin.qq.com/s?__biz=MzU3OTM4OTkzNQ==&mid=2247487232&idx=1&sn=3bb550bf31dc98f97ea355e0e36b24db&scene=21#wechat_redirect)

![Image](mintlify11000-%E6%AC%A1%E8%AE%BF%E9%97%AE%E8%B7%AF%E5%BE%84%E5%90%8E/640.7.webp)

睿齐

知识工程实践

文档工程实践

AI应用实践

**汪力迪**

**公众号：techcomm / htstory**

**微信号：bgrichi** 

**邮箱：hash\_0813@163.com**
