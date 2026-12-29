# -*- coding: utf-8 -*-
"""
一键同步科研板块资料到 Astro 博客工程：
1. 适配并同步《师兄论文精读》静态网页库 -> public/research/thesis-library/（仅保留精读版，排除原始 PDF、阅读原文页、pdf.js 库与未脱敏纯文本）
2. 将《生物矿化强化尾矿基充填材料综述-v1.6.docx》转换为 Markdown + 提取插图 -> src/content/research/reviews/
3. 同步《小论文与实验（砷氟固化）》实验框架、实验方案与原料实测数据 -> src/content/research/experiments/
4. 生成 src/data/research-standalone.json；保留 src/content/research/insights/ 不被覆盖。
"""
import json
import os
import re
import shutil
import zipfile
from pathlib import Path

from docx import Document
from docx.oxml.table import CT_Tbl
from docx.oxml.text.paragraph import CT_P
from docx.table import Table
from docx.text.paragraph import Paragraph

ROOT = Path(__file__).resolve().parent.parent
RESEARCH_MD_OUT = ROOT / "src" / "content" / "research"
RESEARCH_PUB_OUT = ROOT / "public" / "research"
RESEARCH_ASSETS_OUT = ROOT / "public" / "research-assets"
RESEARCH_JSON = ROOT / "src" / "data" / "research-standalone.json"

TOPIC_HTML_SRC = Path(r"G:\AI-rsearch\选题建议网页版-v3\选题建议-网页版.html")
THESIS_LIB_SRC = Path(r"G:\AI-rsearch\师兄论文精读")
REVIEW_DOCX_SRC = Path(r"G:\AI-rsearch\尾矿基充填MICP综述\word版\生物矿化强化尾矿基充填材料综述-v1.6.docx")

EXP_SOURCES = [
    {
        "src": Path(r"F:\desktop\小论文与实验（砷氟固化）\小论文框架方案\小论文框架-汇报稿-v2.0.md"),
        "slug": "framework-v2-0",
        "title": "砷氟固化小论文总体框架（汇报稿 v2.0）",
        "version": "v2.0",
        "order": 1,
        "dateLabel": "2026-12",
        "tags": ["砷氟固化", "小论文框架", "EICP"],
    },
    {
        "src": Path(r"F:\desktop\小论文与实验（砷氟固化）\小论文实验一\实验一-钙投加量对豆酶固化金尾矿砷氟的影响试验方案-v2.5.md"),
        "slug": "exp1-plan-v2-5",
        "title": "实验一：钙投加量对豆酶固化金尾矿砷氟的影响试验方案（v2.5）",
        "version": "v2.5",
        "order": 2,
        "dateLabel": "2026-12",
        "tags": ["实验方案", "豆酶 EICP", "砷氟固化"],
        "print_pdf": Path(r"F:\desktop\小论文与实验（砷氟固化）\小论文实验一\实验一-打印填写版-v2.5.pdf"),
    },
    {
        "src": Path(r"F:\desktop\小论文与实验（砷氟固化）\小论文实验一\宏益金尾矿实测数据-摘录.md"),
        "slug": "tailings-data",
        "title": "宏益金尾矿实测基础数据摘录",
        "version": "实测数据",
        "order": 3,
        "dateLabel": "2026-12",
        "tags": ["金尾矿", "原料表征", "实测数据"],
    },
    {
        "src": Path(r"F:\desktop\小论文与实验（砷氟固化）\图表\流程与进度.md"),
        "slug": "workflow-progress",
        "title": "小论文研究流程、图表规划与进度追踪",
        "version": "进度表",
        "order": 4,
        "dateLabel": "2026-12",
        "tags": ["研究进度", "图表规划"],
    },
    {
        "src": Path(r"F:\desktop\小论文与实验（砷氟固化）\小论文框架方案\路线评估-生物固化价值与转碱激发对接方案.md"),
        "slug": "route-evaluation-bio-alkali",
        "title": "宏益金尾矿砷氟固化研究路线评估：生物固化价值与转碱激发对接方案",
        "version": "路线评估",
        "order": 5,
        "dateLabel": "2026-12-24",
        "tags": ["路线评估", "砷氟固化", "豆酶 EICP", "碱激发"],
    },
    {
        "src": Path(r"F:\desktop\小论文与实验（砷氟固化）\小论文实验一\采购清单.md"),
        "slug": "exp1-procurement-list",
        "title": "实验一（砷氟固化）· 试剂与材料采购清单",
        "version": "采购清单",
        "order": 6,
        "dateLabel": "2026-12-24",
        "tags": ["采购清单", "实验方案", "砷氟固化"],
    },
]

