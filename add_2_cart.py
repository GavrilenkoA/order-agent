from playwright.sync_api import sync_playwright, Page
import time
import re
import json
from pathlib import Path

BASE_URL = "https://www.perekrestok.ru"
USER_DATA_DIR = "./user_data"
PRODUCTS_FILE = "products.json"


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower()).strip()


def add_product_to_cart(page: Page, product: dict) -> bool:
    """
    Ищет и добавляет один продукт в корзину

    Args:
        page: Playwright Page объект
        product: Словарь с данными о продукте {"name": "...", "quantity": 1, "search_keywords": [...]}

    Returns:
        bool: True если товар добавлен успешно, False если нет
    """
    name = product.get("name", "")
    quantity = product.get("quantity", 1)
    keywords = product.get("search_keywords", [])

    # Формируем поисковый запрос
    search_query = f"{name} {product.get('weight', '')}"

    print(f"\n{'=' * 60}")
    print(f"🔍 Ищу: {name}")
    print(f"{'=' * 60}")

    try:
        # 1. Поиск
        search_input = page.locator("input[placeholder*='Поиск']").first
        search_input.click()
        search_input.fill("")  # Очищаем предыдущий запрос
        search_input.fill(search_query)
        search_input.press("Enter")

        time.sleep(3)  # Даём странице загрузиться

        # 2. Ждём результаты
        try:
            page.wait_for_load_state("networkidle", timeout=10_000)
        except Exception:
            pass

        print(f"📄 Страница поиска: {page.url}")

        # 3. Ищем товары
        products = None
        selectors = [
            ".product-card a",
            "a[href*='/product/']",
            "[data-testid*='product']",
            "article a",
            "[class*='product'] a",
        ]

        for selector in selectors:
            products = page.locator(selector)
            count = products.count()
            if count > 0:
                print(f"✅ Найдено {count} товаров")
                break

        if products is None or products.count() == 0:
            print(f"❌ Товары не найдены для '{name}'")
            return False

        count = products.count()
        target = None

        # 4. Ищем наиболее подходящий товар по ключевым словам
        for i in range(min(count, 20)):  # Проверяем только первые 20
            item = products.nth(i)
            try:
                title = item.inner_text(timeout=2000)
            except Exception:
                continue

            if not title:
                continue

            title_norm = normalize(title)

            # Проверяем совпадение по ключевым словам
            matches = sum(1 for kw in keywords if normalize(kw) in title_norm)

            if matches >= len(keywords) * 0.5:  # Совпадает хотя бы 50% ключевых слов
                target = item
                print(f"✅ Найден товар: {title}")
                break

        # Fallback — первый товар
        if target is None:
            target = products.first
            first_title = target.inner_text(timeout=2000)
            print(f"⚠️  Точное совпадение не найдено, беру первый: {first_title}")

        # 5. Добавляем в корзину прямо со страницы поиска
        try:
            # Получаем индекс найденного товара
            target_index = 0
            for i in range(count):
                item = products.nth(i)
                if item == target:
                    target_index = i
                    break

            # Ищем все карточки товаров
            product_cards = page.locator('.product-card, [class*="product"]').filter(has=page.locator('button'))

            # Берём нужную карточку
            card = product_cards.nth(target_index)

            # Ищем кнопку корзины на карточке
            add_button = card.locator('button[aria-label*="корзин"]').first
            add_button.wait_for(timeout=5_000, state='visible')
            add_button.click()
            print("🛒 Товар добавлен в корзину")
            time.sleep(1)

        except Exception as e:
            print(f"⚠️  Не удалось добавить со страницы поиска: {e}")
            print("Пробую открыть страницу товара...")

            # Альтернатива: открываем страницу товара
            try:
                target.click()
                time.sleep(1)
                add_button = page.locator('button[aria-label="В корзину"]')
                add_button.wait_for(timeout=5_000)
                add_button.click()
                print("🛒 Товар добавлен в корзину")
                time.sleep(0.5)
            except Exception as e2:
                print(f"❌ Не удалось добавить: {e2}")
                return False

        # 6. Устанавливаем нужное количество
        if quantity > 1:
            print(f"➕ Увеличиваю количество до {quantity}...")
            try:
                plus_button = page.locator('button[aria-label="Увеличить количество"]').first
                plus_button.wait_for(timeout=5_000, state='visible')

                for i in range(quantity - 1):
                    plus_button.click()
                    time.sleep(0.3)
                print(f"✅ Количество установлено: {quantity}")
            except Exception as e:
                print(f"⚠️  Не удалось увеличить количество: {e}")
                print("   Товар добавлен в количестве 1 шт.")

        print(f"✅ Успешно добавлен: {name}")
        return True

    except Exception as e:
        print(f"❌ Ошибка при обработке '{name}': {e}")
        return False


def run():
    # 1. Загружаем список продуктов из JSON
    products_path = Path(PRODUCTS_FILE)
    if not products_path.exists():
        print(f"❌ Файл {PRODUCTS_FILE} не найден!")
        print("Создайте файл products.json со списком продуктов")
        return

    try:
        with open(products_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            products_list = data.get("products", [])
    except Exception as e:
        print(f"❌ Ошибка чтения {PRODUCTS_FILE}: {e}")
        return

    if not products_list:
        print("❌ Список продуктов пуст!")
        return

    print(f"\n{'=' * 60}")
    print("🛒 ДОБАВЛЕНИЕ ТОВАРОВ В КОРЗИНУ")
    print(f"{'=' * 60}")
    print(f"Всего товаров к добавлению: {len(products_list)}")
    print(f"{'=' * 60}\n")

    # 2. Запускаем браузер
    with sync_playwright() as p:
        context = p.chromium.launch_persistent_context(
            USER_DATA_DIR,
            headless=False,
            viewport={"width": 1400, "height": 900},
        )

        page = context.pages[0] if context.pages else context.new_page()

        # 3. Открываем сайт
        page.goto(BASE_URL, timeout=60_000)

        # 🔐 ПАУЗА ДЛЯ РУЧНОГО ЛОГИНА
        print("\n⏸️  Залогинься на сайте (если нужно)")
        print("После авторизации нажми Enter чтобы начать добавление товаров...")
        input()

        # 4. Обрабатываем каждый продукт
        results = {
            "success": [],
            "failed": []
        }

        for idx, product in enumerate(products_list, 1):
            print(f"\n[{idx}/{len(products_list)}] Обрабатываю товар...")

            success = add_product_to_cart(page, product)

            if success:
                results["success"].append(product["name"])
            else:
                results["failed"].append(product["name"])

            # Небольшая пауза между товарами
            time.sleep(1)

        # 5. Выводим итоговый отчёт
        print(f"\n{'=' * 60}")
        print("📊 ИТОГОВЫЙ ОТЧЁТ")
        print(f"{'=' * 60}")
        print(f"✅ Успешно добавлено: {len(results['success'])}/{len(products_list)}")
        print(f"❌ Не удалось добавить: {len(results['failed'])}/{len(products_list)}")

        if results["success"]:
            print("\n✅ Добавлены в корзину:")
            for name in results["success"]:
                print(f"   • {name}")

        if results["failed"]:
            print("\n❌ Не удалось добавить:")
            for name in results["failed"]:
                print(f"   • {name}")

        print(f"\n{'=' * 60}")
        print("✅ Все товары обработаны!")
        input("Нажми Enter, когда захочешь закрыть браузер...")
        context.close()


if __name__ == "__main__":
    run()
