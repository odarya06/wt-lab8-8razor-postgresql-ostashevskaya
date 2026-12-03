#!/usr/bin/env python3
"""Сборка отчёта по лабораторной работе WT-8 в формате DOCX."""
import os
from pathlib import Path

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

BASE_DIR = Path(__file__).resolve().parents[2]
SCREENSHOTS = BASE_DIR / "docs" / "screenshots"
REPORT_DIR = BASE_DIR / "docs" / "otchet"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

RENDER_URL = os.environ.get("RENDER_URL", "").strip()
GITHUB_URL = "https://github.com/odarya06/wt-lab8-8razor-postgresql-ostashevskaya"
BLUEPRINT_URL = (
    "https://render.com/deploy?repo="
    "https://github.com/odarya06/wt-lab8-8razor-postgresql-ostashevskaya"
)
IMAGE_WIDTH = Cm(15.6)
BODY_WIDTH = Cm(16.5)

doc = Document()

# ---------------------------------------------------------------------------
# Параметры страницы и базовые стили
# ---------------------------------------------------------------------------
section = doc.sections[0]
section.page_width = Cm(21)
section.page_height = Cm(29.7)
section.left_margin = Cm(3)
section.right_margin = Cm(1.5)
section.top_margin = Cm(2)
section.bottom_margin = Cm(2)

normal = doc.styles["Normal"]
normal.font.name = "Times New Roman"
normal.font.size = Pt(14)
normal.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
normal.paragraph_format.line_spacing = 1.5
normal.paragraph_format.first_line_indent = Cm(1.25)
normal.paragraph_format.space_before = Pt(0)
normal.paragraph_format.space_after = Pt(0)


def add_style(name, font="Times New Roman", size=14, bold=False, italic=False,
              align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.5, first=Cm(1.25),
              before=0, after=0, color=None):
    style = doc.styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
    style.base_style = doc.styles["Normal"]
    style.font.name = font
    style.font.size = Pt(size)
    style.font.bold = bold
    style.font.italic = italic
    if color:
        style.font.color.rgb = RGBColor(*color)
    style.element.rPr.rFonts.set(qn("w:eastAsia"), font)
    pf = style.paragraph_format
    pf.alignment = align
    pf.line_spacing = line
    pf.first_line_indent = first
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    return style


heading = add_style("SectionHeading", size=15, bold=True,
                    align=WD_ALIGN_PARAGRAPH.CENTER, first=Cm(0),
                    before=12, after=12)
heading.paragraph_format.keep_with_next = True
heading.paragraph_format.outline_level = 1

caption = add_style("CaptionText", size=12, bold=True,
                    align=WD_ALIGN_PARAGRAPH.CENTER, line=1.0,
                    first=Cm(0), after=12)
caption.paragraph_format.keep_together = True

code_style = add_style("CodeBlock", font="Consolas", size=9.5, line=1.0,
                       align=WD_ALIGN_PARAGRAPH.LEFT, first=Cm(0),
                       before=0, after=0)
code_style.paragraph_format.keep_together = True

table_text = add_style("TableText", size=11, line=1.0,
                       align=WD_ALIGN_PARAGRAPH.LEFT, first=Cm(0),
                       before=0, after=0)
table_text.paragraph_format.keep_together = True


# ---------------------------------------------------------------------------
# Вспомогательные функции
# ---------------------------------------------------------------------------
def para(text="", lead=None, style=None, align=None, first=None, bold=None,
         size=None, space_before=None, space_after=None):
    p = doc.add_paragraph(style=style or "Normal")
    if lead:
        r = p.add_run(lead)
        r.bold = True
    if text:
        p.add_run(text)
    if align is not None:
        p.alignment = align
    if first is not None:
        p.paragraph_format.first_line_indent = first
    if bold is not None:
        for run in p.runs:
            run.bold = bold
    if size is not None:
        for run in p.runs:
            run.font.size = Pt(size)
    if space_before is not None:
        p.paragraph_format.space_before = Pt(space_before)
    if space_after is not None:
        p.paragraph_format.space_after = Pt(space_after)
    return p


