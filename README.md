# wechat-article-craft

公众号科技 / AI / 科普实测文章的端到端 **Agent Skill**：覆盖**选题核验 → GitHub 过往风格校准 → 小白科普撰稿 → 精准「去 AI 味」→ 飞书（`lark-cli`）安全改稿与标注保护 → 自动化质检**。

全套方法论沉淀自真实商业合作与高阅读量科技实测稿的多轮实战，不是纸面模板。所有兼容 `SKILL.md` 规范的 AI Agent（Antigravity、Claude Code、Codex、OpenClaw、WorkBuddy、Hermes 等）均可直接拉取复用。

---

## 核心解决什么问题？

1. **防迎合、防编造**：以原始截图和官方文档为唯一事实源，严审配图与案例（废图、空转日志果断砍掉），绝不为讨好作者硬吹无意义内容。
2. **精准「去 AI 味」，同时防止“改过头”**：
   - 清零破折号（`——`）、修饰性双引号（改用 `「」` / `【】`）、正文中文冒号（代码块原始 Prompt 冒号保留）、圆点无序列表（`<ul>`）与「不是……而是……」句式；
   - **保护数字有序列表（`<ol>`）与短段换行呼吸感**，绝不把「第一、第二、第三」硬揉成密不透风的一坨文字。
3. **飞书（`lark-cli`）多轮改稿安全护栏**：
   - 默认新建版本留回档，绝不覆写原稿；
   - **标注保护 SOP**：明确规避 `block_replace` 洗掉用户在飞书手动标黄与下划线的问题；
   - **长文分 2～3 批写入 XML**，杜绝超长输出卡死，并附带 Windows PowerShell 5.1 下 `lark-cli` 高频避坑清单（`--query=""`、`--doc-format`、`docs +media-download --token` 安全输出路径、`utf-8-sig` 读 BOM 等）。
4. **GitHub 私有归档库双边文风校准**：通过本机 `gh api` 同时读取 `articles/` 成稿（学改完后的表达与节奏）和 `drafts/` 原稿（保本人的口语节奏与实测细节），两边都校准。
5. **开箱即用的自动化质检脚本**：内置 [`scripts/audit_de_ai.py`](./scripts/audit_de_ai.py)，一键扫描本地 Markdown、飞书 XML 或 `lark-cli docs +fetch` 导出的 JSON。

---

## 目录结构

```text
wechat-article-craft/
├── SKILL.md                                   # 主 Skill 入口（Agent 按需加载）
├── README.md                                  # 项目说明与多 Agent 接入指南
├── references/
│   ├── writing-and-de-ai-guide.md             # 撰稿、小白科普、精准去 AI 味红黑榜与排版规范
│   ├── feishu-lark-cli-playbook.md            # 飞书连接、版本备份、XML 分批写入与标注保护
│   └── github-archive-and-workflow.md         # GitHub 私有归档库读取（gh api）与多轮协作纪律
└── scripts/
    ├── audit_de_ai.py                         # 去 AI 味、排版结构与合规词自动体检脚本
    └── sync_github.ps1                        # 一键提交并推送更新到 GitHub
```

---

## 快速安装（供任意 AI Agent 使用）

根据你使用的 AI Agent，将本仓库克隆到对应的全局 Skills 目录即可：

```bash
# Antigravity（全局生效）
git clone https://github.com/Foreverwonder/wechat-article-craft.git ~/.gemini/config/skills/wechat-article-craft

# Claude Code
git clone https://github.com/Foreverwonder/wechat-article-craft.git ~/.claude/skills/wechat-article-craft

# Codex / OpenClaw / 其他兼容 Agent（按各自 skills 目录路径克隆即可）
git clone https://github.com/Foreverwonder/wechat-article-craft.git <your-agent-skills-dir>/wechat-article-craft
```

### 手动运行自动化质检脚本

```bash
python scripts/audit_de_ai.py path/to/draft.md
# 或扫描 lark-cli docs +fetch 导出的飞书 JSON：
python scripts/audit_de_ai.py path/to/feishu_fetched.json --extra-bad "自定义禁用词1,自定义禁用词2"
```

---

## 与同账号下其他 Skill / 仓库的边界区分

| 仓库 | 职责定位 | 与本 Skill 的关系 |
| :--- | :--- | :--- |
| **`wechat-article-craft`（本仓库）** | 公众号科技/科普实测文章撰稿、去 AI 味、飞书云文档改稿与质检方法论 | 核心写作工作流 Skill |
| `<private-article-archive>`（私有，名字不公开） | 历史合作文章与配图数据归档 | 数据语料库，本 Skill 按需用 `gh api` 读取以校准文风 |
| `openclaw-win11-qwen-feishu-skill` | OpenClaw Win11 部署与飞书机器人消息网关 | 聊天网关运维，不涉及飞书云文档编辑与撰稿 |
| `yixiao-live-transcribe`（私有） | 直播回放音视频转文字与逐人分享整理 | 音视频转录流水线，非原创科普/实测撰稿 |
| `liuyao-douyin-video` / `wupai-mingli` | 六爻抖音竖屏视频制作 / 五派命理合参 | 垂直领域视频与命理 Skill |
| `governance-circuit` | 通用 AI Skill 治理电路升级元方法论 | 元规范，可用于审计或升级本 Skill |

---

## License

MIT
