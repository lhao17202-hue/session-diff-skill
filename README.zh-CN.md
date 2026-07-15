# Session Diff

<p align="center">
  <b>AI 编程会话自动审计工具</b><br>
  捕获每次会话的文件变更、任务摘要和关键决策，生成结构化审计报告
</p>

<p align="center">
  <img src="https://img.shields.io/badge/python-3.9+-blue.svg" alt="Python">
  <img src="https://img.shields.io/badge/license-MIT-green.svg" alt="License">
  <img src="https://img.shields.io/badge/platform-cross--platform-lightgrey.svg" alt="Platform">
</p>

---

[English](README.md)

## 这是什么？

Session Diff 解决了 AI 辅助编程中一个简单但普遍的痛点：**一次漫长的会话结束后，你根本不知道 AI 到底改了哪些文件、做了什么。**

它通过结合两个信息源，为每次 AI 编程会话生成一份结构化审计报告：

- **Git diff** — 客观的文件变更记录（改了哪些文件、增减了多少行）
- **会话上下文** — 任务描述、决策记录、遇到的错误、待完成事项

最终产出一份 Markdown 报告，清楚回答"这次会话到底发生了什么？"

> 如果你日常使用 AI 编程工具写代码，但经常困惑于"AI 刚才改了什么"——这就是为你准备的。

## 快速开始

```bash
git clone https://github.com/lhao17202-hue/session-diff-skill.git
cd session-diff-skill
# 纯 Python 脚本，无需 pip install，Python 3.9+ 即可
```

### 三步上手

```bash
# 1. 初始化项目（只需一次）
python scripts/setup.py --project-dir ~/my-project

# 2. 正常进行 AI 编程会话...

# 3. 会话结束时生成审计报告
python scripts/session_diff.py --project-dir ~/my-project \
  --summary "实现 JWT 认证并修复导航栏响应式布局" \
  --tasks "创建登录 API|配置 JWT 中间件|修复 Safari 下导航栏 CSS" \
  --decisions "JWT 替代 Session=无状态方案更适合微服务扩展" \
  --errors "JWT secret 缺失=config:已添加到 .env 并增加启动校验" \
  --pending "前端登录页面=等待设计稿" \
  --tags "auth,backend,bugfix"
```

## 效果预览

```markdown
# Session Audit -- 2026-07-15 14:30

## Overview
| Metric | Value |
|--------|-------|
| Session ID | s_20260715_143000 |
| Files changed | 5 |
| Lines | +120 -45 |
| Summary | 实现 JWT 认证并修复导航栏响应式布局 |

## Tasks Completed
1. 创建登录 API
2. 配置 JWT 中间件
3. 修复 Safari 下导航栏 CSS

## Files Changed
| File | Status | Additions | Deletions |
|------|--------|-----------|-----------|
| src/auth/login.ts | Modified | +45 | -10 |
| src/middleware/auth.ts | Added | +60 | -0 |
| src/components/Nav.tsx | Modified | +15 | -35 |

## Key Decisions
- **JWT 替代 Session**: 无状态方案更适合微服务扩展

## Errors & Resolutions
| Error | Category | Resolution |
|-------|----------|------------|
| JWT secret 缺失 | config | 添加到 .env 并增加启动校验 |

## Git Diff Summary
```
 src/auth/login.ts      | 55 ++++++++++++++++++++------------
 src/middleware/auth.ts  | 60 ++++++++++++++++++++++++++++++++++
 src/components/Nav.tsx  | 50 ++++++++++++-----------------
 3 files changed, 120 insertions(+), 45 deletions(-)
```
```

完整示例见 [`examples/`](examples/) 目录。

## 工作原理

```
AI 编程会话结束
        |
        v
  git diff --stat HEAD    -->  客观文件变更
  git diff --name-status  -->  逐文件状态
        |
        v
  + AI 提供的上下文       -->  任务、决策、错误
        |
        v
  结构化 Markdown 报告    -->  .session-diff/YYYY-MM-DD/s_{time}.md
```

两种信息源的分工是有意设计的：Git 提供客观事实（什么文件变了），AI 提供上下文（为什么、做了什么决策、遇到了什么问题）。两者结合构成完整的审计记录。

## 数据存储

所有报告存储在项目根目录的 `.session-diff/` 下：

```
.session-diff/
├── sessions/
│   └── YYYY-MM-DD/
│       └── s_{timestamp}.md    (审计报告)
└── index.json                  (会话索引)
```

建议将 `.session-diff/` 加入 `.gitignore`，保持审计报告本地化。

## 集成方式

Session Diff 不绑定任何特定 AI 编程工具：

| 方式 | 说明 |
|------|------|
| 手动 | 每次会话结束后运行 `session_diff.py` |
| Git Hook | 配置 post-commit hook 自动生成报告 |
| AI Tool Hook | 接入 AI 工具的 post-session hook |
| 定时任务 | 定时生成审计摘要 |

## 项目结构

```
session-diff-skill/
├── README.md
├── README.zh-CN.md
├── SKILL.md                    # AI Skill 定义
├── scripts/
│   ├── session_diff.py         # 审计报告生成器
│   └── setup.py                # 项目初始化脚本
└── examples/                   # 示例输出
```

## 适用场景

- 个人开发者使用 AI 辅助编程，需要审计追踪
- 团队需要审查 AI 工具在代码库中的变更
- 开源项目维护者需要记录 AI 辅助贡献
- 任何想知道"AI 刚才对我的项目做了什么"的人

## 贡献

欢迎 Issue 和 PR。详见 [CONTRIBUTING.md](CONTRIBUTING.md)

## 许可证

MIT (c) [lhao17202-hue](https://github.com/lhao17202-hue)
