# -*- coding: utf-8 -*-
"""
一键同步五门课程笔记到 Astro 博客工程：
1. 读取源目录中的 Markdown 笔记与独立 HTML 讲义；
2. 自动脱敏（去除手机号、私人邮箱、学号，将真实姓名替换为「白玖」）；
3. 搬运配图到 public/note-assets/ 并改写图片路径；
4. 向独立 HTML 注入返回笔记库导航条与 Pagefind 索引标记；
5. 生成 src/content/notes/<course>/*.md 与 src/data/standalone.json。
"""
import json
import os
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NOTES_OUT = ROOT / "src" / "content" / "notes"
TRANSCRIPTS_OUT = ROOT / "src" / "content" / "transcripts"
ASSETS_OUT = ROOT / "public" / "note-assets"
STANDALONE_OUT = ROOT / "public" / "standalone"
STANDALONE_JSON = ROOT / "src" / "data" / "standalone.json"

SOURCES = [
    {
        "course": "弹塑性力学",
        "courseSlug": "elastoplasticity",
        "defaultTeacher": "张婷",
        "tags": ["弹塑性力学", "专业课笔记"],
        "md_dirs": [],
        "transcript_dirs": [Path(r"g:\ai-study\弹塑性力学\原稿")],
        "asset_dirs": [],
        "html_dir": Path(r"g:\ai-study\弹塑性力学\笔记"),
        "standalone": [
            {
                "src": Path(r"g:\ai-study\弹塑性力学\笔记\弹塑性力学-7关授课目录全景图鉴.html"),
                "slug": "seven-gates-map",
                "lesson": "全景图鉴",
                "lessonOrder": 0,
                "dateLabel": "总览",
                "title": "弹塑性力学 · 7 关授课目录全景图鉴（零基础版）",
                "summary": "按 7 关递进串联全课程：绪论与基本概念、三大基本方程、平面问题求解、岩土与屈服条件、加载条件与流动法则、本构与硬化准则、Abaqus 数值建模，附交互演示与符号速查表。",
                "mode": "article",
            },
            {
                "src": Path(r"g:\ai-study\弹塑性力学\笔记\C1-弹塑性力学绪论与基本概念-12.9.html"),
                "slug": "c1-intro",
                "lesson": "第 1 次课 (C1)",
                "lessonOrder": 1,
                "dateLabel": "12-09",
                "title": "弹塑性力学绪论与基本概念（含 9 张 SVG 图示）",
                "summary": "绪论、弹塑性本构区别、9 个应力分量与正负规定、斜截面应力与主应力、莫尔-库伦极限平衡、岩土材料 9 大特性与 4 条基本假设。",
                "mode": "article",
            },
            {
                "src": Path(r"g:\ai-study\弹塑性力学\笔记\C2-三大基本方程与广义胡克定律-12.11.html"),
                "slug": "c2-equations",
                "lesson": "第 2 次课 (C2)",
                "lessonOrder": 2,
                "dateLabel": "12-11",
                "title": "三大基本方程与广义胡克定律（含 7 张 SVG 图示）",
                "summary": "课前C1要点回顾、弹性力学五大基本假定、几何方程与刚体位移、斜方向应变与45°应变花、平衡微分方程与剪应力互等、广义胡克定律。",
                "mode": "article",
            },
            {
                "src": Path(r"g:\ai-study\弹塑性力学\笔记\C3-两类平面问题、边界条件与按位移求解.html"),
                "slug": "c3-plane-problems",
                "lesson": "第 3 次课 (C3)",
                "lessonOrder": 3,
                "dateLabel": "12-16",
                "title": "两类平面问题、边界条件与按位移求解",
                "summary": "平面应力与平面应变问题、物理方程与弹性常数转换、三类边界条件与例题、圣维南原理与按位移求解（位移法）。",
                "mode": "article",
            },
        ],
    },
    {
        "course": "数值分析",
        "courseSlug": "numerical-analysis",
        "defaultTeacher": "洪倩颖",
        "tags": ["数值分析", "数学推导"],
        "md_dirs": [Path(r"F:\desktop\专门放文件夹\学习资料（研究生）\数值分析\笔记\课程笔记_md")],
        "transcript_dirs": [Path(r"F:\desktop\专门放文件夹\学习资料（研究生）\数值分析\原稿")],
        "asset_dirs": [Path(r"F:\desktop\专门放文件夹\学习资料（研究生）\数值分析\笔记\assets")],
        "standalone": [
            {
                "src": Path(r"F:\desktop\专门放文件夹\学习资料（研究生）\数值分析\通关指南\numerical-analysis-9gates.html"),
                "slug": "nine-gates-map",
                "lesson": "全景图鉴",
                "lessonOrder": 0,
                "dateLabel": "总览",
                "title": "数值分析 · 9 关课程全景通关指南（零基础图解版）",
                "summary": "高中生也能听懂的零基础版：含全书概念逻辑思维导图、可拖拽搜索的浮窗符号速查表，以及 9 个精确裁剪的交互实验台，按原课程 9 章 1:1 串联全书核心直觉。",
                "mode": "article",
                "copy_pdfs": {
                    "src": Path(r"F:\desktop\专门放文件夹\学习资料（研究生）\数值分析\七天复习冲刺"),
                    "dest": "seven-day-sprint",
                },
                "pdf_links": [
                    ("📄 七天冲刺 · 题目与知识点册 PDF（12.29新版）", "seven-day-sprint/数值分析-七天冲刺-题目与知识点册.pdf"),
                    ("📝 答案与配套精讲册 PDF（12.29新版）", "seven-day-sprint/数值分析-七天冲刺-答案与配套精讲册.pdf"),
                ],
            },
            {
                "src": Path(r"F:\desktop\专门放文件夹\学习资料（研究生）\数值分析\知识一览\数值分析-知识大赏.html"),
                "slug": "knowledge-showcase",
                "lesson": "知识大赏",
                "lessonOrder": 90,
                "dateLabel": "总览",
                "title": "数值分析 · 知识大赏（交互式幻灯片）",
                "summary": "1280×720 交互式幻灯片讲义，串联误差理论、插值逼近与核心公式直观图景。",
                "mode": "slides",
            }
        ],
    },
    {
        "course": "地质灾害与防治",
        "courseSlug": "geohazards",
        "defaultTeacher": "张健智",
        "tags": ["地质灾害", "岩爆预测", "科研方法论"],
        "md_dirs": [Path(r"g:\ai-study\地质灾害与防治\笔记")],
        "transcript_dirs": [Path(r"g:\ai-study\地质灾害与防治\原稿")],
        "asset_dirs": [],
        "standalone": [],
    },
    {
        "course": "采矿前沿",
        "courseSlug": "mining-frontier",
        "defaultTeacher": "胡建华 / 喻智 等",
        "tags": ["采矿前沿", "智能采矿"],
        "md_dirs": [Path(r"G:\workai\采矿前沿\笔记")],
        "transcript_dirs": [Path(r"G:\workai\采矿前沿\原稿")],
        "asset_dirs": [],
        "standalone": [],
    },
    {
        "course": "新中特",
        "courseSlug": "xinzhongte",
        "defaultTeacher": "思政专题",
        "tags": ["新中特", "专题笔记"],
        "md_dirs": [Path(r"G:\workai\新中特\笔记")],
        "transcript_dirs": [Path(r"G:\workai\新中特\原稿")],
        "asset_dirs": [],
        "standalone": [],
    },
]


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
    """去除真实姓名、学号、手机号、邮箱等隐私信息。"""
    replacements, remove_ids = _load_sanitize_rules()
    for src, dst in replacements.items():
        text = text.replace(src, dst)
    for sid in remove_ids:
        text = text.replace(sid, "")

    # 弹塑性力学 HTML 教师联系方式片段清理
    text = re.sub(r"（Tel:\s*1\d{10}\s*/\s*[^）)]+）", "", text)
    text = re.sub(r"Tel[:：]\s*1\d{10}\s*[|｜/]*\s*", "", text)
    text = re.sub(r"Email[:：]\s*[A-Za-z0-9_.+-]+@[A-Za-z0-9-]+\.[A-Za-z0-9-.]+", "", text)

    # 通用手机号 & 常见邮箱兜底清理（不影响版本号如 @0.16.11）
    text = re.sub(r"(?<!\d)(1[3-9]\d{9})(?!\d)", "[已脱敏]", text)
    text = re.sub(
        r"[A-Za-z0-9_.+-]+@(?:126|163|qq|gmail|foxmail|fzu\.edu)\.[A-Za-z0-9-.]+",
        "[已脱敏]",
        text,
    )
    return text


