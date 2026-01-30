#!/usr/bin/env python3
"""
End-to-end meal planning examples

Demonstrates the complete workflow:
1. Parse goal from natural language
2. Generate meal plan with optimization
3. Validate meal plan
4. Display results
"""

from meal_planner import (
    parse_goal,
    generate_meal_plan,
    validate_meal_plan,
    list_preset_goals,
    NutritionalDatabase,
)


def example_1_quick_meal_plan():
    """Example 1: Quick meal plan generation"""
    print("\n" + "=" * 60)
    print("EXAMPLE 1: Quick Meal Plan Generation")
    print("=" * 60 + "\n")

    # Parse goal from natural language
    goal = parse_goal("180g protein, 80g fat, 490g carbs")
    print(f"Goal: {goal.protein_g}g P, {goal.fat_g}g F, {goal.carbs_g}g C")
    print(f"Calories: {goal.calories_kcal:.0f} kcal\n")

    # Generate meal plan
    print("Generating meal plan...")
    plan = generate_meal_plan(
        goal,
        diversity_weight=0.3,  # 30% weight on variety
        max_products=12,
        prefer_fresh=True,
    )

    # Display results
    print(f"\n{plan.get_summary()}")


def example_2_preset_goal():
    """Example 2: Using preset goals"""
    print("\n" + "=" * 60)
    print("EXAMPLE 2: Preset Goal - Muscle Gain")
    print("=" * 60 + "\n")

    # Show available presets
    print("Available presets:")
    print(list_preset_goals())

    # Use muscle gain preset
    goal = parse_goal("muscle gain")
    print(f"Selected: Muscle Gain")
    print(f"Target: {goal.protein_g}g P, {goal.fat_g}g F, {goal.carbs_g}g C\n")

    # Generate plan
    plan = generate_meal_plan(goal, diversity_weight=0.4)

    # Validate
    result = validate_meal_plan(plan)

    print("Generated plan:")
    print(f"  Products: {plan.num_products}")
    print(f"  Total items: {plan.total_items}")
    print(f"  Diversity: {plan.diversity_score:.2f}")
    print(f"  Variance: {plan.variance_percent:.2f}%\n")

    # Show validation
    result.print_report()


def example_3_fat_loss():
    """Example 3: Fat loss meal plan"""
    print("\n" + "=" * 60)
    print("EXAMPLE 3: Fat Loss Meal Plan")
    print("=" * 60 + "\n")

    goal = parse_goal("fat loss")
    print(f"Goal: {goal.protein_g}g P, {goal.fat_g}g F, {goal.carbs_g}g C")
    print(f"Calories: {goal.calories_kcal:.0f} kcal (deficit)\n")

    plan = generate_meal_plan(
        goal,
        diversity_weight=0.5,  # Higher diversity for cutting
        max_products=10,
        prefer_fresh=True,
    )

    print(f"Generated plan:")
    print(f"  Variance: {plan.variance_percent:.1f}%")
    print(f"  Within tolerance: {'✅' if plan.within_tolerance else '❌'}\n")

    print("Macro breakdown:")
    actual = plan.total_nutrition
    print(f"  Protein: {actual.protein_g:.0f}g ({goal.protein_g}g target)")
    print(f"  Fat: {actual.fat_g:.0f}g ({goal.fat_g}g target)")
    print(f"  Carbs: {actual.carbs_g:.0f}g ({goal.carbs_g}g target)")
    print(f"  Calories: {actual.calories_kcal:.0f} kcal\n")

    print("Products:")
    for i, selection in enumerate(plan.selections, 1):
        print(f"  {i}. {selection.product.name} x{selection.quantity}")


