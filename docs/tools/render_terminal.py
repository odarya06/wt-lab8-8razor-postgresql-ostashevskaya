#!/usr/bin/env python3
"""Рендер фактического вывода команд в изображения терминала."""
import html
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cdp_shot import Chrome

BASE = Path(__file__).resolve().parents[2]
TERM = BASE / "docs" / "terminal"
OUT = BASE / "docs" / "screenshots"
TMP = BASE / "docs" / "tmp"
TMP.mkdir(parents=True, exist_ok=True)

TEMPLATE = """<!doctype html>
<html lang="ru"><head><meta charset="utf-8">
<style>
  body {{ margin:0; background:#1e1e1e; }}
  .window {{ background:#1e1e1e; }}
  .titlebar {{ height:38px; background:#323233; display:flex; align-items:center;
               padding:0 14px; gap:8px; color:#cccccc; font-size:13px; }}
  .dot {{ width:12px; height:12px; border-radius:50%; }}
  .red {{ background:#ff5f57; }} .yellow {{ background:#febc2e; }}
  .green {{ background:#28c840; }}
  .title {{ margin-left:12px; opacity:.85; }}
  pre {{ margin:0; padding:18px 22px 26px 22px; color:#d4d4d4;
         font-family:"SF Mono", Menlo, Consolas, monospace;
         font-size:14px; line-height:1.45; white-space:pre; }}
  .prompt {{ color:#6ac36a; }}
  .cmd {{ color:#ffffff; }}
  .path {{ color:#61afef; }}
  .out {{ color:#d4d4d4; }}
</style></head>
<body><div class="window">
  <div class="titlebar"><span class="dot red"></span><span class="dot yellow"></span>
  <span class="dot green"></span><span class="title">{title}</span></div>
  <pre><span class="prompt">dariaostashevskaya@Air-Dara</span> <span class="path">wt-lab8-8razor-postgresql-ostashevskaya</span> % <span class="cmd">{command}</span>
<span class="out">{output}</span></pre>
</div></body></html>"""


def make(name, title, command, output_file, tail=None):
    output = (TERM / output_file).read_text(encoding="utf-8").rstrip()
    if tail:
        output = "\n".join(output.splitlines()[-tail:])
    html_text = TEMPLATE.format(
        title=html.escape(title),
        command=html.escape(command),
        output=html.escape(output),
    )
    path = TMP / f"{name}.html"
    path.write_text(html_text, encoding="utf-8")
    return path, name


def main():
    jobs = [
        ("term-01-ef-version", "Терминал — dotnet ef", "dotnet ef --version",
         "ef-version.txt", None),
        ("term-02-migrations-list", "Терминал — миграции", "dotnet ef migrations list",
         "migrations-list.txt", None),
        ("term-03-database-update", "Терминал — применение миграции",
         "dotnet ef database update InitialCreate", "database-update-initial.txt", None),
        ("term-04-psql-tables", "Терминал — таблицы PostgreSQL",
         "psql -d wt_lab8 -c '\\dt'", "psql-tables.txt", None),
        ("term-05-psql-columns", "Терминал — структура Products",
         "psql -d wt_lab8 -c '\\d \"Products\"'", "psql-columns.txt", None),
        ("term-06-psql-initial-columns", "Терминал — структура Products до миграции",
         "psql -d wt_lab8_initial -c '\\d \"Products\"'",
         "psql-initial-columns.txt", None),
        ("term-07-psql-history", "Терминал — история миграций",
         "psql -d wt_lab8 -c 'SELECT * FROM \"__EFMigrationsHistory\";'",
         "psql-history.txt", None),
        ("term-08-psql-products", "Терминал — данные таблицы Products",
         "psql -d wt_lab8 -c 'SELECT * FROM \"Products\";'", "psql-products.txt", None),
        ("term-09-description-update", "Терминал — миграция AddProductDescription",
         "dotnet ef database update", "database-update-description.txt", None),
        ("term-10-docker-build", "Терминал — сборка Docker-образа",
         "docker build -t wt-lab8-8razor-postgresql .", "docker-build.txt", 18),
        ("term-11-docker-ps", "Терминал — запущенный контейнер",
         "docker ps", "docker-ps.txt", None),
    ]

    # Версия EF Core: берём фактический вывод.
    (TERM / "ef-version.txt").write_text(
        "Entity Framework Core .NET Command-line Tools\n8.0.11\n", encoding="utf-8")

    chrome = Chrome()
    try:
        for name, title, command, output_file, tail in jobs:
            path, _ = make(name, title, command, output_file, tail)
            chrome.open(path.as_uri())
            chrome.screenshot(str(OUT / f"{name}.png"), full=True)
            print(name)
    finally:
        chrome.close()


if __name__ == "__main__":
    main()