def parse_lesson_meta(filename: str):
    m = re.match(r"^C(\d+)[-_](.+?)(?:-(\d+\.\d+))?\.md$", filename, re.I)
    if m:
        num = int(m.group(1))
        topic = m.group(2)
        date_str = m.group(3) or ""
        return f"C{num}", num, topic, date_str
    return Path(filename).stem, 99, Path(filename).stem, ""


def extract_teacher(text: str, default_teacher: str) -> str:
    m = re.search(r"授课(?:教师)?[：:]\s*([^\s｜|，,\n（）()]+)", text)
    if m:
        t = m.group(1).strip()
        if t and t != "任课老师":
            return t
    m2 = re.search(r"([^\s，,]+老师)主讲", text)
    if m2:
        return m2.group(1).replace("老师", "")
    return default_teacher


def extract_summary(body: str) -> str:
    m = re.search(r"##\s*一、课堂概要\s*\n+([^\n#].+)", body)
    if m:
        s = re.sub(r"\*\*|\*|`|\[([^\]]+)\]\([^)]+\)", r"\1", m.group(1)).strip()
        s = re.sub(r"\s+", " ", s)
        return s[:130] + ("…" if len(s) > 130 else "")
    for ln in body.splitlines():
        ln = ln.strip()
        if ln and not ln.startswith(("#", ">", "---", "|", "!")):
            # 跳过纯时间戳行（如 [00:02] / **[00:02]**）与分隔线，摘要取正文首段
            s = re.sub(r"\*\*|\*|`", "", ln).strip()
            if re.fullmatch(r"\[\d{1,2}:\d{2}(?::\d{2})?\]", s) or re.fullmatch(r"[-*_]{3,}", s):
                continue
            # 摘要为纯文本列表：去掉 LaTeX 定界符与命令，保留可读符号
            s = re.sub(r"\$([^$\n]+)\$", lambda m: re.sub(r"\\[a-zA-Z]+|[{}^_\\]", "", m.group(1)) or "", s)
            s = re.sub(r"\$\$?", "", s)
            return s[:130] + ("…" if len(s) > 130 else "")
    return ""


