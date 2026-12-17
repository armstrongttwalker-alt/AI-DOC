# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 这个工作区是什么

`E:\AI-DOC` 是一个技术写作 / 文档工程行业观察工作区。核心产出是行业简报，记录 TC（Technical Communication）、文档工程、AI × 文档领域的最新动态，报告写入 `reports/` 目录。

## 触发简报

使用用户级 skill `techcomm-watch`（任何目录均可用）：

```
/techcomm-watch
帮我生成本周的技术写作行业观察简报
帮我生成 2026-12-01 到 2026-12-14 的技术写作行业观察简报
```

**日期范围规则（skill 自动处理）：**
- 显式给范围 → 按范围抓取
- 「本周」→ 近 7 天；「本月」→ 本月 1 日到今天
- 未指定 → 接着 `reports/` 下最新一期的结束日期往下增量抓取；目录为空时默认近 7 天

**站点地址**：https://ai-doc-zh.readthedocs.io/zh-cn/latest/  
**llms.txt**：https://ai-doc-zh.readthedocs.io/zh-cn/latest/llms.txt  
**llms-full.txt**：https://ai-doc-zh.readthedocs.io/zh-cn/latest/llms-full.txt

## 维护来源清单

来源清单位于 `~/.claude/skills/techcomm-watch/sources.md`（skill 目录内）。

```
把 <URL> 加到来源清单，分类是 <分类名>
从来源清单里移除 <博客名>
```

## 输出约定

- 产出为叙事风格的观察文章，不是条目列表：标题 + Excerpt、分节叙事（每节一个主题，可跨来源合并，数字紧跟样本边界声明）、「对 TC 从业者意味着什么」、可复用清单、参考资料、本期无更新来源、说明
- 范文：`reports/2026-W51.md`
- 不评价文章质量，只提炼核心观点与趋势勾连
- 引用厂商自报数据时注明样本边界，不外推
