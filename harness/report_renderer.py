from __future__ import annotations

import html
import re
from datetime import datetime
from pathlib import Path
from typing import Any

try:
    import markdown  # type: ignore
except Exception:  # pragma: no cover - fallback is intentionally tiny
    markdown = None


def _markdown_to_html(text: str) -> str:
    if markdown is not None:
        return markdown.markdown(
            text,
            extensions=["extra", "tables", "toc", "sane_lists"],
            output_format="html5",
        )
    return "<pre>" + html.escape(text) + "</pre>"


def _slugify(text: str) -> str:
    slug = re.sub(r"[^0-9A-Za-z\u4e00-\u9fff]+", "-", text).strip("-").lower()
    return slug or "section"


def _clean_inline_markdown(text: str) -> str:
    text = re.sub(r"\[(.*?)\]\((.*?)\)", r"\1", text)
    text = re.sub(r"[`*_#]", "", text)
    return html.unescape(text).strip()


def _extract_title(markdown_text: str, fallback: str) -> str:
    for line in markdown_text.splitlines():
        match = re.match(r"^#\s+(.+?)\s*$", line)
        if match:
            return _clean_inline_markdown(match.group(1))
    return fallback


def _extract_headings(markdown_text: str) -> list[dict[str, str]]:
    headings: list[dict[str, str]] = []
    for line in markdown_text.splitlines():
        match = re.match(r"^(#{2,3})\s+(.+?)\s*$", line)
        if not match:
            continue
        level = len(match.group(1))
        title = _clean_inline_markdown(match.group(2))
        headings.append({"level": str(level), "title": title, "id": _slugify(title)})
    return headings


def _add_heading_ids(content_html: str, headings: list[dict[str, str]]) -> str:
    """Attach stable ids to h2/h3 tags while preserving the rendered heading body."""
    counters: dict[str, int] = {}

    def repl(match: re.Match[str]) -> str:
        tag = match.group(1)
        attrs = match.group(2) or ""
        inner = match.group(3)
        plain = _clean_inline_markdown(re.sub(r"<[^>]+>", "", inner))
        base = _slugify(plain)
        count = counters.get(base, 0)
        counters[base] = count + 1
        hid = base if count == 0 else f"{base}-{count + 1}"
        for heading in headings:
            if heading["title"] == plain and heading["id"] == base:
                heading["id"] = hid
                break
        attrs = re.sub(r"\s+id=(['\"]).*?\1", "", attrs)
        return f'<{tag}{attrs} id="{html.escape(hid)}">{inner}</{tag}>'

    return re.sub(r"<(h[23])(\s[^>]*)?>(.*?)</\1>", repl, content_html, flags=re.S)


