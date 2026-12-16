#!/usr/bin/env python3
"""
Audit a local Markdown file or a lark-cli `docs +fetch` JSON/XML file for:
- De-AI-ification metrics (em-dash, curly double quotes, prose Chinese colons,
  unordered bullet lists, "不是...而是..." patterns, AI cliché metaphors)
- Structure & readability (ordered lists count, image count, long paragraphs > 200 chars)
- Optional compliance / typo watchlist

Usage:
  python audit_de_ai.py <path-to-md-or-feishu-json-or-xml> [--extra-bad "词1,词2"]
"""

import argparse
import json
import pathlib
import re
import sys
import xml.etree.ElementTree as ET

AI_CLICHE_PATTERNS = [
    ("不是/没/不会…而是", r"(?:不是|没有|没|不会|并非)[^。！？\n]{0,45}而是"),
    ("宁可…也绝不能", r"宁可[^。！？\n]{0,30}也绝不能"),
    ("不仅…还/反而", r"不仅[^。！？\n]{0,40}(?:还|反而)"),
    ("最后一公里", r"最后一公里"),
    ("必经阀门", r"必经阀门"),
    ("肌肉记忆", r"肌肉记忆"),
    ("心脏.*一锤", r"心脏[^。！？\n]{0,12}一锤"),
    ("上保险丝", r"上保险丝"),
    ("心理预防针", r"心理预防针"),
    ("账号体检报告", r"账号体检报告"),
]

DEFAULT_COMPLIANCE_WORDS = [
    "比特币", "BTC", "ETH", "以太坊", "币圈", "孙宇晨",
    "稳赚", "必涨", "包赚", "推荐买入",
]


def count_term(text: str, term: str) -> int:
    """合规词计数：英文/缩写按词边界匹配（避免 TOGETHER 命中 ETH），中文按子串计数。"""
    if not term:
        return 0
    ascii_word = all(ch.isascii() and (ch.isalnum() or ch in "-_. ") for ch in term) and any(ch.isascii() and ch.isalnum() for ch in term)
    if ascii_word:
        pat = r"(?<![A-Za-z0-9])" + re.escape(term) + r"(?![A-Za-z0-9])"
        return len(re.findall(pat, text))
    return text.count(term)


def load_content(path: pathlib.Path):
    raw = path.read_text(encoding="utf-8-sig")
    suffix = path.suffix.lower()
    if suffix == ".json":
        data = json.loads(raw)
        doc = data.get("data", {}).get("document", {})
        content = doc.get("content", "")
        rev = doc.get("revision_id")
        is_xml = "<p" in content or "<h2" in content or "<title" in content
        return content, ("xml" if is_xml else "md"), rev
    if suffix == ".xml":
        return raw, "xml", None
    return raw, "md", None


def audit_xml(content: str, extra_bad: list[str]):
    root = ET.fromstring("<root>" + content + "</root>")
    imgs = list(root.iter("img"))
    uls = list(root.iter("ul"))
    ols = list(root.iter("ol"))

    prose_blocks = []
    pre_blocks = []
    for el in root.iter():
        text = "".join(el.itertext()).strip()
        if not text:
            continue
        if el.tag == "pre":
            pre_blocks.append(text)
        elif el.tag in ("title", "h1", "h2", "h3", "h4", "p", "li"):
            prose_blocks.append((el.tag, text))

    # Avoid double-counting <li> text if nested or counting paragraphs cleanly
    prose_text = "\n".join(t for _, t in prose_blocks)
    prose_colons = [(tag, t) for tag, t in prose_blocks if "：" in t]
    long_paras = [(tag, len(t), t[:60]) for tag, t in prose_blocks if tag == "p" and len(t) > 200]
    pre_colons = [t for t in pre_blocks if "：" in t]

    print(f"FORMAT: Feishu XML")
    print(f"IMAGES: {len(imgs)} | UL(圆点列表, 应为0): {len(uls)} | OL(数字列表, 可保留): {len(ols)}")
    print(f"PROSE_COLONS(正文中文冒号): {len(prose_colons)} | CODE_BLOCK_COLONS(代码块保留): {len(pre_colons)}")
    report_common(prose_text, prose_colons, long_paras, extra_bad)


