# 飞书（Lark）连接、版本备份与安全改稿实战手册

> 基础认证与红线规则以全局规则 `~/.gemini/config/rules/feishu.md` 为准；本手册沉淀在真实长文多轮精修中踩过并验证通过的 **Windows PowerShell 5.1 + `lark-cli` 实战避坑与标注保护 SOP**。

---

## 一、连接与身份底线

1. **唯一绝对路径入口**（不依赖 PATH）：
   ```powershell
   $LARK = Join-Path $env:USERPROFILE ".local\bin\lark-cli.exe"
   ```
   （macOS / Linux 通常为 `~/.local/bin/lark-cli`。）
2. **禁止破坏本机密钥库登录态**：严禁运行 `auth login`、`auth logout`、`auth qrcode`。首次检查运行：
   ```powershell
   & $LARK auth status
   ```
   看到 `"credentialSource": "local"` 且 `user` 为 `ready` 或 `needs_refresh` 即正常。
3. **文档操作一律带 `--as user`**，使用用户本人身份，绝不用 bot 身份改动用户文档。

---

## 二、Windows PowerShell 5.1 + `lark-cli` 高频避坑清单

1. **所有命令先设 UTF-8 编码头**：
   ```powershell
   $OutputEncoding = [Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false); chcp 65001 > $null
   ```
2. **`docs +search` 空查询必须用等号连接 `--query=""`**：
   - ❌ `--query ""`（PowerShell 5.1 会把后面的 `--format table` 误判为 positional argument 报错）
   - ✅ `& $LARK docs +search --as user --query="" --page-size 10 --format table`
3. **区分 `--doc-format` 与 `--format`**：
   - `--doc-format` 控制文档正文格式（`xml` / `markdown`）；
   - `--format` 控制 CLI 外层输出格式（`json` / `pretty` / `table` / `ndjson` / `csv`）。
   - ❌ `docs +fetch --format markdown`（会报 `invalid value "markdown" for --format`）
   - ✅ `docs +fetch --as user --doc "<URL或token>" --doc-format xml` 或 `--doc-format markdown`
4. **下载文档内嵌图片（`docs +media-download`）两个坑**：
   - 参数名是 **`--token`**，不是 `--file-token`；
   - `--output` 路径受内置安全沙箱限制，写到 `.gemini\brain\...` 会报 `unsafe output path`。**必须先下载到 `$env:TEMP\...` 或当前工作目录**：
     ```powershell
     $imgDir = Join-Path $env:TEMP "feishu_imgs"
     New-Item -ItemType Directory -Force -Path $imgDir | Out-Null
     & $LARK docs +media-download --as user --token "<img_token>" --output "$imgDir\img.png"
     ```
5. **查询 Wiki 节点优先用 shortcut，避开 PowerShell raw JSON 引号坑**：
   - ❌ `wiki spaces get_node --params '{"token":"..."}'`（PowerShell 传给原生 exe 时单引号 JSON 易被剥离双引号导致解析报错）
   - ✅ `& $LARK wiki +node-get --node-token "<URL或token>" --as user --format json`
6. **PowerShell `Out-File -Encoding utf8` 会写 BOM**：
   - 用 Python 读取 PowerShell 导出的 JSON/文本文件时，**一律用 `encoding="utf-8-sig"`**，否则 `json.load()` 报 `Unexpected UTF-8 BOM`。
7. **上传本地 Markdown 含空格配图路径**：
   - 先用脚本把 Markdown 里 `%20` 等 URL 编码解码为真实本地相对路径并逐张核验文件存在，写入临时上传文件，在 Markdown 所在目录执行：
     ```powershell
     Set-Location "<md所在目录>"
     & $LARK docs +create --as user --doc-format markdown --parent-token "<父节点token>" --title "<标题>" --content "@./_feishu_upload.md"
     ```
   - 上传验收通过后，通过 Recycle Bin 清理临时 `_feishu_upload.md`，不改动用户原 `.md` 文件。

---

## 三、版本备份铁律与「保护用户高亮/下划线标注」红线

### 1. 默认新建版本，绝不覆写原稿
- 只要用户没有明确说“直接在原文档里改”，每次整篇改稿一律通过 `docs +create --as user --doc-format xml --parent-token "<原父节点token>" --content "@./_upload.xml"` 生成**全新版本文档**（v3 / v4 / v5），保留原文档作为安全回档。
- 只有用户明确要求“直接在我发的这个链接里修改 / 只改备注部分”时，才原地执行 `docs +update`，并且**每次原地修改都必须逐条汇报修改清单**。

### 2. ⚠️ 保护用户的飞书黄色高亮与下划线标注（极其重要！）
- **技术事实**：飞书 `docs +update --command block_replace` 或重新创建 XML 文档，**都会把用户在飞书界面手工加上的黄色底纹高亮、文字颜色、下划线样式彻底洗掉**！
- **必须遵守的 3 条保护 SOP**：
  1. **提前提醒顺序**：在多轮协作改稿阶段，主动提醒用户——「文字、标点和去 AI 味全部定稿后，最后一步再在飞书界面手动标黄和加下划线，避免改稿时样式被接口洗掉」。
  2. **改前先预警**：如果用户发来的链接里已经做了手工标黄/下划线（或说明是准备发出的最终稿），动手调 `block_replace` 前**必须先明确提醒风险**，优先改为「只拉取审计并列出修改建议，由用户手动点改」，避免让用户的心血白标。
  3. **最小化替换原则**：若用户明确同意原地用接口修改，先用 `docs +fetch --as user --doc "<doc>" --detail with-ids` 精准定位每个 block ID，**只替换确需改动文字的最小 block 范围**，绝不顺手整节/整篇覆盖未改动的段落与图片块。

---

## 四、长文档分批写 XML 与双端验收 SOP

### 1. 分批写入，杜绝输出卡死
生成整篇飞书 XML（尤其含 20+ 张配图、4000+ 字的长文）时，**严禁试图一次 tool call 输出完整 XML**：
- **第 1 批**：用 `write_file`（`Overwrite=true`）写入 `<title>` 到前 1/3 章节；
- **第 2 批**：用 `write_file`（`Append=true`）追加中间 1/3 章节；
- **第 3 批**：用 `write_file`（`Append=true`）追加末尾章节与备注。
- 复用线上原文档图片时，保留原 XML 中的 `<img .../>` token 标签，无需重复下载上传。

### 2. 上传前校验 + 上传后回读验收（缺一不可）
1. **上传前本地校验**：用 Python 解析 `<root>` + XML 内容，确认 XML 语法无闭合错误、配图 `<img/>` 数量与预期一致，并跑一遍 [audit_de_ai.py](../scripts/audit_de_ai.py)。
2. **创建/更新飞书文档**：注意多图创建可能耗时 15–40 秒，耐心等待后台任务完成，不要贸然 kill 正在上传的任务。
3. **上传后强制回读验收**：
   ```powershell
   & $LARK docs +fetch --as user --doc "<新doc_id>" | Out-File -Encoding utf8 "<scratch>\verify.json"
   ```
   再用 [audit_de_ai.py](../scripts/audit_de_ai.py) 核对回读结果：
   - `IMG_COUNT` 与原稿一致（零丢图、零重复图）；
   - 一级/二级章节齐全；
   - 去 AI 味指标（`0` 破折号、`0` 修饰双引号、`0` 正文冒号、`0` 圆点列表、保留清爽数字列表）与合规词检查全部通过；
   - 清理工作区临时 `_upload.xml` / `_patch_chunk.xml` 文件（移至 scratch 或回收站）。
