---
name: wechat-article-craft
description: >-
  End-to-end writing, de-AI-ification (去AI味), Feishu (lark-cli) collaborative
  editing, and GitHub style-archive workflow for WeChat official account (公众号)
  tech, AI, and popular-science review articles. Use whenever the user asks to
  plan, draft, polish, audit, de-AI-ify, or review an article (in local Markdown
  or Feishu docs), preserve manual highlights/underlines during Feishu edits,
  cross-check against client briefs/official docs, or calibrate writing voice
  against their GitHub article archive.
---

# 公众号科技实测撰稿 · 去 AI 味 · 飞书与 GitHub 协作 Skill

本 Skill 沉淀自真实商业合作与实测文章生产全流程，覆盖**选题策划 → GitHub 过往风格校准 → 小白科普撰稿 → 精准去 AI 味 → 飞书安全改稿与标注保护 → 交付前自动化核验**。

按需读取对应专题手册（Progressive Disclosure，无需一次全读）：
- 撰稿、小白科普、精准去 AI 味与排版规范：[writing-and-de-ai-guide.md](./references/writing-and-de-ai-guide.md)
- 飞书连接、版本备份、XML 分批写入与标注保护：[feishu-lark-cli-playbook.md](./references/feishu-lark-cli-playbook.md)
- GitHub 私有归档库读取与多轮协作纪律：[github-archive-and-workflow.md](./references/github-archive-and-workflow.md)
- 自动化去 AI 味与合规质检脚本：[audit_de_ai.py](./scripts/audit_de_ai.py)

---

## 一、不可违背的 6 条核心铁律

1. **绝不迎合、只按真实证据说话**
   - 文章面向公众，严禁为讨好作者把废图、空转日志或无意义案例硬吹成有用。
   - 所有数据、耗时、报错、界面文案必须逐张核对原始截图与官方文档，零脑补、零编造。
2. **只审/只问时绝不动文档；改稿默认新建版本留回档**
   - 用户说「先列出来看 / 只给策略 / 只回答不改文档」时，严格只读不写。
   - 修改飞书文档时，**默认绝不覆写原文档**，一律新建版本文档（如 v3 → v4 → v5）；仅在用户明确要求「直接在这个链接里改」时才原地按块修改，并逐条汇报每一处改动。
3. **严禁无预警洗掉用户的飞书高亮与下划线标注**
   - `lark-cli docs +update --command block_replace` 与重建 XML 文档都会清除飞书里的**黄色底纹高亮、文字颜色与下划线**。
   - **前置动作**：定稿过程中务必提前提醒用户「先全部定完文字和结构，最后再手工标黄/加下划线」。若文档已含人工标注，动手修改前必须先告知风险，尽量只替换确需改字的最小 block，或直接给出修改清单由用户手工微调。
4. **精准去 AI 味，但绝不“改过头”**
   - **必须清零/严控**：破折号（`——`）、修饰性双引号（`“”`，统一换 `「」` 或 `【】`）、正文/标题中文冒号（`：`）、圆点无序列表（`•` / `<ul>`）、「不是……而是……」及其近亲对仗句式、生硬 AI 比喻。
   - **必须保留**：**数字有序列表（`1. 2. 3.` / `<ol>`）可以保留**（切勿把第一/二/三硬揉成一大段导致费劲），保持短段多换行与呼吸感，保留用户亲手写出的真实口语活人感。
5. **长输出分批写、长短任务控超时**
   - 写长稿件或飞书完整 XML 时，**分 2～3 批写入**（首批 `Overwrite=true`，后续 `Append=true`），杜绝单次超长输出卡死。
   - 复杂 Python 处理脚本一律落盘到 `scratch/` 再执行，避免 Windows PowerShell 5.1 下 `python -c` 引号转义报错。
   - **长时任务不要随便杀掉，短时任务不要死等，必须设置合理超时。**
6. **飞书与 GitHub 接入底线**
   - 飞书调用遵循本机规则（如 `~/.gemini/config/rules/feishu.md`）：使用绝对路径（Windows 为 `$env:USERPROFILE\.local\bin\lark-cli.exe`，macOS/Linux 为 `~/.local/bin/lark-cli`）、一律 `--as user`、严禁执行 `auth login/logout/qrcode`。
   - 读取私有 GitHub 文章归档库（如 `Foreverwonder/<private-article-archive>`，具体名字见本地私有配置，不写进公开仓库）一律走本机 `gh api`，不走公开 HTTP 抓取或搜索；用户飞书私密内容绝不写入公开仓库。

---

## 二、标准端到端执行流程

### 阶段 1：选题核验与风格校准
1. **交叉核验原始资料**：通读甲方通稿、手册、参考稿与截图，第一时间排雷（品类边界、功能归属、合规红线），绝不被口头理解带偏。
2. **拉取 GitHub 历史稿双边校准文风**：按 [github-archive-and-workflow.md](./references/github-archive-and-workflow.md) 用 `gh api` 分别抽读 `articles/`（成稿，5～12 篇高采用率）与 `drafts/`（我的原稿，5～12 篇）。**两边都读**：表达、标题、节奏对齐成稿；实测细节、口语和第一手素材对齐原稿。
3. **发给甲方的简短构思**：未亲手实测前不把软件细节写死；提供精简口语版供作者用自己的话转述，避免“一眼 AI 模板感”。

### 阶段 2：实测陪伴与素材严审
1. 输出按顺序打勾即可跑通的《实测执行清单》与《逐节写作大纲》，两份文档随实测结果同步更新。
2. 收集全部截图后**逐张严审**：砍掉纯文字官方截图、重复图、无信息量的报错/空转图（移入交稿备注或仅留作私下反馈甲方）；核对配图顺序与文字一一对应。

### 阶段 3：初稿撰写与多轮精修
1. 严格遵循 [writing-and-de-ai-guide.md](./references/writing-and-de-ai-guide.md)：
   - 统一全篇唯一主线比喻；
   - 术语首次出现一句大白话点透，保留 1～2 处适度纵深词，删掉突兀生僻括号与“防杠式过度解释”；
   - 两张截图之间必有文字过渡；金额/比例换算成普通人有体感的算式。
2. 若用户一次性给出多段长 Prompt 修改需求，**逐段拆成独立任务项**逐一落实，并在回复中逐条核销。
3. 若甲方中途补充硬核参考稿，采用**「一减一加」策略**：不破坏小白主线、不盲目塞新图，先砍冗余废话，再以约 100 字精准暗线植入权威背书与进阶彩蛋，并在交稿备注中打消合作方顾虑。

### 阶段 4：飞书同步与去 AI 味自动化质检
1. 按 [feishu-lark-cli-playbook.md](./references/feishu-lark-cli-playbook.md) 分批生成飞书 XML，上传前本地校验 XML 语法与配图数。
2. 运行 [audit_de_ai.py](./scripts/audit_de_ai.py) 扫描文本或飞书回读 JSON，核查破折号、双引号、正文冒号、圆点列表、数字列表、「不是……而是……」、长段落及违禁词：
   ```powershell
   $OutputEncoding = [Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false); chcp 65001 > $null
   $env:PYTHONUTF8 = "1"; $env:PYTHONIOENCODING = "utf-8"
   python "<skill_dir>/scripts/audit_de_ai.py" "<待检本地md或飞书fetch的json路径>"
   ```
3. 写入或更新飞书后，必须执行 `docs +fetch` 回读线上版本，确认配图数无损、章节齐全、质检通过，再向用户交付链接与逐项修改清单。