def _split_table_row(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def _extract_score_cards(markdown_text: str) -> list[dict[str, str]]:
    """Extract a top-candidate deck from either English or Chinese markdown tables."""
    rows: list[dict[str, str]] = []
    lines = markdown_text.splitlines()
    for idx, raw in enumerate(lines):
        line = raw.strip()
        if not line.startswith("|"):
            continue
        header = _split_table_row(line)
        header_text = " ".join(header).lower()
        has_company = any(k in header_text for k in ["company", "公司", "标的", "候选"])
        has_ticker = any(k in header_text for k in ["ticker", "代码", "证券"])
        has_score = any(k in header_text for k in ["score", "评分", "优先级", "priority"])
        if not (has_company and (has_ticker or has_score)):
            continue
        if idx + 1 >= len(lines) or not re.match(r"^\|?\s*:?-{3,}:?", lines[idx + 1].strip()):
            continue
        normalized = [_clean_inline_markdown(h).lower() for h in header]

        def find_col(candidates: list[str], default: int) -> int:
            for pos, name in enumerate(normalized):
                if any(token in name for token in candidates):
                    return pos
            return default

        col_company = find_col(["company", "公司", "标的", "候选"], 0)
        col_ticker = find_col(["ticker", "代码", "证券"], 1 if len(header) > 1 else 0)
        col_mapping = find_col(["scheme", "chokepoint", "mapping", "映射", "卡脖子", "环节"], 2 if len(header) > 2 else col_company)
        col_score = find_col(["score", "评分", "优先级", "priority"], 3 if len(header) > 3 else col_company)
        col_conf = find_col(["confidence", "置信", "证据等级", "evidence"], 5 if len(header) > 5 else col_score)
        col_action = find_col(["action", "观察", "动作", "建议", "状态"], 6 if len(header) > 6 else col_score)
        col_reason = find_col(["rationale", "理由", "摘要", "逻辑", "结论"], 7 if len(header) > 7 else col_mapping)

        for body in lines[idx + 2:]:
            body = body.strip()
            if not body.startswith("|"):
                break
            cells = _split_table_row(body)
            if len(cells) < 2:
                continue

            def cell(pos: int) -> str:
                return _clean_inline_markdown(cells[pos]) if pos < len(cells) else ""

            company = cell(col_company)
            if not company or company.lower() in {"company", "公司"}:
                continue
            rows.append({
                "company": company,
                "ticker": cell(col_ticker),
                "mapping": cell(col_mapping),
                "score": cell(col_score) or "观察",
                "confidence": cell(col_conf) or "待验证",
                "action": cell(col_action) or "研究观察",
                "rationale": cell(col_reason) or cell(col_mapping),
            })
        if rows:
            break
    return rows[:8]


def _confidence_class(value: str) -> str:
    low = value.lower()
    if "medium-high" in low or "high" in low or "高" in value or "强" in value:
        return "good"
    if "low" in low or "低" in value or "弱" in value or "修复" in value:
        return "risk"
    return "watch"


def _build_toc(headings: list[dict[str, str]]) -> str:
    if not headings:
        return '<span class="empty-toc">未检测到二级标题</span>'
    items = []
    for h in headings:
        cls = "toc-sub" if h["level"] == "3" else "toc-main"
        items.append(f'<a class="{cls}" href="#{html.escape(h["id"])}"><span>{html.escape(h["title"])}</span></a>')
    return "\n".join(items)


def _build_score_cards(cards: list[dict[str, str]]) -> str:
    if not cards:
        return ""
    parts = ['<section class="score-grid" aria-label="Top candidate cards">']
    for idx, card in enumerate(cards, start=1):
        cls = _confidence_class(card["confidence"])
        parts.append(f"""
<article class="score-card {cls}">
  <div class="rank">#{idx}</div>
  <div class="score-card-body">
    <div class="score-card-topline"><h3>{html.escape(card['company'])}</h3><span>{html.escape(card['ticker'])}</span></div>
    <div class="score-line"><strong>{html.escape(card['score'])}</strong><em>{html.escape(card['confidence'])}</em></div>
    <p class="mapping">{html.escape(card['mapping'])}</p>
    <p class="action">{html.escape(card['action'])}</p>
    <p class="rationale">{html.escape(card['rationale'])}</p>
  </div>
</article>""")
    parts.append("</section>")
    return "\n".join(parts)


def _build_stat_cards(markdown_text: str, headings: list[dict[str, str]], score_cards: list[dict[str, str]]) -> str:
    tables = len(re.findall(r"^\|.+\|\s*$", markdown_text, flags=re.M))
    sources = len(re.findall(r"https?://|source|来源|公开|证据", markdown_text, flags=re.I))
    risks = len(re.findall(r"风险|bear|kill|替代|证伪|gap|缺口|拥挤", markdown_text, flags=re.I))
    h2_count = sum(1 for h in headings if h["level"] == "2")
    stats = [
        ("章节", str(h2_count or len(headings)), "Section map"),
        ("候选卡片", str(len(score_cards)), "Top candidates"),
        ("证据线索", str(sources), "Evidence mentions"),
        ("风险/缺口", str(risks), "Bear & gaps"),
    ]
    return '<section class="stat-grid">' + "".join(
        f'<article class="stat-card"><span>{html.escape(label)}</span><strong>{html.escape(value)}</strong><em>{html.escape(note)}</em></article>'
        for label, value, note in stats
    ) + "</section>"


def _decorate_content(content_html: str) -> str:
    replacements = {
        "研究分析，不构成投资建议": '<span class="tag tag-warn">研究分析，不构成投资建议</span>',
        "validated chokepoint": '<span class="tag tag-good">validated chokepoint</span>',
        "inferred chokepoint": '<span class="tag tag-watch">inferred chokepoint</span>',
        "hypothesis_only": '<span class="tag tag-risk">hypothesis only</span>',
        "hypothesis-only": '<span class="tag tag-risk">hypothesis only</span>',
        "medium-high": '<span class="tag tag-good">medium-high</span>',
        "low-medium": '<span class="tag tag-risk">low-medium</span>',
    }
    for old, new in replacements.items():
        content_html = content_html.replace(old, new)
    return content_html


def render_research_report_html(
    markdown_text: str,
    *,
    title: str = "Scheme-first Multi-agent Debate Report",
    run_id: str = "",
    generated_at: str | None = None,
) -> str:
    generated_at = generated_at or datetime.now().strftime("%Y-%m-%d %H:%M")
    report_title = _extract_title(markdown_text, title) or title
    headings = _extract_headings(markdown_text)
    content = _markdown_to_html(markdown_text)
    content = _add_heading_ids(content, headings)
    content = _decorate_content(content)
    toc = _build_toc(headings)
    cards = _extract_score_cards(markdown_text)
    score_cards = _build_score_cards(cards)
    stat_cards = _build_stat_cards(markdown_text, headings, cards)
    escaped_title = html.escape(title or report_title)
    escaped_report_title = html.escape(report_title)
    escaped_run = html.escape(run_id or "local-render")
    escaped_time = html.escape(generated_at)

    return f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escaped_title}</title>