THEME_BRIDGE_CSS = """/* 博客统一视觉适配层（博丽和纸 · 昼 / 红魔夜宴 · 宵） */
:root {
  --bg: #f7f4ec !important;
  --card: #fdfbf6 !important;
  --surface: #fdfbf6 !important;
  --ink: #18191d !important;
  --ink2: #4a4d57 !important;
  --ink3: #737680 !important;
  --muted: #555861 !important;
  --faint: #737680 !important;
  --line: rgba(24, 25, 29, 0.11) !important;
  --line2: rgba(24, 25, 29, 0.2) !important;
  --brand: #c9372c !important;
  --brand2: #5e468f !important;
  --teal: #c9372c !important;
  --indigo: #5e468f !important;
  --bj-bg: #f7f4ec;
  --bj-surface: #fdfbf6;
  --bj-soft: #efeae0;
  --bj-ink: #18191d;
  --bj-muted: #555861;
  --bj-accent: #c9372c;
  --bj-border: rgba(24, 25, 29, 0.12);
}

html[data-theme='dark'] {
  --bg: #0d0f14 !important;
  --card: #141720 !important;
  --surface: #141720 !important;
  --ink: #eae6dc !important;
  --ink2: #b4b8c4 !important;
  --ink3: #838896 !important;
  --muted: #a6aab6 !important;
  --faint: #7e8391 !important;
  --line: rgba(234, 230, 220, 0.11) !important;
  --line2: rgba(234, 230, 220, 0.22) !important;
  --brand: #e84a3c !important;
  --brand2: #9d84d6 !important;
  --teal: #e84a3c !important;
  --indigo: #9d84d6 !important;
  --bj-bg: #0d0f14;
  --bj-surface: #141720;
  --bj-soft: #1b1f2b;
  --bj-ink: #eae6dc;
  --bj-muted: #a6aab6;
  --bj-accent: #e84a3c;
  --bj-border: rgba(234, 230, 220, 0.12);
}

body {
  font-family: 'Plus Jakarta Sans', 'Noto Sans SC', 'PingFang SC', 'Microsoft YaHei', sans-serif !important;
  background: var(--bj-bg) !important;
  color: var(--bj-ink) !important;
}

h1, h2 {
  font-family: 'Noto Serif SC', 'Songti SC', Georgia, serif !important;
}

html[data-theme='dark'] .top,
html[data-theme='dark'] .topbar,
html[data-theme='dark'] nav.toc {
  background: rgba(13, 15, 20, 0.88) !important;
  border-color: var(--bj-border) !important;
}

html[data-theme='dark'] .card,
html[data-theme='dark'] .kpi,
html[data-theme='dark'] .pit,
html[data-theme='dark'] .ask,
html[data-theme='dark'] .qlist div,
html[data-theme='dark'] .note,
html[data-theme='dark'] .paper,
html[data-theme='dark'] .mod,
html[data-theme='dark'] .spec,
html[data-theme='dark'] .quote,
html[data-theme='dark'] .figbox,
html[data-theme='dark'] .meta span,
html[data-theme='dark'] th {
  background: var(--bj-surface) !important;
  border-color: var(--bj-border) !important;
  color: var(--bj-ink) !important;
}

html[data-theme='dark'] svg {
  background: #181c27 !important;
}

html[data-theme='dark'] tbody tr:hover {
  background: var(--bj-soft) !important;
}

header.hero {
  background: linear-gradient(135deg, #251a1c 0%, #3a1f23 55%, #1e1d28 100%) !important;
}

.bj-research-bar {
  position: sticky;
  top: 0;
  z-index: 9999;
  padding: 9px 20px;
  padding-top: calc(9px + env(safe-area-inset-top, 0px));
  background: var(--bj-surface);
  border-bottom: 1px solid var(--bj-border);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  font-family: 'Plus Jakarta Sans', 'Noto Sans SC', 'Microsoft YaHei', sans-serif;
  font-size: 13.5px;
}

.bj-research-bar-left {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
}

.bj-research-bar a {
  color: var(--bj-ink) !important;
  text-decoration: none !important;
  font-weight: 700;
  display: inline-flex;
  align-items: center;
  gap: 6px;
}

.bj-research-bar a:hover {
  color: var(--bj-accent) !important;
}

.bj-research-crumb {
  color: var(--bj-muted);
  font-size: 12.5px;
}

.bj-research-actions {
  display: flex;
  align-items: center;
  gap: 8px;
}

.bj-bar-btn {
  border: 1px solid var(--bj-border);
  background: var(--bj-soft);
  color: var(--bj-ink);
  border-radius: 6px;
  padding: 4px 10px;
  font-size: 12.5px;
  font-weight: 600;
  cursor: pointer;
}

.bj-bar-btn:hover {
  border-color: var(--bj-accent);
  color: var(--bj-accent);
}

/* 避免与原网页自身 sticky topbar 重叠 */
.top {
  top: 46px !important;
}

@media print {
  .bj-research-bar {
    display: none !important;
  }
}
"""