def audit_md(content: str, extra_bad: list[str]):
    lines = content.splitlines()
    # 跳过 YAML front matter（--- ... ---），避免把元数据当正文
    if lines and lines[0].strip() == "---":
        for k in range(1, len(lines)):
            if lines[k].strip() == "---":
                lines = lines[k + 1:]
                break
    in_code = False
    prose_lines = []
    code_colons = 0
    ul_lines = []
    ol_lines = []
    imgs = re.findall(r"!\[[^\]]*\]\([^)]+\)", content)

    for idx, line in enumerate(lines, 1):
        stripped = line.strip()
        if stripped.startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            if "：" in line:
                code_colons += 1
            continue
        if stripped.startswith("|") and stripped.endswith("|"):
            continue  # Markdown 表格行不算正文/列表
        if stripped.startswith("#"):
            continue  # 标题行不计入正文句式统计
        if re.match(r"^\s*[-*•]\s+", line):
            ul_lines.append((idx, stripped[:80]))
        if re.match(r"^\s*\d+\.\s+", line):
            ol_lines.append((idx, stripped[:80]))
        if stripped and not re.match(r"^!\[[^\]]*\]\([^)]+\)$", stripped):
            prose_lines.append((f"L{idx}", stripped))

    prose_text = "\n".join(t for _, t in prose_lines)
    prose_colons = [(loc, t) for loc, t in prose_lines if "：" in t]
    long_paras = [(loc, len(t), t[:60]) for loc, t in prose_lines if not t.startswith("#") and len(t) > 200]

    print(f"FORMAT: Markdown")
    print(f"IMAGES: {len(imgs)} | UL_LINES(圆点列表行, 应为0): {len(ul_lines)} | OL_LINES(数字列表行, 可保留): {len(ol_lines)}")
    if ul_lines:
        for idx, preview in ul_lines[:10]:
            print(f"  [UL] L{idx}: {preview}")
    print(f"PROSE_COLONS(正文中文冒号): {len(prose_colons)} | CODE_BLOCK_COLONS(代码块保留): {code_colons}")
    report_common(prose_text, prose_colons, long_paras, extra_bad)


def report_common(prose_text: str, prose_colons: list, long_paras: list, extra_bad: list[str]):
    em_dash = prose_text.count("—")
    ldq = prose_text.count("“")
    rdq = prose_text.count("”")
    er_shi = prose_text.count("而是")
    print(f"EM_DASH(破折号, 应为0): {em_dash} | CURLY_QUOTES(双引号): “={ldq}, ”={rdq} | '而是': {er_shi}")

    if prose_colons:
        print("\n--- 正文中文冒号明细 ---")
        for loc, t in prose_colons[:25]:
            print(f"  [{loc}] {t[:100]}")

    print("\n--- AI味句式与高频比喻扫描 ---")
    any_cliche = False
    for label, pat in AI_CLICHE_PATTERNS:
        matches = re.findall(pat, prose_text)
        if matches:
            any_cliche = True
            print(f"  [{label}] {len(matches)} 处: {matches[:5]}")
    if not any_cliche:
        print("  (未命中常见AI味句式/生硬比喻)")

    if long_paras:
        print(f"\n--- 偏长段落(>200字, 建议考虑拆行留呼吸感): {len(long_paras)} 处 ---")
        for loc, length, preview in long_paras[:15]:
            print(f"  [{loc}] {length}字: {preview}...")

    watchlist = DEFAULT_COMPLIANCE_WORDS + [w.strip() for w in extra_bad if w.strip()]
    hits = [(w, count_term(prose_text, w)) for w in watchlist if count_term(prose_text, w) > 0]
    print("\n--- 合规与自定义词检查 ---")
    if hits:
        for w, cnt in hits:
            print(f"  [HIT] {w}: {cnt} 次")
    else:
        print("  (0 命中)")


def main():
    parser = argparse.ArgumentParser(description="WeChat article de-AI & formatting auditor")
    parser.add_argument("file", help="Path to Markdown, XML, or lark-cli fetched JSON")
    parser.add_argument("--extra-bad", default="", help="Comma-separated extra words to check")
    args = parser.parse_args()

    path = pathlib.Path(args.file)
    if not path.exists():
        print(f"ERROR: File not found: {path}", file=sys.stderr)
        sys.exit(1)

    content, mode, rev = load_content(path)
    print(f"FILE: {path}" + (f" (revision={rev})" if rev is not None else ""))
    extra = args.extra_bad.split(",") if args.extra_bad else []
    if mode == "xml":
        audit_xml(content, extra)
    else:
        audit_md(content, extra)


if __name__ == "__main__":
    main()