def h(text):
    return doc.add_paragraph(text, style="SectionHeading")


def shade(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_cell_margins(cell, top=60, start=100, bottom=60, end=100):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for tag, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn("w:" + tag))
        if node is None:
            node = OxmlElement("w:" + tag)
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def no_split(row):
    tr_pr = row._tr.get_or_add_trPr()
    cant = OxmlElement("w:cantSplit")
    cant.set(qn("w:val"), "true")
    tr_pr.append(cant)


def add_code(text):
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    no_split(table.rows[0])
    cell = table.cell(0, 0)
    cell.width = BODY_WIDTH
    shade(cell, "F4F4F4")
    set_cell_margins(cell, 80, 120, 80, 120)
    cell.paragraphs[0]._p.getparent().remove(cell.paragraphs[0]._p)
    for line in text.strip("\n").split("\n"):
        p = cell.add_paragraph(line if line else " ", style="CodeBlock")
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.space_before = Pt(0)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)


def add_figure(filename, caption_text):
    path = SCREENSHOTS / filename
    if not path.exists():
        print("Нет файла:", path)
        return False
    from PIL import Image

    with Image.open(path) as image:
        pixel_width, pixel_height = image.size
    width = IMAGE_WIDTH
    height = width * pixel_height / pixel_width
    max_height = Cm(18)
    if height > max_height:
        width = width * max_height / height
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.keep_with_next = True
    run = p.add_run()
    run.add_picture(str(path), width=width)
    cap = doc.add_paragraph(caption_text, style="CaptionText")
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    return True


def add_table(caption_text, headers, rows, widths=None):
    cap = doc.add_paragraph(caption_text, style="CaptionText")
    cap.alignment = WD_ALIGN_PARAGRAPH.LEFT
    cap.paragraph_format.keep_with_next = True

    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False

    if widths is None:
        widths = [BODY_WIDTH.cm / len(headers)] * len(headers)

    hdr = table.rows[0]
    no_split(hdr)
    tr_pr = hdr._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)

    for i, text in enumerate(headers):
        cell = hdr.cells[i]
        cell.width = Cm(widths[i])
        shade(cell, "D9E2F3")
        set_cell_margins(cell)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        p.style = "TableText"
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.keep_with_next = True
        r = p.add_run(text)
        r.bold = True

    for row_index, row in enumerate(rows):
        table_row = table.add_row()
        no_split(table_row)
        cells = table_row.cells
        for i, value in enumerate(row):
            cell = cells[i]
            cell.width = Cm(widths[i])
            set_cell_margins(cell)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = cell.paragraphs[0]
            p.style = "TableText"
            if row_index < len(rows) - 1:
                p.paragraph_format.keep_with_next = True
            p.add_run(str(value))

    doc.add_paragraph().paragraph_format.space_after = Pt(0)


def title_line(text, bold=False, size=14):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.line_spacing = 1.5
    r = p.add_run(text)
    r.bold = bold
    r.font.size = Pt(size)
    return p


def empty_lines(count):
    for _ in range(count):
        p = doc.add_paragraph()
        p.paragraph_format.first_line_indent = Cm(0)


# ---------------------------------------------------------------------------
# Титульный лист
# ---------------------------------------------------------------------------
title_line("АКАДЕМИЯ УПРАВЛЕНИЯ ПРИ ПРЕЗИДЕНТЕ РЕСПУБЛИКИ БЕЛАРУСЬ", size=12.5)
title_line("Институт управленческих кадров")
title_line("Кафедра управления информационными ресурсами")
title_line("Учебная дисциплина «Web-технологии»")
empty_lines(7)
title_line("ОТЧЁТ", bold=True)
title_line("по лабораторной работе № 8", bold=True)
title_line("«Подключение PostgreSQL к приложению Razor Pages", bold=True)
title_line("с использованием Entity Framework Core»", bold=True)
empty_lines(6)