def example_4_diversity_comparison():
    """Example 4: Compare different diversity settings"""
    print("\n" + "=" * 60)
    print("EXAMPLE 4: Diversity Weight Comparison")
    print("=" * 60 + "\n")

    goal = parse_goal("150g protein, 60g fat, 300g carbs")
    print(f"Goal: {goal.protein_g}g P, {goal.fat_g}g F, {goal.carbs_g}g C\n")

    diversity_levels = [
        (0.0, "Low (macro-focused)"),
        (0.3, "Medium (balanced)"),
        (0.6, "High (variety-focused)"),
    ]

    for weight, description in diversity_levels:
        plan = generate_meal_plan(goal, diversity_weight=weight, max_products=10)

        print(f"{description} (weight={weight}):")
        print(f"  Products: {plan.num_products}")
        print(f"  Diversity score: {plan.diversity_score:.2f}")
        print(f"  Variance: {plan.variance_percent:.1f}%")

        categories = set(s.product.category for s in plan.selections)
        print(f"  Categories: {len(categories)} ({', '.join(sorted(categories))})")
        print()


def example_5_custom_validation():
    """Example 5: Custom validation rules"""
    print("\n" + "=" * 60)
    print("EXAMPLE 5: Custom Validation")
    print("=" * 60 + "\n")

    from meal_planner import MealPlanValidator

    # Generate plan
    goal = parse_goal("180g protein, 80g fat, 490g carbs")
    plan = generate_meal_plan(goal)

    # Strict validation
    print("Strict Validation (requires exact tolerance):")
    strict_validator = MealPlanValidator(
        require_macro_tolerance=True,
        min_diversity_score=0.5,
        min_categories=4,
    )
    result = strict_validator.validate(plan)
    result.print_report()

    print("\n" + "-" * 60 + "\n")

    # Lenient validation
    print("Lenient Validation (warnings only):")
    lenient_validator = MealPlanValidator(
        require_macro_tolerance=False,
        min_diversity_score=0.2,
        min_categories=2,
    )
    result = lenient_validator.validate(plan)
    result.print_report()


def example_6_meal_plan_export():
    """Example 6: Export meal plan to JSON"""
    print("\n" + "=" * 60)
    print("EXAMPLE 6: Export Meal Plan")
    print("=" * 60 + "\n")

    import json

    goal = parse_goal("muscle gain")
    plan = generate_meal_plan(goal)

    # Convert to dict
    plan_dict = plan.to_dict()

    # Pretty print
    print("Meal plan as JSON:")
    print(json.dumps(plan_dict, indent=2, ensure_ascii=False)[:500])
    print("...")
    print(f"\n(Full JSON is {len(json.dumps(plan_dict))} characters)")


def example_7_filtering_products():
    """Example 7: Pre-filter products for specific diets"""
    print("\n" + "=" * 60)
    print("EXAMPLE 7: Vegetarian Meal Plan (simulated)")
    print("=" * 60 + "\n")

    from meal_planner import ProductSelector, MealHistory

    # Load database
    db = NutritionalDatabase()

    # Filter out meat products (keep dairy, eggs, plant-based)
    vegetarian_products = [
        p for p in db.get_all_products()
        if p.category not in ["protein"] or "egg" in p.tags or "dairy" in p.category
    ]

    print(f"Original database: {len(db.get_all_products())} products")
    print(f"Vegetarian subset: {len(vegetarian_products)} products\n")

    # Note: To fully implement this, we'd need to create a filtered database
    print("To implement custom diets, filter the product list before selection.")
    print("Categories available: protein, dairy, grain, fruit, vegetable, nuts, fat, supplement")


def main():
    """Run all examples"""
    print("\n" + "=" * 60)
    print("MEAL PLANNING - END-TO-END EXAMPLES")
    print("=" * 60)

    example_1_quick_meal_plan()
    example_2_preset_goal()
    example_3_fat_loss()
    example_4_diversity_comparison()
    example_5_custom_validation()
    example_6_meal_plan_export()
    example_7_filtering_products()

    print("\n" + "=" * 60)
    print("Examples completed!")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    main()