def _load_sanitize_rules():
    """从本地未追踪配置 scripts/.sanitize.local.json 或环境变量读取脱敏词表。"""
    replacements = {}
    remove_ids = []
    cfg_path = Path(__file__).resolve().parent / ".sanitize.local.json"
    if cfg_path.exists():
        data = json.loads(cfg_path.read_text(encoding="utf-8"))
        replacements.update(data.get("replacements", {}))
        remove_ids.extend(data.get("remove_ids", []))
    env_rep = os.environ.get("BAIJIU_SANITIZE_REPLACEMENTS", "").strip()
    if env_rep:
        replacements.update(json.loads(env_rep))
    env_ids = os.environ.get("BAIJIU_SANITIZE_IDS", "").strip()
    if env_ids:
        remove_ids.extend(x.strip() for x in env_ids.split(",") if x.strip())
    return replacements, list(dict.fromkeys(remove_ids))


def sanitize_text(text: str) -> str:
    replacements, remove_ids = _load_sanitize_rules()
    for src, dst in replacements.items():
        text = text.replace(src, dst)
    for sid in remove_ids:
        text = text.replace(sid, "")
    text = re.sub(r"（Tel:\s*1\d{10}\s*/\s*[^）)]+）", "", text)
    text = re.sub(r"Tel[:：]\s*1\d{10}\s*[|｜/]*\s*", "", text)
    text = re.sub(r"Email[:：]\s*[A-Za-z0-9_.+-]+@[A-Za-z0-9-]+\.[A-Za-z0-9-.]+", "", text)
    text = re.sub(r"(?<!\d)(1[3-9]\d{9})(?!\d)", "[已脱敏]", text)
    text = re.sub(
        r"[A-Za-z0-9_.+-]+@(?:126|163|qq|gmail|foxmail|fzu\.edu)\.[A-Za-z0-9-.]+",
        "[已脱敏]",
        text,
    )
    return text


def normalize_inline_math(text: str) -> str:
    out_lines = []
    in_code = False
    for line in text.splitlines():
        if line.strip().startswith("```"):
            in_code = not in_code
            out_lines.append(line)
            continue
        if in_code:
            out_lines.append(line)
            continue
        if "$$" not in line and line.count("$") >= 2 and line.count("$") % 2 == 0:
            line = re.sub(r"\$([^$\n]+?)\$", lambda m: "$" + m.group(1).strip() + "$", line)
        out_lines.append(line)
    return "\n".join(out_lines)


