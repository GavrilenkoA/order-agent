#!/usr/bin/env python3
"""
Example usage of the nutritional database

This demonstrates common use cases:
1. Loading the database
2. Finding products by nutrition criteria
3. Calculating meal macros
4. Setting macro goals
"""

from meal_planner import NutritionalDatabase, MacroGoal, MealPlan, ProductSelection
from datetime import datetime


def example_1_basic_queries():
    """Example 1: Basic database queries"""
    print("\n" + "=" * 60)
    print("EXAMPLE 1: Basic Database Queries")
    print("=" * 60 + "\n")

    # Load database
    db = NutritionalDatabase()
    print(f"Loaded {len(db.products)} products\n")

    # Find high protein foods
    print("High Protein Foods (>20g/100g):")
    high_protein = db.get_high_protein_products(min_protein=20.0)
    for product in high_protein[:5]:
        print(f"  - {product.name}")
        print(f"    Protein: {product.nutrition_per_100g.protein_g}g/100g")
        print(f"    Total in package: {product.total_nutrition.protein_g}g\n")


def example_2_build_simple_meal():
    """Example 2: Build a simple meal manually"""
    print("\n" + "=" * 60)
    print("EXAMPLE 2: Build Simple Meal Plan")
    print("=" * 60 + "\n")

    db = NutritionalDatabase()

    # Create a goal: muscle gain
    goal = MacroGoal(protein_g=180, fat_g=80, carbs_g=490)
    print(f"Goal: {goal.protein_g}g protein, {goal.fat_g}g fat, {goal.carbs_g}g carbs")
    print(f"Target calories: {goal.calories_kcal:.0f} kcal\n")

    # Create meal plan
    plan = MealPlan(
        plan_id=f"example_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
        goal=goal
    )

    # Add products manually
    turkey = db.get_product_by_id("turkey_breast_001")
    rice = db.get_product_by_id("rice_white_001")
    chicken = db.get_product_by_id("chicken_grilled_001")
    oats = db.get_product_by_id("oats_001")

    if turkey:
        plan.add_selection(turkey, quantity=2)
        print(f"Added: {turkey.name} x2")

    if rice:
        plan.add_selection(rice, quantity=1)
        print(f"Added: {rice.name} x1")

    if chicken:
        plan.add_selection(chicken, quantity=3)
        print(f"Added: {chicken.name} x3")

    if oats:
        plan.add_selection(oats, quantity=1)
        print(f"Added: {oats.name} x1")

    # Show results
    print(f"\n{plan.get_summary()}")


def example_3_filter_by_criteria():
    """Example 3: Advanced filtering"""
    print("\n" + "=" * 60)
    print("EXAMPLE 3: Advanced Filtering")
    print("=" * 60 + "\n")

    db = NutritionalDatabase()

    # Find lean protein sources (high protein, low fat)
    print("Lean Protein Sources (>15g protein, <5g fat per 100g):")
    lean_proteins = db.filter_products(
        min_protein=15.0,
        max_fat=5.0,
        category="protein"
    )
    for product in lean_proteins:
        print(f"  - {product.name}")
        print(f"    P: {product.nutrition_per_100g.protein_g}g, "
              f"F: {product.nutrition_per_100g.fat_g}g")

    # Find complex carbs (high carb, high fiber tags)
    print("\nComplex Carb Sources:")
    complex_carbs = db.get_products_by_tags(["complex-carbs"])
    for product in complex_carbs:
        print(f"  - {product.name}")
        print(f"    Carbs: {product.nutrition_per_100g.carbs_g}g/100g")

    # Find non-perishable high-protein foods
    print("\nNon-Perishable High Protein:")
    non_perishable = db.filter_products(
        min_protein=10.0,
        perishable=False
    )
    for product in non_perishable:
        print(f"  - {product.name}")


