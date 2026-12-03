#!/usr/bin/env python3
"""Рендер фрагментов исходного кода в изображения, похожие на окно редактора."""
import html
import sys
from pathlib import Path

from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import CSharpLexer, DockerLexer, YamlLexer, TextLexer

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cdp_shot import Chrome

BASE = Path(__file__).resolve().parents[2]
OUT = BASE / "docs" / "screenshots"
OUT.mkdir(parents=True, exist_ok=True)
TMP = BASE / "docs" / "tmp"
TMP.mkdir(parents=True, exist_ok=True)

STYLE = HtmlFormatter(style="monokai").get_style_defs(".highlight")

TEMPLATE = """<!doctype html>
<html lang="ru"><head><meta charset="utf-8">
<style>
  * {{ box-sizing: border-box; }}
  body {{ margin:0; background:#1e1e1e; color:#d4d4d4;
         font-family: -apple-system, "SF Pro Text", "Segoe UI", sans-serif; }}
  .window {{ background:#1e1e1e; }}
  .titlebar {{ height:38px; background:#323233; display:flex; align-items:center;
               padding:0 14px; gap:8px; color:#cccccc; font-size:13px; }}
  .dot {{ width:12px; height:12px; border-radius:50%; }}
  .red {{ background:#ff5f57; }} .yellow {{ background:#febc2e; }}
  .green {{ background:#28c840; }}
  .title {{ margin-left:12px; opacity:.85; }}
  .tabbar {{ height:38px; background:#252526; display:flex; align-items:end;
             padding:0 12px; border-bottom:1px solid #1b1b1b; }}
  .tab {{ height:36px; background:#1e1e1e; color:#ffffff; display:flex;
          align-items:center; padding:0 16px; font-size:13px;
          border-top:1px solid #007acc; gap:8px; }}
  .tab .icon {{ color:#519aba; font-weight:700; }}
  .breadcrumb {{ padding:7px 18px; background:#1e1e1e; color:#8a8a8a;
                 font-size:12px; border-bottom:1px solid #2b2b2b; }}
  .highlight {{ background:#1e1e1e !important; }}
  pre {{ margin:0; padding:14px 0 22px 0; font-size:15px; line-height:1.55; }}
  .highlight pre {{ font-family: "SF Mono", Menlo, Consolas, monospace; }}
  table.highlighttable {{ border-spacing:0; }}
  td.linenos {{ color:#5a5a5a; padding-left:18px; padding-right:14px;
                text-align:right; vertical-align:top; user-select:none;
                border-right:1px solid #2b2b2b; }}
  td.code {{ padding-left:16px; vertical-align:top; }}
  {style}
</style></head>
<body><div class="window">
  <div class="titlebar"><span class="dot red"></span><span class="dot yellow"></span>
  <span class="dot green"></span><span class="title">{window_title}</span></div>
  <div class="tabbar"><div class="tab"><span class="icon">{icon}</span>{file_name}</div></div>
  <div class="breadcrumb">{breadcrumb}</div>
  {body}
</div></body></html>"""


def build(name, path, start, end, lexer=None, window_title="Visual Studio Code"):
    path = BASE / path
    lines = path.read_text(encoding="utf-8").splitlines()
    code = "\n".join(lines[start - 1:end])
    lexer = lexer or CSharpLexer()
    formatter = HtmlFormatter(style="monokai", linenos="table", linenostart=start,
                              cssclass="highlight")
    body = highlight(code, lexer, formatter)
    html_text = TEMPLATE.format(
        style=STYLE,
        window_title=html.escape(window_title),
        file_name=html.escape(path.name),
        icon={"Dockerfile": "D", "render.yaml": "Y"}.get(path.name, "C#"),
        breadcrumb=html.escape(str(path.relative_to(BASE))),
        body=body,
    )
    html_path = TMP / f"{name}.html"
    html_path.write_text(html_text, encoding="utf-8")
    return html_path, name


def main():
    jobs = [
        ("code-01-program", "Program.cs", 17, 57, CSharpLexer()),
        ("code-02-program-migrate", "Program.cs", 59, 67, CSharpLexer()),
        ("code-03-dbcontext", "Data/AppDbContext.cs", 1, 31, CSharpLexer()),
        ("code-04-dbcontext-seed", "Data/AppDbContext.cs", 32, 106, CSharpLexer()),
        ("code-05-model", "Models/Product.cs", 1, 70, CSharpLexer()),
        ("code-06-index-page", "Pages/Products/Index.cshtml.cs", 1, 43, CSharpLexer()),
        ("code-07-create", "Pages/Products/Create.cshtml.cs", 18, 46, CSharpLexer()),
        ("code-08-edit", "Pages/Products/Edit.cshtml.cs", 21, 66, CSharpLexer()),
        ("code-09-delete", "Pages/Products/Delete.cshtml.cs", 18, 47, CSharpLexer()),
        ("code-10-initial-migration", "Migrations/20261202192427_InitialCreate.cs", 1, 64, CSharpLexer()),
        ("code-11-description-migration", "Migrations/20261202192453_AddProductDescription.cs", 1, 60, CSharpLexer()),
        ("code-12-dockerfile", "Dockerfile", 1, 22, DockerLexer()),
        ("code-13-render", "render.yaml", 1, 22, YamlLexer()),
    ]

    chrome = Chrome()
    try:
        for name, path, start, end, lexer in jobs:
            html_path, _ = build(name, path, start, end, lexer)
            chrome.open(html_path.as_uri())
            chrome.screenshot(str(OUT / f"{name}.png"), full=True)
            print(name)
    finally:
        chrome.close()


if __name__ == "__main__":
    main()
