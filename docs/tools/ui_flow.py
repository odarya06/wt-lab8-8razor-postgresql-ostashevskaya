#!/usr/bin/env python3
"""Сценарий съёмки интерфейса приложения WT-8 для отчёта."""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cdp_shot import Chrome

BASE = "http://localhost:10000"
OUT = Path(__file__).resolve().parents[1] / "screenshots"
OUT.mkdir(parents=True, exist_ok=True)

SET_VALUE = """
function setValue(selector, value) {
  const element = document.querySelector(selector);
  if (!element) { throw new Error('Не найден элемент ' + selector); }
  if (element.type === 'checkbox') {
    element.checked = value;
  } else {
    element.value = value;
  }
  element.dispatchEvent(new Event('input', { bubbles: true }));
  element.dispatchEvent(new Event('change', { bubbles: true }));
}
"""


def fill_product(chrome, values):
    script = SET_VALUE + "".join(
        f"setValue({selector!r}, {value!r});\n" for selector, value in values
    )
    chrome.evaluate(script)


def submit_and_wait(chrome):
    chrome.evaluate("document.querySelector('form').requestSubmit();")
    time.sleep(1.8)
    chrome.wait_ready()


def main():
    chrome = Chrome()
    try:
        chrome.open(BASE + "/")
        chrome.screenshot(str(OUT / "01-home.png"), full=True)

        chrome.open(BASE + "/Products")
        chrome.screenshot(str(OUT / "02-catalog.png"), full=True)

        chrome.open(BASE + "/Products/Create")
        fill_product(chrome, [
            ("#Product_Name", "Клавиатура Logitech K120"),
            ("#Product_Sku", "SKU-1004"),
            ("#Product_Category", "Аксессуары"),
            ("#Product_Supplier", "ООО «ТехноСнаб»"),
            ("#Product_Quantity", "25"),
            ("#Product_Price", "39,90"),
            ("#Product_ReceivedAt", "2026-12-02"),
            ("#Product_Description",
             "Проводная клавиатура с раскладкой BY, влагозащищённая мембрана и прочный корпус."),
            ("#Product_IsAvailable", True),
        ])
        chrome.screenshot(str(OUT / "03-create-filled.png"), full=True)
        submit_and_wait(chrome)
        chrome.screenshot(str(OUT / "04-catalog-after-create.png"), full=True)

        # Найти созданный товар и открыть его карточку.
        product_url = BASE + "/Products/Details?id=7"
        chrome.open(product_url)
        chrome.screenshot(str(OUT / "05-details-after-create.png"), full=True)

        chrome.open(BASE + "/Products/Edit?id=7")
        fill_product(chrome, [
            ("#Product_Quantity", "30"),
            ("#Product_Price", "42,50"),
            ("#Product_Description",
             "Обновлено: проводная клавиатура с раскладкой BY, 30 шт. на складе."),
        ])
        chrome.screenshot(str(OUT / "06-edit-filled.png"), full=True)
        submit_and_wait(chrome)
        chrome.screenshot(str(OUT / "07-details-after-edit.png"), full=True)

        chrome.open(BASE + "/Products/Delete?id=7")
        chrome.screenshot(str(OUT / "08-delete-confirm.png"), full=True)
        submit_and_wait(chrome)
        chrome.screenshot(str(OUT / "09-catalog-after-delete.png"), full=True)

        chrome.open(BASE + "/Products?Search=мышь")
        chrome.screenshot(str(OUT / "10-search.png"), full=True)

        chrome.open(BASE + "/Products?Search=SKU-100")
        chrome.screenshot(str(OUT / "11-search-sku.png"), full=True)

        print("Готово:", OUT)
    finally:
        chrome.close()


if __name__ == "__main__":
    main()
