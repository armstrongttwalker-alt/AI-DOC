# AI-DOC 行业观察

技术写作 / 文档工程行业观察仓库。定期生成行业观察文章，通过 GitHub Pages 发布。

## 目录结构

- `reports/` — 行业观察文章（按日期范围命名，如 `2026-12-10_2026-12-17.md`）
- `docs/` — GitHub Pages 站点目录，`docs/index.md` 是站点首页的文章索引
- `CLAUDE.md` — 工作区说明（生成流程见此文件）
- `sources.md` — 来源清单副本（操作正本在 skill 目录，见下）

## 生成与发布流程

1. 在 `E:\AI-DOC` 打开 Claude Code 会话，输入 `/techcomm-watch`
2. skill 自动确定日期范围（增量衔接）、抓取来源更新、按固定结构写成观察文章，写入 `reports/`
3. skill 同步更新 `docs/index.md` 的文章索引
4. 提交并推送到 GitHub
5. GitHub Actions 自动构建并发布 Pages 站点

## 来源清单

来源清单的操作正本位于 `~/.claude/skills/techcomm-watch/sources.md`（skill 目录），
本仓库的 `sources.md` 是随仓库发布的副本。增删来源时会同步两处。