for label, value in (("Студент УИР-1", "Д. А. Осташевская"),
                     ("Преподаватель", "И. А. Юрча")):
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.tab_stops.add_tab_stop(BODY_WIDTH, WD_TAB_ALIGNMENT.RIGHT)
    p.add_run(label + "\t" + value)

empty_lines(5)
title_line("Минск 2026")

# ---------------------------------------------------------------------------
# Введение
# ---------------------------------------------------------------------------
intro = para(lead="Цель работы: ",
             text="подключить приложение Razor Pages, разработанное в лабораторной "
                  "работе WT-5, к базе данных PostgreSQL с использованием Entity "
                  "Framework Core: создать AppDbContext, настроить Code First, "
                  "сформировать и применить миграции, заменить хранение данных "
                  "в памяти на PostgreSQL, реализовать CRUD-операции и поиск, "
                  "изменить модель данных и обновить структуру базы, запустить "
                  "приложение в Docker и подготовить публикацию на Render.")
intro.paragraph_format.page_break_before = True

para(lead="Предметная область: ",
     text="вариант 12 — «Складской учёт». Основная сущность — Product (товар "
          "на складе). Предметная область и структура страниц перенесены из WT-5 "
          "без изменения: сохранены наименование, артикул, категория, поставщик, "
          "количество, цена, описание, признак доступности и дата поступления.")

para(lead="Исходный проект: ",
     text="wt-lab5-5razor-ostashevskaya. Проект скопирован в "
          "wt-lab8-8razor-postgresql-ostashevskaya; класс Data/ProductStore.cs "
          "удалён, все обращения к данным переведены на AppDbContext. Приложение "
          "использует .NET 8, ASP.NET Core Razor Pages, Entity Framework Core "
          "8.0.11, провайдер Npgsql.EntityFrameworkCore.PostgreSQL 8.0.11 "
          "и PostgreSQL 16.")

# ---------------------------------------------------------------------------
# 1. Структура
# ---------------------------------------------------------------------------
h("1. Структура проекта")
para("В проекте сохранены каталоги Models, Pages и wwwroot, добавлены каталоги "
     "Data (контекст базы данных) и Migrations (миграции EF Core). Файл "
     "ProductStore.cs, который в WT-5 хранил товары в статическом списке, удалён. "
     "Структура проекта показана на рисунке 1, внешний вид главной страницы — "
     "на рисунке 2.")
add_figure("term-00-structure.png", "Рисунок 1 – Структура проекта WT-8")
add_figure("01-home.png", "Рисунок 2 – Главная страница приложения после перехода на PostgreSQL")

# ---------------------------------------------------------------------------
# 2. Подключение
# ---------------------------------------------------------------------------
h("2. Подключение PostgreSQL и Entity Framework Core")
para("В проект добавлены провайдер EF Core для PostgreSQL и пакет средств "
     "проектирования, необходимый для создания миграций. Версии пакетов "
     "согласованы с EF Core 8.0.11, входящим в состав .NET 8. Установленный "
     "инструмент dotnet-ef показан на рисунке 3.")
add_code("""dotnet add package Npgsql.EntityFrameworkCore.PostgreSQL --version 8.0.11
dotnet add package Microsoft.EntityFrameworkCore.Design --version 8.0.11
dotnet tool update --global dotnet-ef""")
add_figure("term-01-ef-version.png", "Рисунок 3 – Проверка установки инструмента dotnet-ef")

para("Для локальной разработки запущен контейнер PostgreSQL 16 и создана база "
     "данных wt_lab8. Параметры подключения приведены в таблице 1. Пароль "
     "в отчёте заменён на «***», а файл appsettings.Development.json добавлен "
     "в .gitignore и не попадает в GitHub.")