def yaml_escape(val: str) -> str:
    return json.dumps(val, ensure_ascii=False)


def inject_research_shell(html_text: str, rel_depth_to_root: int, crumb_label: str, back_sub_href: str = "", back_sub_label: str = "") -> str:
    prefix = "../" * rel_depth_to_root
    bridge_href = f"{prefix}research/blog-theme-bridge.css"
    research_home = f"{prefix}research/"

    head_inject = f"""
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Noto+Serif+SC:wght@500;700&family=Plus+Jakarta+Sans:wght@500;600;700&display=swap" rel="stylesheet" />
<link rel="stylesheet" href="{bridge_href}" />
<script>
(() => {{
  try {{
    const s = localStorage.getItem('baijiu-theme');
    const d = window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches;
    document.documentElement.setAttribute('data-theme', s === 'dark' || s === 'light' ? s : (d ? 'dark' : 'light'));
  }} catch {{}}
}})();
</script>
"""
    sub_link = f'<span class="bj-research-crumb">/</span><a href="{back_sub_href}">{back_sub_label}</a>' if back_sub_href else ""
    body_bar = f"""
<!-- injected by sync-research.py -->
<div class="bj-research-bar" data-pagefind-ignore>
  <div class="bj-research-bar-left">
    <a href="{research_home}">← 返回科研板块</a>
    {sub_link}
    <span class="bj-research-crumb">/ {crumb_label}</span>
  </div>
  <div class="bj-research-actions">
    <button type="button" class="bj-bar-btn" onclick="(() => {{ const c=document.documentElement.getAttribute('data-theme')==='dark'?'dark':'light'; const n=c==='dark'?'light':'dark'; document.documentElement.setAttribute('data-theme', n); try{{localStorage.setItem('baijiu-theme', n)}}catch{{}} }})()">昼/宵</button>
    <button type="button" class="bj-bar-btn" onclick="window.print()">打印</button>
  </div>
</div>
"""

    if "</head>" in html_text:
        html_text = html_text.replace("</head>", head_inject + "\n</head>", 1)
    html_text = re.sub(r"(<body[^>]*>)", r"\1\n" + body_bar, html_text, count=1)

    if "data-pagefind-body" not in html_text:
        if re.search(r"<main\b", html_text):
            html_text = re.sub(r"<main\b([^>]*)>", r"<main data-pagefind-body\1>", html_text, count=1)
        elif re.search(r'<div\s+class="wrap"', html_text):
            html_text = re.sub(r'<div\s+class="wrap"', '<div class="wrap" data-pagefind-body', html_text, count=1)
    return html_text