def example_4_calculate_nutrition():
    """Example 4: Calculate nutrition for meal combinations"""
    print("\n" + "=" * 60)
    print("EXAMPLE 4: Calculate Meal Nutrition")
    print("=" * 60 + "\n")

    db = NutritionalDatabase()

    # Simple breakfast
    print("Breakfast: Oats + Egg Whites + Blueberries")
    oats = db.get_product_by_id("oats_001")
    egg_white = db.get_product_by_id("egg_white_001")
    blueberries = db.get_product_by_id("blueberries_frozen_001")

    total_protein = 0
    total_fat = 0
    total_carbs = 0
    total_calories = 0

    if oats:
        # 100g oats
        nutrition = oats.nutrition_per_100g.multiply(1.0)  # 100g
        total_protein += nutrition.protein_g
        total_fat += nutrition.fat_g
        total_carbs += nutrition.carbs_g
        total_calories += nutrition.calories_kcal
        print(f"  100g {oats.name}")

    if egg_white:
        # 200ml egg whites
        nutrition = egg_white.nutrition_per_100g.multiply(2.0)  # 200g
        total_protein += nutrition.protein_g
        total_fat += nutrition.fat_g
        total_carbs += nutrition.carbs_g
        total_calories += nutrition.calories_kcal
        print(f"  200g {egg_white.name}")

    if blueberries:
        # 100g blueberries
        nutrition = blueberries.nutrition_per_100g.multiply(1.0)
        total_protein += nutrition.protein_g
        total_fat += nutrition.fat_g
        total_carbs += nutrition.carbs_g
        total_calories += nutrition.calories_kcal
        print(f"  100g {blueberries.name}")

    print(f"\nTotal Nutrition:")
    print(f"  Protein: {total_protein:.1f}g")
    print(f"  Fat: {total_fat:.1f}g")
    print(f"  Carbs: {total_carbs:.1f}g")
    print(f"  Calories: {total_calories:.0f} kcal")


def example_5_check_goal_tolerance():
    """Example 5: Check if nutrition meets goal tolerance"""
    print("\n" + "=" * 60)
    print("EXAMPLE 5: Goal Tolerance Check")
    print("=" * 60 + "\n")

    from meal_planner.models import NutritionInfo

    # Set a goal
    goal = MacroGoal(protein_g=150, fat_g=50, carbs_g=200)
    print(f"Goal: {goal.protein_g}g P, {goal.fat_g}g F, {goal.carbs_g}g C")
    print(f"Tolerance: ±{goal.tolerance_percent}%\n")

    # Test scenario 1: Within tolerance
    actual1 = NutritionInfo(protein_g=148, fat_g=52, carbs_g=198, calories_kcal=1800)
    within = goal.check_within_tolerance(actual1)
    variance = goal.calculate_variance(actual1)
    print(f"Scenario 1: {actual1.protein_g}g P, {actual1.fat_g}g F, {actual1.carbs_g}g C")
    print(f"  Protein in tolerance: {within['protein']}")
    print(f"  Fat in tolerance: {within['fat']}")
    print(f"  Carbs in tolerance: {within['carbs']}")
    print(f"  Variance: {variance:.2f}%")
    print(f"  Overall: {'✅ PASS' if all(within.values()) else '❌ FAIL'}\n")

    # Test scenario 2: Outside tolerance
    actual2 = NutritionInfo(protein_g=120, fat_g=60, carbs_g=250, calories_kcal=2000)
    within = goal.check_within_tolerance(actual2)
    variance = goal.calculate_variance(actual2)
    print(f"Scenario 2: {actual2.protein_g}g P, {actual2.fat_g}g F, {actual2.carbs_g}g C")
    print(f"  Protein in tolerance: {within['protein']}")
    print(f"  Fat in tolerance: {within['fat']}")
    print(f"  Carbs in tolerance: {within['carbs']}")
    print(f"  Variance: {variance:.2f}%")
    print(f"  Overall: {'✅ PASS' if all(within.values()) else '❌ FAIL'}")


def main():
    """Run all examples"""
    print("\n" + "=" * 60)
    print("NUTRITIONAL DATABASE - USAGE EXAMPLES")
    print("=" * 60)

    example_1_basic_queries()
    example_2_build_simple_meal()
    example_3_filter_by_criteria()
    example_4_calculate_nutrition()
    example_5_check_goal_tolerance()

    print("\n" + "=" * 60)
    print("Examples completed!")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    main()