add_table(
    "Таблица 1 – Параметры подключения к PostgreSQL",
    ["Параметр", "Значение"],
    [
        ["Host", "localhost"],
        ["Port", "5432"],
        ["Database", "wt_lab8"],
        ["Username", "postgres"],
        ["Password", "*** (хранится только локально)"],
        ["СУБД", "PostgreSQL 16"],
    ],
    widths=[5.0, 11.5],
)
add_code("""{
  "ConnectionStrings": {
    "DefaultConnection":
      "Host=localhost;Port=5432;Database=wt_lab8;Username=postgres;Password=***"
  }
}""")
para("В Program.cs строка подключения читается из конфигурации. Если задана "
     "переменная окружения DATABASE_URL (Render), она разбирается через System.Uri "
     "и преобразуется в строку подключения Npgsql. Затем AppDbContext "
     "регистрируется в контейнере зависимостей через AddDbContext и UseNpgsql. "
     "Код подключения показан на рисунке 4.")
add_figure("code-01-program.png",
           "Рисунок 4 – Чтение строки подключения и регистрация AppDbContext в Program.cs")

# ---------------------------------------------------------------------------
# 3. Модель и DbContext
# ---------------------------------------------------------------------------
h("3. Модель Product и AppDbContext")
para("Модель Product содержит первичный ключ и одиннадцать сохраняемых свойств. "
     "Вычисляемое свойство TotalValue (цена × количество) помечено атрибутом "
     "[NotMapped] и в таблицу базы данных не сохраняется. Ограничения длины строк "
     "и диапазоны значений заданы атрибутами DataAnnotations. Модель показана "
     "на рисунке 5, её свойства — в таблице 2.")
add_figure("code-05-model.png", "Рисунок 5 – Модель Product с атрибутами валидации")
add_table(
    "Таблица 2 – Свойства модели Product",
    ["Свойство", "Тип", "Назначение и ограничение"],
    [
        ["Id", "int", "Первичный ключ, генерируется базой данных"],
        ["Name", "string", "Наименование, обязательно, до 100 символов"],
        ["Sku", "string", "Артикул, обязателен, до 20 символов, уникальный индекс"],
        ["Category", "string", "Категория, обязательна, до 50 символов"],
        ["Supplier", "string", "Поставщик, обязателен, до 100 символов"],
        ["Quantity", "int", "Количество на складе, от 0 до 100 000"],
        ["Price", "decimal", "Цена за единицу, numeric(12,2), от 0,01"],
        ["Description", "string", "Описание, до 300 символов"],
        ["IsAvailable", "bool", "Признак доступности к продаже"],
        ["ReceivedAt", "DateTime", "Дата поступления на склад"],
        ["TotalValue", "decimal", "Вычисляемое свойство, [NotMapped]"],
    ],
    widths=[3.2, 3.0, 10.3],
)

para("AppDbContext наследуется от DbContext и содержит DbSet<Product> Products. "
     "В OnModelCreating заданы имя таблицы Products, первичный ключ, точность "
     "decimal(12,2), уникальный индекс по артикулу и начальные данные через HasData. "
     "Именно C#-модель является источником схемы базы данных: EF Core сравнивает "
     "текущую модель со снимком предыдущей миграции и формирует изменения.")
add_figure("code-03-dbcontext.png", "Рисунок 6 – AppDbContext и конфигурация модели")
add_figure("code-04-dbcontext-seed.png",
           "Рисунок 7 – Начальные данные товаров через HasData")

# ---------------------------------------------------------------------------
# 4. Миграции
# ---------------------------------------------------------------------------
h("4. Первая миграция и структура базы данных")
para("Первая миграция InitialCreate создана командой dotnet ef migrations add "
     "InitialCreate и применена командой dotnet ef database update. EF Core "
     "сформировал SQL для создания таблицы Products, уникального индекса "
     "IX_Products_Sku и служебной таблицы __EFMigrationsHistory. Фрагмент "
     "миграции показан на рисунке 8, список миграций — на рисунке 9.")
