#!/usr/bin/env python3
"""
Recipe-Based Shopping Script

Shop for fitness recipes on Perekrestok.
Select recipes -> get ingredients -> add to cart.

Usage:
    python smart_shop.py                    # Interactive recipe selection
    python smart_shop.py --recipe 1 2 3     # Select recipes by number
    python smart_shop.py --all              # All recipes
    python smart_shop.py --list             # List all recipes
"""

import argparse
import sys
import time

sys.path.insert(0, '.')
from agents import BrowserAgent
from recipes import (
    RECIPES,
    get_shopping_list,
    print_recipes_menu,
)


# Keywords for non-healthy products to filter out from search results
NON_HEALTHY_KEYWORDS = [
    "чипсы", "крекер", "сухарик", "снек",
    "круассан", "булочка", "пончик", "донат", "кекс", "выпечка",
    "печенье", "вафли", "торт", "пирожное", "десерт", "мороженое",
    "конфет", "шоколад", "карамель", "зефир",
    "колбас", "сосиск", "ветчина", "бекон", "копчён",
    "майонез", "кетчуп",
    "готов", "полуфабрикат", "в кляре",
    "глазир", "в шоколаде", "сладк",
    "газиров", "лимонад", "кола",
]


def is_healthy_product(title: str) -> bool:
    """Check if product is healthy (not junk food)"""
    title_lower = title.lower()
    for keyword in NON_HEALTHY_KEYWORDS:
        if keyword in title_lower:
            return False
    return True


def find_healthy_product(products):
    """Find first healthy product from search results"""
    for p in products:
        if is_healthy_product(p.title):
            return p
    return None


def select_recipes_interactive() -> list:
    """Interactive recipe selection"""
    print_recipes_menu()

    print("\nВведите номера рецептов через пробел (например: 1 3 5)")
    print("Или 'all' для всех рецептов, 'q' для выхода")

    choice = input("\nВаш выбор: ").strip().lower()

    if choice == 'q':
        return []
    if choice == 'all':
        return RECIPES

    try:
        numbers = [int(x) for x in choice.split()]
        selected = []
        for num in numbers:
            if 1 <= num <= len(RECIPES):
                selected.append(RECIPES[num - 1])
            else:
                print(f"  Рецепт {num} не найден")
        return selected
    except ValueError:
        print("Неверный ввод")
        return []


def main():
    parser = argparse.ArgumentParser(description="Recipe-Based Shopping for Perekrestok")
    parser.add_argument(
        "--recipe", "-r",
        type=int,
        nargs="+",
        help="Recipe numbers to shop for (e.g., -r 1 3 5)",
    )
    parser.add_argument(
        "--all", "-a",
        action="store_true",
        help="Shop for all recipes",
    )
    parser.add_argument(
        "--list", "-l",
        action="store_true",
        help="List all available recipes and exit",
    )
    args = parser.parse_args()

    # List recipes and exit
    if args.list:
        print_recipes_menu()
        return

    # Select recipes
    if args.all:
        selected_recipes = RECIPES
    elif args.recipe:
        selected_recipes = []
        for num in args.recipe:
            if 1 <= num <= len(RECIPES):
                selected_recipes.append(RECIPES[num - 1])
            else:
                print(f"Recipe {num} not found")
    else:
        selected_recipes = select_recipes_interactive()

    if not selected_recipes:
        print("No recipes selected. Exiting.")
        return

    # Get shopping list
    recipe_ids = [r.id for r in selected_recipes]
    shopping_list = get_shopping_list(recipe_ids)

    # Print summary
    print("\n" + "=" * 60)
    print("SHOPPING LIST")
    print("=" * 60)

    print(f"\nВыбранные рецепты ({len(selected_recipes)}):")
    for r in selected_recipes:
        print(f"  - {r.name}")

    print(f"\nПродукты для покупки ({len(shopping_list)}):")
    for ing in shopping_list:
        print(f"  - {ing.name} ({ing.quantity})")

    print("\n" + "=" * 60)
    input("Нажмите Enter для начала покупок...")

    # Shopping
    added = []
    not_found = []
    errors = []

    with BrowserAgent(headless=False) as agent:
        if not agent.navigate_to_home():
            print("Failed to open Perekrestok")
            sys.exit(1)

        time.sleep(3)

        for idx, ingredient in enumerate(shopping_list, 1):
            print(f"\n[{idx}/{len(shopping_list)}] {ingredient.name}")
            print(f"  Поиск: '{ingredient.search_query}'")
            sys.stdout.flush()

            result = agent.search_product(ingredient.search_query)
            time.sleep(1)

            if not result.found or not result.products:
                print("  Не найдено")
                not_found.append(ingredient.name)
                continue

            # Find healthy product
            product = find_healthy_product(result.products[:10])

            if not product:
                print("  Нет подходящих продуктов")
                not_found.append(ingredient.name)
                continue

            print(f"  Найден: {product.title[:50]}...")

            # Add to cart
            success = agent.add_to_cart_from_search(product, 1)
            if not success:
                success = agent.add_to_cart_from_product_page(product, 1)

            if success:
                added.append({"name": ingredient.name, "product": product.title[:50]})
                print("  Добавлено в корзину")
            else:
                errors.append(ingredient.name)
                print("  Ошибка добавления")

            sys.stdout.flush()
            time.sleep(1.5)

        # Report
        print("\n" + "=" * 60)
        print("REPORT")
        print("=" * 60)

        print(f"\nДобавлено ({len(added)}):")
        for item in added:
            print(f"  + {item['name']} -> {item['product']}")

        if not_found:
            print(f"\nНе найдено ({len(not_found)}):")
            for item in not_found:
                print(f"  - {item}")

        if errors:
            print(f"\nОшибки ({len(errors)}):")
            for item in errors:
                print(f"  ! {item}")

        print(f"\nИтого: {len(added)} добавлено, {len(not_found)} не найдено, {len(errors)} ошибок")
        print("\nБраузер открыт для оформления заказа.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nCancelled")
    except Exception as e:
        print(f"\n\nError: {e}")
        import traceback
        traceback.print_exc()