def normalize_inline_math(text: str) -> str:
    """
    remark-math v6 不允许行内 $...$ 内侧紧贴空格（例如 `$ x $` 不会被解析为数学公式）。
    逐行安全清理非代码块内的行内 $...$ 首尾多余空格，并把单行独立公式块外补齐空行。
    """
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

        # 跳过包含 $$ 的行，避免误伤块级公式
        if "$$" not in line and line.count("$") >= 2 and line.count("$") % 2 == 0:
            line = re.sub(
                r"\$([^$\n]+?)\$",
                lambda m: "$" + m.group(1).strip() + "$",
                line,
            )
        out_lines.append(line)
    return "\n".join(out_lines)


def copy_note_images(body: str, src_dir: Path, extra_dirs: list[Path], course_slug: str) -> str:
    search_dirs = [src_dir, src_dir / "assets", *extra_dirs]
    target_dir = ASSETS_OUT / course_slug

    def repl(match):
        alt = match.group(1)
        raw_path = match.group(2).strip()
        if raw_path.startswith(("http://", "https://", "/")):
            return match.group(0)
        rel = Path(raw_path)
        found = None
        for d in search_dirs:
            cand = d / rel
            if cand.exists() and cand.is_file():
                found = cand
                break
            cand2 = d / rel.name
            if cand2.exists() and cand2.is_file():
                found = cand2
                break
        if found:
            target_dir.mkdir(parents=True, exist_ok=True)
            dst = target_dir / found.name
            shutil.copy2(found, dst)
            return f"![{alt}](/note-assets/{course_slug}/{found.name})"
        print(f"  [WARN] 未找到图片: {raw_path} (from {src_dir})")
        return match.group(0)

    return re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", repl, body)