def convert_docx_to_markdown(docx_path: Path, asset_dir: Path, url_prefix: str) -> tuple[str, str]:
    """将 docx 按原始文档顺序（段落、表格、内嵌图片）转换为 Markdown。"""
    asset_dir.mkdir(parents=True, exist_ok=True)
    doc = Document(str(docx_path))

    # 提取 rId -> media 文件名映射
    rid_to_file = {}
    for rel in doc.part.rels.values():
        if "image" in rel.reltype:
            target = rel.target_ref  # e.g. media/image1.png
            fname = Path(target).name
            rid_to_file[rel.rId] = fname

    with zipfile.ZipFile(docx_path, "r") as zf:
        for name in zf.namelist():
            if name.startswith("word/media/") and not name.endswith("/"):
                fname = Path(name).name
                (asset_dir / fname).write_bytes(zf.read(name))

    def iter_block_items(parent):
        parent_elm = parent.element.body
        for child in parent_elm.iterchildren():
            if isinstance(child, CT_P):
                yield Paragraph(child, parent)
            elif isinstance(child, CT_Tbl):
                yield Table(child, parent)

    md_lines = []
    doc_title = "生物矿化强化尾矿基充填材料综述（v1.6）"
    first_para_seen = False

    for block in iter_block_items(doc):
        if isinstance(block, Paragraph):
            style_name = (block.style.name if block.style else "").lower()
            text = block.text.strip()

            # 检查段落内图片 blip r:embed
            embeds = block._element.xpath(".//*[local-name()='blip']/@*[local-name()='embed']")
            for rid in embeds:
                if rid in rid_to_file:
                    fname = rid_to_file[rid]
                    md_lines.append(f"\n![综述插图]({url_prefix}/{fname})\n")

            if not text:
                continue

            if not first_para_seen and ("title" in style_name or "heading 1" in style_name or len(text) < 40):
                doc_title = text
                first_para_seen = True
                continue
            first_para_seen = True

            if "heading 1" in style_name or re.match(r"^[一二三四五六七八九十]+、", text) or re.match(r"^\d+\s+[^\d]", text):
                md_lines.append(f"\n## {text}\n")
            elif "heading 2" in style_name or re.match(r"^\d+\.\d+\s+", text):
                md_lines.append(f"\n### {text}\n")
            elif "heading 3" in style_name or re.match(r"^\d+\.\d+\.\d+\s+", text):
                md_lines.append(f"\n#### {text}\n")
            elif "list" in style_name:
                md_lines.append(f"- {text}")
            else:
                md_lines.append(f"\n{text}\n")

        elif isinstance(block, Table):
            rows = []
            for row in block.rows:
                cells = [re.sub(r"\s+", " ", c.text.strip()).replace("|", "\\|") for c in row.cells]
                rows.append(cells)
            if not rows:
                continue
            col_n = max(len(r) for r in rows)
            norm_rows = [r + [""] * (col_n - len(r)) for r in rows]
            md_lines.append("")
            md_lines.append("| " + " | ".join(norm_rows[0]) + " |")
            md_lines.append("| " + " | ".join(["---"] * col_n) + " |")
            for r in norm_rows[1:]:
                md_lines.append("| " + " | ".join(r) + " |")
            md_lines.append("")

    body = "\n".join(md_lines)
    body = re.sub(r"\n{3,}", "\n\n", body).strip()
    return doc_title, body


def extract_summary(body: str) -> str:
    for ln in body.splitlines():
        ln = ln.strip()
        if ln and not ln.startswith(("#", ">", "---", "|", "!", "```")):
            s = re.sub(r"\*\*|\*|`", "", ln)
            return s[:130] + ("…" if len(s) > 130 else "")
    return ""