add_code("""dotnet ef migrations add InitialCreate
dotnet ef database update
dotnet ef migrations list""")
add_figure("code-10-initial-migration.png",
           "Рисунок 8 – Миграция InitialCreate: создание таблицы Products")
add_figure("term-02-migrations-list.png",
           "Рисунок 9 – Список миграций проекта")
para("Применение первой миграции к чистой базе данных показано на рисунке 10. "
     "Для наглядности использована контрольная база wt_lab8_initial; рабочая база "
     "wt_lab8 прошла те же шаги. После обновления в ней появились таблицы Products "
     "и __EFMigrationsHistory (рисунок 11).")
add_figure("term-03-database-update.png",
           "Рисунок 10 – Выполнение dotnet ef database update")
add_figure("term-04-psql-tables.png",
           "Рисунок 11 – Таблицы Products и __EFMigrationsHistory в PostgreSQL")
para("Структура таблицы Products до добавления описания показана на рисунке 12. "
     "Первичный ключ Id генерируется базой данных, для артикула создан уникальный "
     "индекс, цена хранится в numeric(12,2). Служебная таблица "
     "__EFMigrationsHistory хранит идентификаторы применённых миграций и версию "
     "EF Core (рисунок 13).")
add_figure("term-06-psql-initial-columns.png",
           "Рисунок 12 – Структура таблицы Products после InitialCreate")
add_figure("term-07-psql-history.png",
           "Рисунок 13 – Содержимое таблицы __EFMigrationsHistory")

# ---------------------------------------------------------------------------
# 5. Переход на EF Core
# ---------------------------------------------------------------------------
h("5. Переход с ProductStore на AppDbContext")
para("Файл Data/ProductStore.cs удалён. Страницы получают AppDbContext через "
     "внедрение зависимостей в конструктор PageModel. Каталог загружает товары "
     "асинхронно методами AsNoTracking, OrderBy и ToListAsync; карточка товара "
     "и страницы изменения и удаления используют FindAsync и FirstOrDefaultAsync. "
     "Главная страница также получает данные из PostgreSQL и вычисляет сводные "
     "показатели по загруженному списку. Код PageModel каталога показан на рисунке 14.")
add_figure("code-06-index-page.png",
           "Рисунок 14 – Загрузка каталога и поиск через AppDbContext")
para("Каталог товаров после перехода на PostgreSQL показан на рисунке 15. "
     "Данные загружаются из таблицы Products, а не из статического списка: "
     "после перезапуска приложения товары сохраняются.")
add_figure("02-catalog.png", "Рисунок 15 – Каталог товаров, загруженный из PostgreSQL")

# ---------------------------------------------------------------------------
# 6. CRUD
# ---------------------------------------------------------------------------
h("6. CRUD-операции")
para("Все операции выполняются через AppDbContext. При создании товара "
     "используется DbSet.Add и SaveChangesAsync, при изменении — загрузка "
     "сущности через FindAsync, изменение свойств и SaveChangesAsync, при удалении — "
     "DbSet.Remove и SaveChangesAsync. Дополнительно проверяется уникальность "
     "артикула. Код обработчиков создания, изменения и удаления показан на "
     "рисунках 16–18.")
add_figure("code-07-create.png", "Рисунок 16 – Обработчик создания товара")
add_figure("code-08-edit.png", "Рисунок 17 – Обработчик редактирования товара")
add_figure("code-09-delete.png", "Рисунок 18 – Обработчик удаления товара")

para("Проверка CRUD выполнена через веб-интерфейс. На рисунке 19 показана "
     "заполненная форма создания товара «Клавиатура Logitech K120» с ценой 39,90 BYN "
     "(цена принимается и с запятой, и с точкой). После сохранения товар появился "
     "в каталоге с идентификатором 7 (рисунок 20), а его карточка открывается "
     "по ссылке «Подробнее».")