def yaml_escape(val: str) -> str:
    return json.dumps(val, ensure_ascii=False)


def inject_standalone_nav(html_text: str, mode: str, extra_links=None) -> str:
    if mode == "slides":
        bar = """
<!-- injected by sync-notes.py -->
<div id="baijiu-nav-pill" data-pagefind-ignore style="position:fixed;top:14px;left:16px;z-index:99999;display:flex;gap:8px;align-items:center;font-family:'PingFang SC','Microsoft YaHei',sans-serif;">
  <a href="../../notes/" style="display:inline-flex;align-items:center;gap:6px;padding:6px 13px;border-radius:999px;background:rgba(22,50,92,0.86);color:#fff;text-decoration:none;font-size:13px;font-weight:600;backdrop-filter:blur(8px);box-shadow:0 4px 14px rgba(0,0,0,0.22);">← 返回白玖笔记库</a>
</div>
"""
        html_text = re.sub(r"(<div\s+id=[\"']stage[\"'][^>]*>)", r"\1\n", html_text, count=1)
        html_text = re.sub(r"(<body[^>]*>)", r"\1\n" + bar, html_text, count=1)
        # 标记幻灯片内容供 Pagefind 收录
        html_text = re.sub(r"<div\s+id=[\"']stage[\"']", '<div id="stage" data-pagefind-body', html_text, count=1)
        return html_text

    # 正常滚动文章页（如弹塑性力学 C1/C2/C3+）
    bar = """
<!-- injected by sync-notes.py -->
<style>
  html { scroll-padding-top: 104px; }
  body > .baijiu-top-bar ~ header.sticky { top: 47px !important; }
  .baijiu-top-bar {
    position: sticky;
    top: 0;
    z-index: 9999;
    background: rgba(255, 255, 255, 0.94);
    backdrop-filter: blur(10px);
    border-bottom: 1px solid #e2e8f0;
    padding: 10px 24px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-family: "PingFang SC", "Microsoft YaHei", sans-serif;
  }
  .baijiu-top-bar a {
    color: #16325c;
    text-decoration: none;
    font-size: 14px;
    font-weight: 700;
  }
  .baijiu-top-bar a:hover { color: #0f766e; }
  .baijiu-print-btn {
    border: 1px solid #cbd5e1;
    background: #fff;
    color: #1e293b;
    border-radius: 8px;
    padding: 5px 12px;
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
  }
  .baijiu-print-btn:hover { border-color: #16325c; color: #16325c; }
  .baijiu-top-bar a.baijiu-print-btn { font-size: 13px; font-weight: 600; color: #1e293b; text-decoration: none; display: inline-flex; align-items: center; gap: 4px; }
  .baijiu-top-bar a.baijiu-print-btn:hover { color: #16325c; }
  @media print { .baijiu-top-bar { display: none !important; } }
</style>
<div class="baijiu-top-bar" data-pagefind-ignore>
  <a href="../../notes/">← 返回白玖课程笔记库</a>
  <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;justify-content:flex-end;">
    __EXTRA_LINKS__
    <span style="font-size:12.5px;color:#64748b;">独立交互 HTML 讲义</span>
    <button type="button" class="baijiu-print-btn" onclick="window.print()">🖨️ 打印 / 导出 PDF</button>
  </div>
</div>
"""
    links_html = ""
    for label, href in (extra_links or []):
        links_html += (
            f'<a class="baijiu-print-btn" href="{href}" target="_blank" rel="noopener">{label}</a>\n    '
        )
    bar = bar.replace("__EXTRA_LINKS__", links_html.strip())
    html_text = re.sub(r"(<body[^>]*>)", r"\1\n" + bar, html_text, count=1)
    if re.search(r"<main\b", html_text):
        html_text = re.sub(r"<main\b(?![^>]*data-pagefind-body)([^>]*)>", r"<main data-pagefind-body\1>", html_text, count=1)
    else:
        html_text = re.sub(r"<body\b(?![^>]*data-pagefind-body)([^>]*)>", r"<body data-pagefind-body\1>", html_text, count=1)
    return html_text


