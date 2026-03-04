"""
Fitness Recipes Database

Top 10 simple fitness recipes with ingredients for shopping.
Each recipe includes: name, description, ingredients with quantities and search queries.
"""

from dataclasses import dataclass
from typing import List


@dataclass
class Ingredient:
    """Ingredient for a recipe"""
    name: str                    # Display name
    quantity: str                # e.g. "500g", "2 шт", "1 пучок"
    search_query: str            # Query for Perekrestok search
    category: str                # For validation (meat, dairy, vegetables, etc.)


@dataclass
class Recipe:
    """Fitness recipe"""
    id: str
    name: str
    description: str
    calories: int                # Approximate per serving
    protein: int                 # grams per serving
    prep_time: str               # e.g. "20 мин"
    servings: int
    ingredients: List[Ingredient]
    instructions: List[str]


# ============================================================================
# TOP 10 FITNESS RECIPES
# ============================================================================

RECIPES = [
    # 1. Куриная грудка с брокколи
    Recipe(
        id="chicken_broccoli",
        name="Куриная грудка с брокколи",
        description="Классика фитнес-питания: высокобелковое блюдо с овощами",
        calories=350,
        protein=45,
        prep_time="25 мин",
        servings=2,
        ingredients=[
            Ingredient("Куриная грудка", "500г", "куриная грудка охлажденная", "meat"),
            Ingredient("Брокколи", "400г", "брокколи свежая", "vegetables"),
            Ingredient("Оливковое масло", "2 ст.л.", "масло оливковое", "oils"),
            Ingredient("Чеснок", "3 зубчика", "чеснок", "vegetables"),
            Ingredient("Лимон", "1 шт", "лимон", "fruits"),
        ],
        instructions=[
            "Нарезать грудку на куски, посолить, поперчить",
            "Обжарить на оливковом масле 5-7 минут",
            "Добавить брокколи и чеснок, тушить 10 минут",
            "Сбрызнуть лимонным соком перед подачей",
        ],
    ),

    # 2. Омлет с овощами
    Recipe(
        id="veggie_omelette",
        name="Омлет с овощами",
        description="Быстрый белковый завтрак с витаминами",
        calories=280,
        protein=22,
        prep_time="10 мин",
        servings=1,
        ingredients=[
            Ingredient("Яйца", "3 шт", "яйца куриные С0", "eggs"),
            Ingredient("Помидоры", "1 шт", "помидоры", "vegetables"),
            Ingredient("Шпинат", "50г", "шпинат свежий", "vegetables"),
            Ingredient("Сыр", "30г", "сыр твердый", "dairy"),
        ],
        instructions=[
            "Взбить яйца с солью",
            "Нарезать помидоры кубиками",
            "Вылить яйца на сковороду, добавить помидоры и шпинат",
            "Посыпать тертым сыром, накрыть крышкой на 3 минуты",
        ],
    ),

    # 3. Греческий салат с курицей
    Recipe(
        id="greek_salad_chicken",
        name="Греческий салат с курицей",
        description="Легкий и сытный салат с белком",
        calories=320,
        protein=35,
        prep_time="20 мин",
        servings=2,
        ingredients=[
            Ingredient("Куриная грудка", "300г", "куриная грудка охлажденная", "meat"),
            Ingredient("Огурцы", "2 шт", "огурцы свежие", "vegetables"),
            Ingredient("Помидоры", "2 шт", "помидоры", "vegetables"),
            Ingredient("Перец болгарский", "1 шт", "перец болгарский", "vegetables"),
            Ingredient("Сыр фета", "100г", "сыр фета", "dairy"),
            Ingredient("Оливки", "50г", "оливки без косточки", "vegetables"),
            Ingredient("Оливковое масло", "2 ст.л.", "масло оливковое", "oils"),
        ],
        instructions=[
            "Отварить или запечь куриную грудку, нарезать кубиками",
            "Нарезать овощи крупными кубиками",
            "Смешать все ингредиенты",
            "Заправить оливковым маслом",
        ],
    ),

    # 4. Творог с ягодами и орехами
    Recipe(
        id="cottage_cheese_berries",
        name="Творог с ягодами и орехами",
        description="Идеальный перекус или завтрак: белок + полезные жиры",
        calories=300,
        protein=30,
        prep_time="5 мин",
        servings=1,
        ingredients=[
            Ingredient("Творог 5%", "200г", "творог 5%", "dairy"),
            Ingredient("Черника", "100г", "черника", "berries"),
            Ingredient("Миндаль", "30г", "миндаль", "nuts"),
            Ingredient("Мед", "1 ч.л.", "мед натуральный", "other"),
        ],
        instructions=[
            "Выложить творог в миску",
            "Добавить ягоды сверху",
            "Посыпать орехами",
            "Полить медом по желанию",
        ],
    ),

    # 5. Лосось с овощами на пару
    Recipe(
        id="steamed_salmon",
        name="Лосось с овощами на пару",
        description="Омега-3 и белок в одном блюде",
        calories=400,
        protein=40,
        prep_time="30 мин",
        servings=2,
        ingredients=[
            Ingredient("Лосось филе", "400г", "лосось филе охлажденный", "fish"),
            Ingredient("Стручковая фасоль", "200г", "фасоль стручковая", "vegetables"),
            Ingredient("Морковь", "2 шт", "морковь", "vegetables"),
            Ingredient("Лимон", "1 шт", "лимон", "fruits"),
            Ingredient("Укроп", "1 пучок", "укроп свежий", "vegetables"),
        ],
        instructions=[
            "Нарезать лосось на порции, посолить",
            "Выложить рыбу и овощи в пароварку",
            "Готовить 15-20 минут",
            "Подавать с лимоном и укропом",
        ],
    ),

    # 6. Гречка с индейкой
    Recipe(
        id="buckwheat_turkey",
        name="Гречка с индейкой",
        description="Сытный обед с медленными углеводами и белком",
        calories=380,
        protein=38,
        prep_time="35 мин",
        servings=2,
        ingredients=[
            Ingredient("Филе индейки", "400г", "филе индейки охлажденное", "meat"),
            Ingredient("Гречка", "200г", "гречка ядрица", "grains"),
            Ingredient("Лук репчатый", "1 шт", "лук репчатый", "vegetables"),
            Ingredient("Морковь", "1 шт", "морковь", "vegetables"),
            Ingredient("Оливковое масло", "1 ст.л.", "масло оливковое", "oils"),
        ],
        instructions=[
            "Нарезать индейку кубиками, обжарить",
            "Добавить лук и морковь, тушить 5 минут",
            "Засыпать гречку, залить водой 1:2",
            "Варить под крышкой 20 минут",
        ],
    ),

    # 7. Овсянка с бананом и арахисовой пастой
    Recipe(
        id="oatmeal_banana",
        name="Овсянка с бананом и арахисовой пастой",
        description="Энергетический завтрак перед тренировкой",
        calories=420,
        protein=15,
        prep_time="10 мин",
        servings=1,
        ingredients=[
            Ingredient("Овсяные хлопья", "80г", "хлопья овсяные", "grains"),
            Ingredient("Банан", "1 шт", "бананы", "fruits"),
            Ingredient("Арахисовая паста", "2 ст.л.", "арахисовая паста", "nuts"),
            Ingredient("Молоко", "200мл", "молоко 2.5%", "dairy"),
        ],
        instructions=[
            "Сварить овсянку на молоке",
            "Нарезать банан кружочками",
            "Добавить банан и арахисовую пасту",
            "Перемешать",
        ],
    ),

    # 8. Салат с тунцом и яйцом
    Recipe(
        id="tuna_egg_salad",
        name="Салат с тунцом и яйцом",
        description="Быстрый высокобелковый обед",
        calories=290,
        protein=35,
        prep_time="15 мин",
        servings=1,
        ingredients=[
            Ingredient("Тунец консервированный", "1 банка", "тунец в собственном соку", "fish"),
            Ingredient("Яйца", "2 шт", "яйца куриные С0", "eggs"),
            Ingredient("Огурец", "1 шт", "огурцы свежие", "vegetables"),
            Ingredient("Листья салата", "100г", "салат листовой", "vegetables"),
            Ingredient("Оливковое масло", "1 ст.л.", "масло оливковое", "oils"),
        ],
        instructions=[
            "Отварить яйца вкрутую, нарезать",
            "Слить жидкость из тунца",
            "Нарезать огурец",
            "Смешать все на листьях салата, заправить маслом",
        ],
    ),

    # 9. Куриные котлеты на пару
    Recipe(
        id="chicken_cutlets",
        name="Куриные котлеты на пару",
        description="Диетическое блюдо без масла",
        calories=250,
        protein=40,
        prep_time="30 мин",
        servings=4,
        ingredients=[
            Ingredient("Куриный фарш", "500г", "фарш куриный охлажденный", "meat"),
            Ingredient("Лук репчатый", "1 шт", "лук репчатый", "vegetables"),
            Ingredient("Яйцо", "1 шт", "яйца куриные С0", "eggs"),
            Ingredient("Овсяные хлопья", "3 ст.л.", "хлопья овсяные", "grains"),
        ],
        instructions=[
            "Измельчить лук, смешать с фаршем",
            "Добавить яйцо и овсянку, посолить",
            "Сформировать котлеты",
            "Готовить на пару 20 минут",
        ],
    ),

    # 10. Смузи-боул протеиновый
    Recipe(
        id="protein_smoothie_bowl",
        name="Смузи-боул протеиновый",
        description="Освежающий завтрак после утренней тренировки",
        calories=350,
        protein=28,
        prep_time="10 мин",
        servings=1,
        ingredients=[
            Ingredient("Творог мягкий", "150г", "творог мягкий", "dairy"),
            Ingredient("Банан замороженный", "1 шт", "бананы", "fruits"),
            Ingredient("Черника", "100г", "черника замороженная", "berries"),
            Ingredient("Овсяные хлопья", "30г", "хлопья овсяные", "grains"),
            Ingredient("Семена чиа", "1 ст.л.", "семена чиа", "seeds"),
        ],
        instructions=[
            "Взбить творог с бананом и черникой в блендере",
            "Вылить в миску",
            "Посыпать овсянкой и семенами чиа",
            "Украсить свежими ягодами",
        ],
    ),
]


def get_all_recipes() -> List[Recipe]:
    """Get all available recipes"""
    return RECIPES


def get_recipe_by_id(recipe_id: str) -> Recipe | None:
    """Get recipe by ID"""
    for recipe in RECIPES:
        if recipe.id == recipe_id:
            return recipe
    return None


def get_shopping_list(recipe_ids: List[str]) -> List[Ingredient]:
    """
    Generate shopping list from selected recipes.
    Combines duplicate ingredients.
    """
    ingredients_map = {}

    for recipe_id in recipe_ids:
        recipe = get_recipe_by_id(recipe_id)
        if recipe:
            for ing in recipe.ingredients:
                key = ing.search_query
                if key not in ingredients_map:
                    ingredients_map[key] = ing

    return list(ingredients_map.values())


def print_recipes_menu():
    """Print recipes menu for selection"""
    print("\n" + "=" * 60)
    print("FITNESS RECIPES - TOP 10")
    print("=" * 60)

    for i, recipe in enumerate(RECIPES, 1):
        print(f"\n{i}. {recipe.name}")
        print(f"   {recipe.description}")
        print(f"   Калории: {recipe.calories} | Белок: {recipe.protein}г | Время: {recipe.prep_time}")

    print("\n" + "=" * 60)
