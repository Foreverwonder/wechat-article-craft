# GitHub 私有归档库读取与多轮协作工作流规范

## 一、读取用户的 GitHub 私有文章归档库（对齐个人文风）

用户过往合作文章与草稿归档（如 `Foreverwonder/<private-article-archive>`，真名从本地私有配置取，不写进公开仓库）通常是 **Private 私有仓库**，直接 `search_web` 或访问 `raw.githubusercontent.com` 会失败或 404。

### 正确读取方式：使用本机已登录的 `gh` CLI
1. **先确认仓库元信息与默认分支**：
   ```powershell
   $OutputEncoding = [Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false); chcp 65001 > $null
   gh repo view Foreverwonder/<private-article-archive> --json name,description,defaultBranchRef,isPrivate
   ```
2. **用独立 Python 脚本调用 `gh api` 批量拉取目录与代表性草稿**（避免 PowerShell 单行 `python -c` 引号转义报错）：
   ```python
   import base64, json, subprocess

   def fetch_repo_file(repo: str, path: str) -> str:
       raw = subprocess.check_output(["gh", "api", f"repos/{repo}/contents/{path}"])
       data = json.loads(raw.decode("utf-8"))
       return base64.b64decode(data["content"]).decode("utf-8", errors="replace")
   ```
3. **写前风格校准标准动作（两边都校准：成稿 + 原稿）**：
   - 先读 `README.md`、`总目录.md`、`案例清单.md`，识别用户的**一档/高采用率文章**与创作基因；
   - **`articles/`（成稿）读法 → 学「改完后的成稿味道」**：抽读 5～12 篇不同题材的成稿，学合作博主改完后的标题法、开头钩子、段落节奏、合规降调与收尾方式。这一路决定「发出去长什么样」，不要在成稿上找原稿的毛病。
   - **`drafts/`（原稿）读法 → 学「我自己的语感和素材厚度」**：抽读 5～12 篇对应的原稿（优先挑高采用率的），学开篇的生活化强钩子、实测中的真实口语与内心 OS、抓产品小巧思 + 贴图亲自核对验收的节奏、面向合作博主/编辑的初稿厚度与备注习惯。这一路决定「写法不丢自己的味道」。
   - 两路都读完再动笔：**表达与结构对齐成稿（articles），实测细节、口语和第一手素材对齐原稿（drafts）**；不要把原稿的粗糙直接交出去，也不要把原稿的个人语感洗成没有活人味的通稿。

### 安全与隐私底线
- 用户的飞书文档内容、个人账号截图、API Key、合作方未公开 Brief **属于私密信息，严禁提交到任何公开 GitHub 仓库**。
- 若后续将本 Skill 自身同步到 GitHub 备份，只推送通用规范、模板与脚本，绝不包含具体客户文档或真实账户凭证。

---

## 二、多轮改稿与长任务协作纪律

1. **长 Prompt 必须拆解为独立子任务**：
   - 当用户在一条消息里连续提出 5～8 段不同维度的修改意见（如事实核对 + 比喻统一 + 去 AI 味 + 补图衔接 + 术语解释），禁止混成一团大概改改；
   - 必须把每一段拆成独立清单项，逐项落位、逐项验收，并在交付回复里**按条目逐一汇报完成情况**。
2. **严格区分「只查不改」与「动手修改」**：
   - 用户说「先列给我看」「只回答这两个问题，不要改任何文档」「先出策略和看法」时，**严禁触发任何写操作**；
   - 等用户逐条拍板（如哪几个比喻要删、哪几个要留）后，再一次性按确认清单执行。
3. **发给甲方的构思简案原则**：
   - 在尚未亲手实测软件/产品前，**不要把未验证的界面按钮、功能细节写死给甲方**，免得实测出入导致返工；
   - 给甲方看的方向构思，提供**极简、口语化、无 AI 模板味**的短版本，方便作者按自己平时说话的口吻微调发出，但顺手带上一句合规定心丸（如全程模拟盘、不荐股、不构成投资建议）。
4. **Windows PowerShell 5.1 脚本与超时纪律**：
   - **长时任务不要随便杀掉，短时任务不要死等，要设置合理超时。**
   - 遇到需要解析 JSON/XML、正则扫描、批量调 `gh api` 或批量调 `lark-cli` 的任务，**把 Python 脚本写成文件放到当前会话 `scratch/` 目录后再执行**，绝不在 PowerShell 里拼长串 `python -c "..."` 导致反复踩双引号/f-string 转义语法错。
   - **写长文件/长 XML 一律分批写入**（`Overwrite=true` + 多次 `Append=true`），从根本上避免超长输出卡死。