def parse_html_meta(html_file: Path, raw_html: str) -> dict:
    """从新放入笔记目录的 HTML 文件自动提取标题、课次、日期与摘要。"""
    m = re.match(r"^C(\d+)[-_](.+?)(?:-(\d+\.\d+))?\.html$", html_file.name, re.I)
    if m:
        num = int(m.group(1))
        topic = m.group(2).strip()
        date_str = (m.group(3) or "").replace(".", "-")
        lesson = f"第 {num} 次课 (C{num})"
        slug = f"c{num}"
    else:
        num = 99
        topic = html_file.stem
        date_str = ""
        lesson = html_file.stem
        slug = re.sub(r"[^a-z0-9-]+", "-", html_file.stem.lower()).strip("-") or "note"

    # 优先取 <h1>，其次 <title>
    title = topic
    h1_m = re.search(r"<h1[^>]*>(.*?)</h1>", raw_html, re.S | re.I)
    if h1_m:
        title = re.sub(r"<[^>]+>", "", h1_m.group(1)).strip()
    else:
        t_m = re.search(r"<title[^>]*>(.*?)</title>", raw_html, re.S | re.I)
        if t_m:
            title = re.sub(r"<[^>]+>", "", t_m.group(1)).strip()

    # 优先取 <meta name="description">，其次首段 <p>
    summary = ""
    meta_m = re.search(
        r'<meta\s+name=["\']description["\']\s+content=["\']([^"\']+)["\']',
        raw_html,
        re.I,
    )
    if meta_m:
        summary = meta_m.group(1).strip()
    else:
        sec_m = re.search(r"<section[^>]*>(.*?)</section>", raw_html, re.S | re.I)
        if sec_m:
            p_m = re.search(r"<p[^>]*>(.*?)</p>", sec_m.group(1), re.S | re.I)
            if p_m:
                txt = re.sub(r"<[^>]+>", "", p_m.group(1))
                txt = re.sub(r"\s+", " ", txt).strip()
                summary = txt[:130] + ("…" if len(txt) > 130 else "")

    return {
        "src": html_file,
        "slug": slug,
        "lesson": lesson,
        "lessonOrder": num,
        "dateLabel": date_str,
        "title": title,
        "summary": summary,
        "mode": "article",
    }


def parse_transcript_meta(filename: str):
    m = re.match(r"^(\d+\.\d+)\s*C(\d+).*\.md$", filename, re.I)
    if m:
        date_str = m.group(1).replace(".", "-")
        num = int(m.group(2))
        return f"C{num}", num, date_str
    m2 = re.match(r"^C(\d+).*\.md$", filename, re.I)
    if m2:
        num = int(m2.group(1))
        return f"C{num}", num, ""
    return Path(filename).stem, 99, ""