add_figure("03-create-filled.png", "Рисунок 19 – Создание товара")
add_figure("04-catalog-after-create.png",
           "Рисунок 20 – Каталог после создания товара")
add_figure("05-details-after-create.png",
           "Рисунок 21 – Карточка созданного товара")

para("Затем товар отредактирован: количество изменено с 25 до 30 шт., цена — "
     "с 39,90 до 42,50 BYN, описание обновлено. Форма редактирования показана "
     "на рисунке 22, результат сохранения — на рисунке 23. Изменения сохранились "
     "в PostgreSQL и отображаются после перехода на страницу деталей.")
add_figure("06-edit-filled.png", "Рисунок 22 – Редактирование товара")
add_figure("07-details-after-edit.png",
           "Рисунок 23 – Результат редактирования")

para("Удаление выполняется с подтверждением (рисунок 24). После нажатия кнопки "
     "«Удалить» запись удаляется из таблицы Products, и каталог снова содержит "
     "шесть исходных товаров (рисунок 25).")
add_figure("08-delete-confirm.png", "Рисунок 24 – Подтверждение удаления товара")
add_figure("09-catalog-after-delete.png",
           "Рисунок 25 – Каталог после удаления товара")

# ---------------------------------------------------------------------------
# 7. Поиск
# ---------------------------------------------------------------------------
h("7. Поиск товаров")
para("В PageModel каталога добавлено свойство Search с атрибутом "
     "[BindProperty(SupportsGet = true)]. Если строка поиска не пуста, LINQ-запрос "
     "дополняется условием Where: наименование или артикул содержит введённый "
     "фрагмент. Для PostgreSQL используется EF.Functions.ILike, поэтому поиск "
     "не зависит от регистра. В представление добавлена форма метода GET.")
add_code("""[BindProperty(SupportsGet = true)]
public string? Search { get; set; }

var query = _context.Products.AsNoTracking().AsQueryable();

if (!string.IsNullOrWhiteSpace(Search))
{
    var pattern = Search.Trim();
    query = query.Where(product =>
        EF.Functions.ILike(product.Name, $"%{pattern}%") ||
        EF.Functions.ILike(product.Sku, $"%{pattern}%"));
}

Products = await query.OrderBy(product => product.Name).ToListAsync();""")
para("Поиск по слову «мышь» возвращает одну позицию (рисунок 26), поиск "
     "по фрагменту артикула «SKU-100» — три позиции (рисунок 27).")
add_figure("10-search.png", "Рисунок 26 – Поиск по наименованию товара")
add_figure("11-search-sku.png", "Рисунок 27 – Поиск по артикулу")

# ---------------------------------------------------------------------------
# 8. Изменение модели
# ---------------------------------------------------------------------------
h("8. Изменение модели и миграция AddProductDescription")
para("После первой миграции модель была изменена: свойство Description, которое "
     "в WT-5 хранилось только в памяти, добавлено в таблицу Products. Для изменения "
     "схемы создана вторая миграция AddProductDescription; таблица PostgreSQL "
     "вручную не изменялась. Миграция добавляет столбец Description с ограничением "
     "NOT NULL и значением по умолчанию, поэтому существующие записи не теряются. "
     "Код миграции показан на рисунке 28, применение — на рисунке 29.")
add_code("""public string Description { get; set; } = string.Empty;

dotnet ef migrations add AddProductDescription
dotnet ef database update""")
add_figure("code-11-description-migration.png",
           "Рисунок 28 – Миграция AddProductDescription")
add_figure("term-09-description-update.png",
           "Рисунок 29 – Применение миграции AddProductDescription")