def main():
    # 清理目标（保留 insights 目录）
    for sub in ("reviews", "experiments"):
        d = RESEARCH_MD_OUT / sub
        if d.exists():
            shutil.rmtree(d)
        d.mkdir(parents=True, exist_ok=True)
    (RESEARCH_MD_OUT / "insights").mkdir(parents=True, exist_ok=True)

    if RESEARCH_PUB_OUT.exists():
        shutil.rmtree(RESEARCH_PUB_OUT)
    RESEARCH_PUB_OUT.mkdir(parents=True, exist_ok=True)

    if RESEARCH_ASSETS_OUT.exists():
        shutil.rmtree(RESEARCH_ASSETS_OUT)
    RESEARCH_ASSETS_OUT.mkdir(parents=True, exist_ok=True)

    # 写入主题桥接 CSS
    (RESEARCH_PUB_OUT / "blog-theme-bridge.css").write_text(THEME_BRIDGE_CSS, encoding="utf-8")

    standalone_items = []

    # 1. 师兄论文精读整个静态网页库（仅保留精读版，排除 topic-advice 及阅读原文相关文件）
    if THESIS_LIB_SRC.exists():
        dst_lib = RESEARCH_PUB_OUT / "thesis-library"
        dst_lib.mkdir(parents=True, exist_ok=True)
        html_count = 0
        for root_dir, dirs, files in os.walk(THESIS_LIB_SRC):
            rel_dir = Path(root_dir).relative_to(THESIS_LIB_SRC)
            # 排除大体积原始 PDF 目录与 pdf.js 原文阅读器依赖
            dirs[:] = [d for d in dirs if d not in ("师兄原文", "lib")]
            target_dir = dst_lib / rel_dir
            target_dir.mkdir(parents=True, exist_ok=True)

            for fname in files:
                src_f = Path(root_dir) / fname
                # 排除未脱敏论文全文 txt、大 PDF 及原文阅读入口
                if fname.endswith(".pdf") or fname.endswith("-论文全文提取.txt") or fname in ("原文.html", "reader.html"):
                    continue
                dst_f = target_dir / fname
                if fname.endswith(".html"):
                    raw = src_f.read_text(encoding="utf-8-sig", errors="replace")
                    raw = sanitize_text(raw)
                    # 移除精读页内指向原文阅读器的链接与按钮
                    raw = re.sub(r'<a\b[^>]*href="[^"]*(?:reader\.html|原文\.html)[^"]*"[^>]*>.*?</a>', '', raw, flags=re.S)
                    depth = 2 + (0 if str(rel_dir) == "." else len(rel_dir.parts))
                    back_sub_href = "" if (str(rel_dir) == "." and fname == "index.html") else (
                        "./index.html" if str(rel_dir) == "." else "../index.html"
                    )
                    back_sub_label = "师兄论文精读库" if back_sub_href else ""
                    label = src_f.stem if src_f.stem != "index" else (rel_dir.name if str(rel_dir) != "." else "师兄论文精读库")
                    html_out = inject_research_shell(raw, rel_depth_to_root=depth, crumb_label=label, back_sub_href=back_sub_href, back_sub_label=back_sub_label)
                    dst_f.write_text(html_out, encoding="utf-8")
                    html_count += 1
                else:
                    shutil.copy2(src_f, dst_f)

        print(f"[THESIS-LIB] 已同步师兄论文精读库（{html_count} 个适配 HTML + 原图与静态资源）")

        standalone_items.extend([
            {
                "category": "师兄论文精读",
                "categorySlug": "thesis-library",
                "title": "师兄论文精读库 · 总览入口（4 篇学位论文 + 184 张原图）",
                "version": "网页库主页",
                "order": 1,
                "summary": "赖汉江课题组 4 篇硕士学位论文精读总索引：原文与解读分栏标注，包含原图解析、脉络经验、选题框架与实验专题。",
                "urlPath": "research/thesis-library/index.html",
                "format": "专题网页库",
            },
            {
                "category": "师兄论文精读",
                "categorySlug": "thesis-library",
                "title": "01 · 刘润明（2024）粒径效应精读",
                "version": "2024 硕士论文",
                "order": 2,
                "summary": "研究粒径级配对生物矿化固化效果与孔隙分布的影响机理及关键试验数据图解。",
                "urlPath": "research/thesis-library/01-刘润明-粒径效应-2024/index.html",
                "format": "精读网页",
            },
            {
                "category": "师兄论文精读",
                "categorySlug": "thesis-library",
                "title": "02 · 裴嘉龙（2025）铅锌尾矿固化精读",
                "version": "2025 硕士论文",
                "order": 3,
                "summary": "铅锌尾矿生物矿化固化力学特性、重金属固定机理与微观表征系统精读。",
                "urlPath": "research/thesis-library/02-裴嘉龙-铅锌尾矿-2025/index.html",
                "format": "精读网页",
            },
            {
                "category": "师兄论文精读",
                "categorySlug": "thesis-library",
                "title": "03 · 丁兴之（2026）残积土抗崩解精读",
                "version": "2026 硕士论文",
                "order": 4,
                "summary": "生物矿化改良花岗岩残积土抗崩解性能与水稳定机制精读解析。",
                "urlPath": "research/thesis-library/03-丁兴之-残积土抗崩解-2026/index.html",
                "format": "精读网页",
            },
            {
                "category": "师兄论文精读",
                "categorySlug": "thesis-library",
                "title": "04 · 陈奕伟（2025）低 pH 注浆精读",
                "version": "2025 硕士论文",
                "order": 5,
                "summary": "低 pH 一步法注浆改善生物矿化均匀性与渗透扩散深度的试验精读。",
                "urlPath": "research/thesis-library/04-陈奕伟-低pH注浆-2025/index.html",
                "format": "精读网页",
            },
            {
                "category": "师兄论文精读",
                "categorySlug": "thesis-library",
                "title": "课题组脉络经验 & 实验复现专题",
                "version": "综合专题",
                "order": 6,
                "summary": "串联四届师兄的试验门槛、配方演进、踩坑经验与复现步骤清单。",
                "urlPath": "research/thesis-library/脉络经验.html",
                "format": "专题网页",
            },
        ])

    # 3. 综述 docx -> Markdown
    if REVIEW_DOCX_SRC.exists():
        img_dir = RESEARCH_ASSETS_OUT / "micp-review"
        doc_title, body = convert_docx_to_markdown(REVIEW_DOCX_SRC, img_dir, "/research-assets/micp-review")
        body = sanitize_text(body)
        body = normalize_inline_math(body)
        summary = extract_summary(body)
        fm = "\n".join([
            "---",
            f"title: {yaml_escape(doc_title + '（v1.6）' if 'v1.6' not in doc_title else doc_title)}",
            f"category: {yaml_escape('文献综述')}",
            f"categorySlug: {yaml_escape('reviews')}",
            "order: 1",
            f"dateLabel: {yaml_escape('2026-12')}",
            f"version: {yaml_escape('v1.6')}",
            f"summary: {yaml_escape(summary)}",
            f"tags: {json.dumps(['MICP', '尾矿充填', '文献综述'], ensure_ascii=False)}",
            "---",
            "",
        ])
        out_md = RESEARCH_MD_OUT / "reviews" / "micp-tailings-review-v1-6.md"
        out_md.write_text(fm + body + "\n", encoding="utf-8")
        print(f"[DOCX] {REVIEW_DOCX_SRC.name} -> {out_md.relative_to(ROOT)}")

    # 4. 砷氟固化实验方案与框架
    for exp in EXP_SOURCES:
        src: Path = exp["src"]
        if not src.exists():
            print(f"[SKIP] 实验文件不存在: {src}")
            continue
        raw = src.read_text(encoding="utf-8-sig", errors="replace")
        raw = sanitize_text(raw)
        lines = raw.splitlines()
        body = "\n".join(lines[1:]).lstrip() if (lines and lines[0].startswith("# ")) else raw
        body = normalize_inline_math(body)
        summary = extract_summary(body)
        pdf_line = ""
        pdf_src = exp.get("print_pdf")
        if pdf_src:
            pdf_src = Path(pdf_src)
            if pdf_src.exists():
                pdf_dir = RESEARCH_PUB_OUT / "experiments"
                pdf_dir.mkdir(parents=True, exist_ok=True)
                pdf_name = f"{exp['slug']}.pdf"
                shutil.copy2(pdf_src, pdf_dir / pdf_name)
                pdf_line = f"printPdf: {yaml_escape('research/experiments/' + pdf_name)}"
                print(f"[PDF] {pdf_src.name} -> {(pdf_dir / pdf_name).relative_to(ROOT)}")
            else:
                print(f"[SKIP] 打印版 PDF 不存在: {pdf_src}")
        fm = "\n".join([
            "---",
            f"title: {yaml_escape(exp['title'])}",
            f"category: {yaml_escape('实验方案与框架')}",
            f"categorySlug: {yaml_escape('experiments')}",
            f"order: {exp['order']}",
            f"dateLabel: {yaml_escape(exp['dateLabel'])}",
            f"version: {yaml_escape(exp['version'])}",
            f"summary: {yaml_escape(summary)}",
            f"tags: {json.dumps(exp['tags'], ensure_ascii=False)}",
            *([pdf_line] if pdf_line else []),
            "---",
            "",
        ])
        out_md = RESEARCH_MD_OUT / "experiments" / f"{exp['slug']}.md"
        out_md.write_text(fm + body.rstrip() + "\n", encoding="utf-8")
        print(f"[EXP] {src.name} -> {out_md.relative_to(ROOT)}")

    RESEARCH_JSON.write_text(json.dumps(standalone_items, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"\n科研板块同步完成！独立网页入口 {len(standalone_items)} 项。")


if __name__ == "__main__":
    main()