def main():
    if NOTES_OUT.exists():
        shutil.rmtree(NOTES_OUT)
    NOTES_OUT.mkdir(parents=True, exist_ok=True)
    if TRANSCRIPTS_OUT.exists():
        shutil.rmtree(TRANSCRIPTS_OUT)
    TRANSCRIPTS_OUT.mkdir(parents=True, exist_ok=True)
    if ASSETS_OUT.exists():
        shutil.rmtree(ASSETS_OUT)
    ASSETS_OUT.mkdir(parents=True, exist_ok=True)
    if STANDALONE_OUT.exists():
        shutil.rmtree(STANDALONE_OUT)
    STANDALONE_OUT.mkdir(parents=True, exist_ok=True)

    standalone_entries = []
    md_count = 0
    tr_count = 0

    for cfg in SOURCES:
        c_slug = cfg["courseSlug"]
        c_name = cfg["course"]
        c_dir = NOTES_OUT / c_slug
        c_dir.mkdir(parents=True, exist_ok=True)

        # 1. Markdown 笔记
        for md_dir in cfg["md_dirs"]:
            if not md_dir.exists():
                print(f"[SKIP] 目录不存在: {md_dir}")
                continue
            for md_file in sorted(md_dir.glob("C*.md")):
                raw = md_file.read_text(encoding="utf-8-sig", errors="replace")
                # 清理首行遗留的空反引号
                raw = re.sub(r"^\s*``\s*\n+", "", raw)
                raw = sanitize_text(raw)

                lesson_label, lesson_order, topic, date_label = parse_lesson_meta(md_file.name)
                lines = raw.splitlines()
                title = topic
                if lines and lines[0].startswith("# "):
                    title = lines[0][2:].strip()
                    body = "\n".join(lines[1:]).lstrip()
                else:
                    body = raw

                teacher = extract_teacher(raw, cfg["defaultTeacher"])
                summary = extract_summary(body)
                body = copy_note_images(body, md_dir, cfg["asset_dirs"], c_slug)
                body = normalize_inline_math(body)

                slug_name = f"c{lesson_order}" if lesson_order < 99 else md_file.stem.lower()
                frontmatter = "\n".join([
                    "---",
                    f"title: {yaml_escape(title)}",
                    f"course: {yaml_escape(c_name)}",
                    f"courseSlug: {yaml_escape(c_slug)}",
                    f"lesson: {yaml_escape(lesson_label)}",
                    f"lessonOrder: {lesson_order}",
                    f"dateLabel: {yaml_escape(date_label)}",
                    f"teacher: {yaml_escape(teacher)}",
                    f"summary: {yaml_escape(summary)}",
                    f"tags: {json.dumps(cfg['tags'], ensure_ascii=False)}",
                    "format: md",
                    "---",
                    "",
                ])
                out_path = c_dir / f"{slug_name}.md"
                out_path.write_text(frontmatter + body.rstrip() + "\n", encoding="utf-8")
                md_count += 1
                print(f"[MD] {c_name} | {md_file.name} -> {out_path.relative_to(ROOT)}")

        # 2. 独立 HTML 讲义（先加载显式配置，再自动发现 html_dirs 中新增的 C*.html）
        seen_src = {st["src"].resolve() for st in cfg["standalone"]}
        st_items = list(cfg["standalone"])
        html_dir = cfg.get("html_dir")
        if html_dir and html_dir.exists():
            for hf in sorted(html_dir.glob("C*.html")):
                if hf.resolve() not in seen_src:
                    raw_h = hf.read_text(encoding="utf-8-sig", errors="replace")
                    st_items.append(parse_html_meta(hf, raw_h))
        st_items.sort(key=lambda x: (x["lessonOrder"], x["slug"]))

        for st in st_items:
            src: Path = st["src"]
            if not src.exists():
                print(f"[SKIP] 独立 HTML 不存在: {src}")
                continue
            html_raw = src.read_text(encoding="utf-8-sig", errors="replace")
            html_clean = sanitize_text(html_raw)
            # KaTeX 改为站内自托管（public/vendor/katex），避免 jsdelivr 不可达时公式原样显示
            html_clean = re.sub(
                r"https?://cdn\.jsdelivr\.net/npm/katex@[^/\"']+/dist/",
                "../../vendor/katex/",
                html_clean,
            )
            html_injected = inject_standalone_nav(html_clean, st["mode"], st.get("pdf_links"))

            out_dir = STANDALONE_OUT / c_slug
            out_dir.mkdir(parents=True, exist_ok=True)
            out_file = out_dir / f"{st['slug']}.html"
            out_file.write_text(html_injected, encoding="utf-8")

            # 附带 PDF 等打印资料（随 standalone 输出一起再生，避免被 rmtree 丢失）
            copy_pdfs = st.get("copy_pdfs")
            if copy_pdfs:
                pdf_src_dir = Path(copy_pdfs["src"])
                pdf_dst_dir = out_dir / copy_pdfs["dest"]
                if pdf_src_dir.exists():
                    pdf_dst_dir.mkdir(parents=True, exist_ok=True)
                    for pdf_file in sorted(pdf_src_dir.glob("*.pdf")):
                        shutil.copy2(pdf_file, pdf_dst_dir / pdf_file.name)
                    print(f"[PDF] {pdf_src_dir.name} -> {pdf_dst_dir.relative_to(ROOT)} ({len(list(pdf_dst_dir.glob('*.pdf')))} 份)")
                else:
                    print(f"[SKIP] PDF 目录不存在: {pdf_src_dir}")

            url_path = f"standalone/{c_slug}/{st['slug']}.html"
            standalone_entries.append({
                "title": st["title"],
                "course": c_name,
                "courseSlug": c_slug,
                "lesson": st["lesson"],
                "lessonOrder": st["lessonOrder"],
                "dateLabel": st["dateLabel"],
                "teacher": cfg["defaultTeacher"],
                "summary": st["summary"],
                "tags": cfg["tags"],
                "slug": f"{c_slug}/{st['slug']}",
                "urlPath": url_path,
            })
            print(f"[HTML] {c_name} | {src.name} -> {out_file.relative_to(ROOT)}")

        # 3. 教师课堂原稿（仅导入校对后的 *.md，排除原始语音转写 .txt 与组会）
        tr_out_dir = TRANSCRIPTS_OUT / c_slug
        tr_out_dir.mkdir(parents=True, exist_ok=True)
        for tr_dir in cfg.get("transcript_dirs", []):
            if not tr_dir.exists():
                continue
            for tr_file in sorted(tr_dir.glob("*.md")):
                raw = tr_file.read_text(encoding="utf-8-sig", errors="replace")
                raw = sanitize_text(raw)
                lesson_label, lesson_order, date_label = parse_transcript_meta(tr_file.name)
                lines = raw.splitlines()
                if lines and lines[0].startswith("# "):
                    title = f"{c_name} {lesson_label} · {lines[0][2:].strip()}"
                    body = "\n".join(lines[1:]).lstrip()
                else:
                    title = f"{c_name} {lesson_label} · 教师课堂原稿"
                    body = raw

                # 防止原稿里出现同课程同课次前缀重复
                if lines and lines[0].startswith("# ") and c_name in lines[0]:
                    title = lines[0][2:].strip()
                    if lesson_label not in title:
                        title = f"{lesson_label} · {title}"

                teacher = extract_teacher(raw, cfg["defaultTeacher"])
                summary = extract_summary(body)
                body = copy_note_images(body, tr_dir, cfg["asset_dirs"], c_slug)
                body = normalize_inline_math(body)
                char_count = len(re.sub(r"\s+", "", body))

                slug_name = f"c{lesson_order}" if lesson_order < 99 else tr_file.stem.lower().replace(" ", "-")
                frontmatter = "\n".join([
                    "---",
                    f"title: {yaml_escape(title)}",
                    f"course: {yaml_escape(c_name)}",
                    f"courseSlug: {yaml_escape(c_slug)}",
                    f"lesson: {yaml_escape(lesson_label)}",
                    f"lessonOrder: {lesson_order}",
                    f"dateLabel: {yaml_escape(date_label)}",
                    f"teacher: {yaml_escape(teacher)}",
                    f"summary: {yaml_escape(summary)}",
                    f"charCount: {char_count}",
                    "---",
                    "",
                ])
                out_path = tr_out_dir / f"{slug_name}.md"
                out_path.write_text(frontmatter + body.rstrip() + "\n", encoding="utf-8")
                tr_count += 1
                print(f"[TR] {c_name} | {tr_file.name} -> {out_path.relative_to(ROOT)}")

    STANDALONE_JSON.write_text(
        json.dumps(standalone_entries, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"\n完成！共导入 {md_count} 篇 Markdown 笔记 + {len(standalone_entries)} 篇独立 HTML 讲义 + {tr_count} 份教师原稿。")


if __name__ == "__main__":
    main()