para("Обновлённая структура таблицы Products показана на рисунке 30: в конце "
     "списка столбцов появился Description типа character varying(300). "
     "Ранее созданные записи сохранились, их количество и идентификаторы "
     "не изменились (рисунок 31).")
add_figure("term-05-psql-columns.png",
           "Рисунок 30 – Структура таблицы Products после миграции")
add_figure("term-08-psql-products.png",
           "Рисунок 31 – Данные таблицы Products после изменения модели")

# ---------------------------------------------------------------------------
# 9. Docker
# ---------------------------------------------------------------------------
h("9. Запуск в Docker")
para("Для публикации подготовлен многоэтапный Dockerfile. На этапе build "
     "используется образ SDK .NET 8: выполняются restore и publish. На этапе "
     "final используется образ ASP.NET Core 8, в который копируется только "
     "опубликованное приложение. Контейнер слушает порт 10000; в Program.cs "
     "порт берётся из переменной PORT, которую передаёт Render.")
add_figure("code-12-dockerfile.png", "Рисунок 32 – Dockerfile проекта")
para("Образ собран командой docker build (рисунок 33). Контейнер запущен "
     "с переменной DATABASE_URL, указывающей на PostgreSQL; приложение "
     "подключилось к базе, применило миграции и открыло каталог. Запущенный "
     "контейнер показан на рисунке 34, работа приложения в контейнере — "
     "на рисунке 35.")
add_code("""docker build -t wt-lab8-8razor-postgresql .
docker run -p 10000:10000 \\
  -e DATABASE_URL="postgres://user:password@host:5432/wt_lab8" \\
  wt-lab8-8razor-postgresql""")
add_figure("term-10-docker-build.png", "Рисунок 33 – Сборка Docker-образа")
add_figure("term-11-docker-ps.png", "Рисунок 34 – Запущенный контейнер")
add_figure("12-docker-app.png",
           "Рисунок 35 – Приложение, запущенное в Docker и работающее с PostgreSQL")

# ---------------------------------------------------------------------------
# 10. GitHub и Render
# ---------------------------------------------------------------------------
h("10. GitHub и подготовка публикации на Render")
para("Проект загружен в GitHub-репозиторий. В репозитории есть Dockerfile, "
     "render.yaml и пример строки подключения без пароля; реальный пароль "
     "в Git не добавлен. Для Render подготовлен файл render.yaml: он описывает "
     "Web Service с runtime Docker и управляемый PostgreSQL, а строка подключения "
     "передаётся в приложение через переменную DATABASE_URL. Конфигурация "
     "показана на рисунке 36.")
add_figure("code-13-render.png", "Рисунок 36 – Конфигурация Render: Web Service и PostgreSQL")
para("При запуске приложение автоматически применяет миграции: создаёт область "
     "зависимостей, получает AppDbContext и вызывает db.Database.Migrate(). "
     "Тот же код работает и на Render, поэтому после подключения репозитория "
     "таблицы Products и __EFMigrationsHistory создаются без ручного выполнения SQL. "
     "Фрагмент Program.cs показан на рисунке 37.")
add_figure("code-02-program-migrate.png",
           "Рисунок 37 – Автоматическое применение миграций при запуске")
para(lead="Ссылка на GitHub-репозиторий: ", text=GITHUB_URL)
if RENDER_URL:
    para(lead="Ссылка на опубликованное приложение: ", text=RENDER_URL)
    para("После публикации приложение открывается по указанному адресу, работает "
         "с удалённой базой PostgreSQL и сохраняет данные между перезапусками.")
else:
    para("Публикация на Render выполняется подключением репозитория к Web Service "
         "с runtime Docker. Для автоматического создания Web Service и базы "
         "подготовлена ссылка на Blueprint:")
    para(lead="Blueprint Render: ", text=BLUEPRINT_URL)
    para("После авторизации на Render и подтверждения плана Free создаются "
         "PostgreSQL и Web Service, а адрес приложения вида "
         "https://wt-lab8-8razor-postgresql-ostashevskaya.onrender.com "
         "добавляется в отчёт. В текущей версии отчёта подтверждена работа "
         "приложения в Docker с PostgreSQL; публичный адрес Render требует "
         "доступа к аккаунту Render.")