<style>
:root {{
  --bg: #eef2f7;
  --paper: #ffffff;
  --paper-2: rgba(255,255,255,.86);
  --ink: #111827;
  --muted: #667085;
  --faint: #98a2b3;
  --line: #e4e7ec;
  --brand: #3457d5;
  --brand-2: #0f766e;
  --brand-3: #7c3aed;
  --risk: #b42318;
  --warn: #b54708;
  --good: #067647;
  --chip: #eef4ff;
  --shadow-sm: 0 8px 22px rgba(15, 23, 42, .07);
  --shadow: 0 26px 70px rgba(15, 23, 42, .13);
}}
* {{ box-sizing: border-box; }}
html {{ scroll-behavior: smooth; }}
body {{ margin: 0; color: var(--ink); background:
  radial-gradient(circle at 8% 0%, rgba(52,87,213,.20), transparent 30rem),
  radial-gradient(circle at 100% 8%, rgba(15,118,110,.16), transparent 26rem),
  linear-gradient(180deg, #f8fafc 0%, var(--bg) 44rem); font: 15px/1.78 -apple-system, BlinkMacSystemFont, "SF Pro Text", "Segoe UI", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif; }}
a {{ color: var(--brand); text-decoration: none; }}
a:hover {{ text-decoration: underline; }}
.hero {{ color: white; padding: 38px 38px 112px; background:
  linear-gradient(135deg, rgba(17,24,39,.96), rgba(37,56,130,.94) 55%, rgba(15,118,110,.92)),
  radial-gradient(circle at 20% 0%, rgba(255,255,255,.26), transparent 18rem); }}
.hero-inner {{ max-width: 1440px; margin: 0 auto; }}
.eyebrow {{ display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 18px; }}
.badge {{ display: inline-flex; gap: 8px; align-items: center; padding: 7px 12px; border: 1px solid rgba(255,255,255,.22); border-radius: 999px; background: rgba(255,255,255,.12); backdrop-filter: blur(12px); font-size: 12px; font-weight: 700; letter-spacing: .02em; }}
.hero h1 {{ max-width: 1100px; margin: 0 0 14px; font-size: clamp(32px, 5vw, 62px); line-height: 1.02; letter-spacing: -0.055em; }}
.hero p {{ max-width: 980px; margin: 0; color: rgba(255,255,255,.82); font-size: 17px; }}
.meta {{ display: flex; flex-wrap: wrap; gap: 10px; margin-top: 24px; }}
.meta span {{ border-radius: 14px; padding: 8px 11px; background: rgba(255,255,255,.12); color: rgba(255,255,255,.9); font-size: 13px; }}
.shell {{ max-width: 1440px; margin: -76px auto 56px; padding: 0 24px; display: grid; grid-template-columns: 304px minmax(0, 1fr); gap: 24px; align-items: start; }}
.sidebar {{ position: sticky; top: 18px; max-height: calc(100vh - 36px); overflow: auto; border: 1px solid rgba(255,255,255,.72); border-radius: 26px; background: rgba(255,255,255,.82); backdrop-filter: blur(18px); box-shadow: var(--shadow); padding: 18px; }}
.sidebar h2 {{ margin: 0 0 12px; font-size: 12px; color: #344054; letter-spacing: .14em; text-transform: uppercase; }}
.toc-main, .toc-sub {{ display: block; border-radius: 12px; color: #344054; padding: 8px 10px; text-decoration: none; transition: background .15s ease, transform .15s ease; }}
.toc-main {{ font-weight: 800; margin-top: 4px; }}
.toc-sub {{ font-size: 13px; padding-left: 22px; color: var(--muted); }}
.toc-main:hover, .toc-sub:hover {{ background: #f2f4f7; text-decoration: none; transform: translateX(2px); }}
.empty-toc {{ color: var(--muted); font-size: 13px; }}
.content-wrap {{ min-width: 0; }}
.disclaimer {{ display: flex; gap: 10px; align-items: flex-start; background: #fff7ed; border: 1px solid #fed7aa; color: #9a3412; border-radius: 20px; padding: 14px 18px; margin-bottom: 16px; font-weight: 800; box-shadow: var(--shadow-sm); }}
.disclaimer::before {{ content: "!"; flex: 0 0 auto; width: 24px; height: 24px; border-radius: 999px; display: grid; place-items: center; background: #ffedd5; color: #c2410c; }}
.stat-grid {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px; margin-bottom: 16px; }}
.stat-card {{ background: var(--paper-2); border: 1px solid rgba(228,231,236,.9); border-radius: 20px; padding: 16px; box-shadow: var(--shadow-sm); }}
.stat-card span {{ display: block; color: var(--muted); font-size: 12px; font-weight: 800; letter-spacing: .08em; text-transform: uppercase; }}
.stat-card strong {{ display: block; margin-top: 4px; font-size: 28px; letter-spacing: -.04em; }}
.stat-card em {{ display: block; color: var(--faint); font-style: normal; font-size: 12px; }}
.score-grid {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; margin-bottom: 18px; }}
.score-card {{ display: grid; grid-template-columns: 52px 1fr; gap: 12px; background: var(--paper); border: 1px solid var(--line); border-radius: 22px; padding: 16px; box-shadow: var(--shadow-sm); overflow: hidden; position: relative; }}
.score-card::before {{ content: ""; position: absolute; inset: 0 0 auto; height: 5px; background: linear-gradient(90deg, var(--brand), var(--brand-3)); }}
.score-card.good::before {{ background: linear-gradient(90deg, var(--good), #14b8a6); }}
.score-card.watch::before {{ background: linear-gradient(90deg, var(--warn), #f59e0b); }}
.score-card.risk::before {{ background: linear-gradient(90deg, var(--risk), #f97316); }}
.rank {{ width: 42px; height: 42px; border-radius: 15px; display: grid; place-items: center; background: var(--chip); color: var(--brand); font-weight: 900; }}
.score-card-topline {{ display: flex; flex-wrap: wrap; align-items: baseline; gap: 8px; }}
.score-card h3 {{ margin: 0 0 8px; font-size: 18px; letter-spacing: -.02em; }}
.score-card-topline span {{ color: var(--muted); font-size: 13px; font-weight: 700; }}
.score-line {{ display: flex; flex-wrap: wrap; gap: 8px; align-items: center; margin-bottom: 8px; }}
.score-line strong {{ padding: 3px 9px; border-radius: 999px; background: #ecfdf3; color: var(--good); }}
.score-line em {{ padding: 3px 9px; border-radius: 999px; background: #f2f4f7; color: #475467; font-style: normal; font-size: 12px; }}
.score-card p {{ margin: 6px 0 0; color: #475467; font-size: 13px; line-height: 1.58; }}
.score-card .action {{ color: var(--brand); font-weight: 800; }}
.paper {{ background: var(--paper); border: 1px solid var(--line); border-radius: 28px; box-shadow: var(--shadow); padding: 36px 40px; overflow: hidden; }}
.paper h1 {{ display: none; }}
.paper h2 {{ position: relative; margin: 42px -40px 20px; padding: 22px 40px 20px 58px; border-top: 1px solid var(--line); border-bottom: 1px solid var(--line); background: linear-gradient(90deg, #f8fafc 0%, #fff 72%); font-size: 25px; line-height: 1.25; letter-spacing: -0.035em; }}
.paper h2::before {{ content: ""; position: absolute; left: 34px; top: 25px; width: 9px; height: 24px; border-radius: 999px; background: linear-gradient(180deg, var(--brand), var(--brand-2)); }}
.paper h2:first-child {{ margin-top: 0; border-top: 0; }}
.paper h3 {{ margin-top: 28px; font-size: 19px; line-height: 1.35; color: #1d2939; letter-spacing: -.02em; }}
.paper h4 {{ margin-top: 22px; font-size: 16px; }}
.paper p {{ margin: 12px 0; }}
.paper ul, .paper ol {{ padding-left: 25px; }}
.paper li {{ margin: 7px 0; }}
.paper li::marker {{ color: var(--brand); }}
.paper blockquote {{ margin: 18px 0; padding: 14px 18px; border: 1px solid #dbeafe; border-left: 5px solid var(--brand); background: #f8fbff; border-radius: 16px; color: #344054; }}
.paper code {{ background: #f2f4f7; color: #344054; border: 1px solid #eaecf0; border-radius: 7px; padding: 2px 5px; font-size: .92em; }}
.paper pre {{ overflow: auto; background: #0b1020; color: #e5e7eb; border-radius: 18px; padding: 18px; box-shadow: inset 0 0 0 1px rgba(255,255,255,.08); }}
.tag {{ display: inline-flex; vertical-align: baseline; align-items: center; border-radius: 999px; padding: 2px 8px; font-size: .88em; font-weight: 800; white-space: nowrap; }}
.tag-good {{ background: #ecfdf3; color: var(--good); }}
.tag-watch {{ background: #fffaeb; color: var(--warn); }}
.tag-risk {{ background: #fef3f2; color: var(--risk); }}
.tag-warn {{ background: #fff7ed; color: #9a3412; }}
.table-wrap {{ overflow-x: auto; margin: 18px -8px; padding: 0 8px 4px; }}
table {{ border-collapse: separate; border-spacing: 0; width: 100%; min-width: 920px; border: 1px solid var(--line); border-radius: 18px; overflow: hidden; font-size: 13px; box-shadow: 0 1px 0 rgba(16,24,40,.02); }}
th, td {{ padding: 11px 13px; border-right: 1px solid var(--line); border-bottom: 1px solid var(--line); vertical-align: top; }}
th:last-child, td:last-child {{ border-right: 0; }}
tr:last-child td {{ border-bottom: 0; }}
th {{ position: sticky; top: 0; z-index: 1; background: #eef4ff; color: #263b73; text-align: left; font-weight: 900; }}
tr:nth-child(even) td {{ background: #fcfcfd; }}
tr:hover td {{ background: #f8fbff; }}
.footer {{ max-width: 1440px; margin: 0 auto 44px; padding: 0 24px; color: var(--muted); font-size: 13px; }}
@media (max-width: 1100px) {{
  .shell {{ grid-template-columns: 1fr; margin-top: -84px; }}
  .sidebar {{ position: relative; top: 0; max-height: 260px; }}
  .stat-grid {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
}}
@media (max-width: 760px) {{
  .hero {{ padding-left: 20px; padding-right: 20px; }}
  .shell {{ padding: 0 14px; }}
  .score-grid, .stat-grid {{ grid-template-columns: 1fr; }}
  .paper {{ padding: 24px 20px; border-radius: 22px; }}
  .paper h2 {{ margin-left: -20px; margin-right: -20px; padding-left: 40px; padding-right: 20px; }}
  .paper h2::before {{ left: 20px; }}
}}
@media print {{
  body {{ background: white; }} .hero, .sidebar, .score-grid, .stat-grid {{ display: none; }} .shell {{ display: block; margin: 0; padding: 0; }} .paper {{ box-shadow: none; border: 0; padding: 0; }} a {{ color: inherit; }}
}}
</style>
</head>
<body>
<header class="hero">
  <div class="hero-inner">
    <div class="eyebrow"><span class="badge">Scheme-first</span><span class="badge">Public-evidence-first</span><span class="badge">Multi-agent debate</span><span class="badge">Research only</span></div>
    <h1>{escaped_report_title}</h1>
    <p>从下游产品/系统方案出发，拆解二/三/四阶 chokepoint，再用熊方、替代路线、证据审计、市场拥挤度与财务治理约束置信度。</p>
    <div class="meta"><span>Run: {escaped_run}</span><span>Generated: {escaped_time}</span><span>研究分析，不构成投资建议</span></div>
  </div>
</header>
<main class="shell">
  <aside class="sidebar">
    <h2>Report navigation</h2>
    <nav>{toc}</nav>
  </aside>
  <div class="content-wrap">
    <div class="disclaimer">研究分析，不构成投资建议。本报告不提供交易指令、价格预测、配置比例或个性化金融建议。</div>
    {stat_cards}
    {score_cards}
    <article class="paper">{content}</article>
  </div>
</main>
<footer class="footer">Rendered by serenity-a-share-chokepoint harness · Evidence caps override narrative strength · Public evidence first.</footer>
<script>
document.querySelectorAll('.paper table').forEach(function(table) {{
  if (table.parentElement && table.parentElement.className === 'table-wrap') return;
  var wrap = document.createElement('div');
  wrap.className = 'table-wrap';
  table.parentNode.insertBefore(wrap, table);
  wrap.appendChild(table);
}});
document.querySelectorAll('.paper a[href^="http"]').forEach(function(a) {{
  a.setAttribute('target', '_blank');
  a.setAttribute('rel', 'noreferrer');
}});
</script>
</body>
</html>"""


def render_markdown_file(md_path: Path, html_path: Path, *, title: str = "Scheme-first Multi-agent Debate Report", run_id: str = "") -> Path:
    html_path.parent.mkdir(parents=True, exist_ok=True)
    html_path.write_text(render_research_report_html(md_path.read_text(), title=title, run_id=run_id), encoding="utf-8")
    return html_path