# ---------------------------------------------------------------------------
# 11. Проверка
# ---------------------------------------------------------------------------
h("11. Результаты проверки")
para("Проверка выполнялась по локально запущенному приложению и базе wt_lab8. "
     "Все операции CRUD, поиск и миграции отработали без ошибок. Результаты "
     "сведены в таблицу 3.")
add_table(
    "Таблица 3 – Результаты проверки приложения",
    ["Проверка", "Действие", "Результат"],
    [
        ["Чтение", "GET /Products", "Список из 6 товаров загружен из PostgreSQL"],
        ["Создание", "POST /Products/Create", "Товар добавлен, Id = 7, запись появилась в таблице"],
        ["Чтение карточки", "GET /Products/Details?id=7", "Карточка созданного товара открыта"],
        ["Изменение", "POST /Products/Edit?id=7", "Цена 42,50 BYN, количество 30 шт. сохранены"],
        ["Удаление", "POST /Products/Delete?id=7", "Запись удалена, в каталоге снова 6 товаров"],
        ["Поиск по названию", "GET /Products?Search=мышь", "Найдена 1 позиция"],
        ["Поиск по артикулу", "GET /Products?Search=SKU-100", "Найдено 3 позиции"],
        ["Миграция 1", "dotnet ef database update InitialCreate", "Созданы Products и __EFMigrationsHistory"],
        ["Миграция 2", "dotnet ef database update", "Добавлен столбец Description, данные сохранены"],
        ["Docker", "docker run с DATABASE_URL", "Приложение открылось и работает с PostgreSQL"],
    ],
    widths=[4.0, 6.2, 6.3],
)
para("После перезапуска приложения данные сохраняются, поскольку они находятся "
     "в PostgreSQL, а не в памяти процесса. Изменение модели и применение второй "
     "миграции не привели к потере ранее созданных записей: в таблице Products "
     "остались те же шесть товаров, а новый столбец заполнился значением по умолчанию.")

# ---------------------------------------------------------------------------
# Вывод
# ---------------------------------------------------------------------------
h("Вывод")
para("В ходе лабораторной работы приложение WT-5 переведено с хранения данных "
     "в памяти на PostgreSQL и Entity Framework Core. Созданы модель Product "
     "и AppDbContext, настроены строка подключения и провайдер Npgsql, "
     "сформированы и применены миграции InitialCreate и AddProductDescription. "
     "Хранилище ProductStore удалено; все операции чтения, создания, изменения "
     "и удаления выполняются через DbContext и SaveChangesAsync. Реализован поиск "
     "по наименованию и артикулу с использованием LINQ и EF.Functions.ILike. "
     "Изменение модели и новая миграция обновили существующую базу без потери "
     "данных, а db.Database.Migrate() автоматически применяет миграции при запуске. "
     "Приложение собрано в Docker-образ и проверено в контейнере с PostgreSQL; "
     "подготовлены Dockerfile, render.yaml и конфигурация DATABASE_URL для Render. "
     "В результате освоены Code First, миграции, CRUD, поиск и публикация "
     "приложения с PostgreSQL.")

# ---------------------------------------------------------------------------
# Сохранение
# ---------------------------------------------------------------------------
out_repo = REPORT_DIR / "wt-lab8-ostashevskaya.docx"
out_folder = BASE_DIR / "wt-lab8-ostashevskaya.docx"
out_desktop = Path.home() / "Desktop" / "wt-lab8-ostashevskaya-21.docx"
doc.save(out_repo)
doc.save(out_folder)
doc.save(out_desktop)
print(out_repo)
print(out_folder)
print(out_desktop)
