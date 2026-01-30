#!/usr/bin/env python3
"""
Test suite for Phase 2: Meal Planning Algorithm

Tests:
1. Goal parsing (natural language to MacroGoal)
2. Preset goals
3. Product selection algorithm
4. Diversity scoring
5. Meal plan validation
6. End-to-end meal plan generation
"""

from meal_planner import (
    parse_goal,
    parse_and_validate_goal,
    get_preset_goals,
    GoalParseError,
    generate_meal_plan,
    validate_meal_plan,
    NutritionalDatabase,
    MacroGoal,
)


def test_goal_parsing():
    """Test goal parsing from natural language"""
    print("=" * 60)
    print("TEST 1: Goal Parsing")
    print("=" * 60 + "\n")

    test_cases = [
        "180g protein, 80g fat, 490g carbs",
        "muscle gain: 180g protein, 80g fat, 490g carbs",
        "protein: 180, fat: 80, carbs: 490",
        "180 protein 80 fat 490 carbs",
    ]

    for test_input in test_cases:
        try:
            goal = parse_goal(test_input)
            print(f"✅ Parsed: '{test_input}'")
            print(f"   → Protein: {goal.protein_g}g, Fat: {goal.fat_g}g, Carbs: {goal.carbs_g}g")
            print(f"   → Calories: {goal.calories_kcal:.0f} kcal\n")
        except GoalParseError as e:
            print(f"❌ Failed: '{test_input}'")
            print(f"   → Error: {e}\n")

    print()


def test_preset_goals():
    """Test preset goal loading"""
    print("=" * 60)
    print("TEST 2: Preset Goals")
    print("=" * 60 + "\n")

    presets = get_preset_goals()
    print(f"✅ Loaded {len(presets)} preset goals:\n")

    for name, goal in list(presets.items())[:3]:
        print(f"  {name.replace('_', ' ').title()}:")
        print(f"    Protein: {goal.protein_g}g")
        print(f"    Fat: {goal.fat_g}g")
        print(f"    Carbs: {goal.carbs_g}g")
        print(f"    Calories: {goal.calories_kcal:.0f} kcal\n")

    # Test parsing preset by name
    try:
        goal = parse_goal("muscle gain")
        print(f"✅ Parsed preset 'muscle gain':")
        print(f"   Protein: {goal.protein_g}g, Fat: {goal.fat_g}g, Carbs: {goal.carbs_g}g\n")
    except GoalParseError as e:
        print(f"❌ Failed to parse preset: {e}\n")

    print()


def test_meal_plan_generation():
    """Test end-to-end meal plan generation"""
    print("=" * 60)
    print("TEST 3: Meal Plan Generation")
    print("=" * 60 + "\n")

    # Load database
    db = NutritionalDatabase()
    print(f"Database loaded: {len(db.products)} products\n")

    # Create a goal
    goal = MacroGoal(protein_g=180, fat_g=80, carbs_g=490)
    print(f"Goal: {goal.protein_g}g protein, {goal.fat_g}g fat, {goal.carbs_g}g carbs")
    print(f"Target calories: {goal.calories_kcal:.0f} kcal\n")

    # Generate meal plan with low diversity (faster)
    print("Generating meal plan (diversity weight: 0.2)...")
    plan = generate_meal_plan(goal, db, diversity_weight=0.2, max_products=10)

    print(f"✅ Plan generated: {plan.plan_id}\n")
    print(f"Products selected: {plan.num_products} unique, {plan.total_items} total items")
    print(f"Diversity score: {plan.diversity_score:.2f}")
    print(f"Variance: {plan.variance_percent:.2f}%")
    print(f"Within tolerance: {'✅ Yes' if plan.within_tolerance else '❌ No'}\n")

    print("Actual macros:")
    print(f"  Protein: {plan.total_nutrition.protein_g:.1f}g (target: {goal.protein_g}g)")
    print(f"  Fat: {plan.total_nutrition.fat_g:.1f}g (target: {goal.fat_g}g)")
    print(f"  Carbs: {plan.total_nutrition.carbs_g:.1f}g (target: {goal.carbs_g}g)")
    print(f"  Calories: {plan.total_nutrition.calories_kcal:.0f} kcal\n")

    print("Selected products:")
    for selection in plan.selections[:5]:
        print(f"  - {selection.product.name} x{selection.quantity}")
    if len(plan.selections) > 5:
        print(f"  ... and {len(plan.selections) - 5} more\n")

    print()
    return plan


def test_validation():
    """Test meal plan validation"""
    print("=" * 60)
    print("TEST 4: Meal Plan Validation")
    print("=" * 60 + "\n")

    # Generate a plan first
    db = NutritionalDatabase()
    goal = MacroGoal(protein_g=180, fat_g=80, carbs_g=490)
    plan = generate_meal_plan(goal, db, diversity_weight=0.2, max_products=10)

    # Validate
    print("Validating meal plan...")
    result = validate_meal_plan(plan, strict=False)

    print()
    result.print_report()
    print()


def test_diversity_comparison():
    """Test different diversity weights"""
    print("=" * 60)
    print("TEST 5: Diversity Comparison")
    print("=" * 60 + "\n")

    db = NutritionalDatabase()
    goal = MacroGoal(protein_g=150, fat_g=60, carbs_g=300)

    diversity_weights = [0.0, 0.3, 0.6]

    print(f"Goal: {goal.protein_g}g P, {goal.fat_g}g F, {goal.carbs_g}g C\n")

    for weight in diversity_weights:
        print(f"Diversity weight: {weight}")
        plan = generate_meal_plan(goal, db, diversity_weight=weight, max_products=8)

        print(f"  Products: {plan.num_products}")
        print(f"  Diversity score: {plan.diversity_score:.2f}")
        print(f"  Variance: {plan.variance_percent:.2f}%")
        print(f"  Within tolerance: {'✅' if plan.within_tolerance else '❌'}")

        # Show categories
        categories = set(s.product.category for s in plan.selections)
        print(f"  Categories: {', '.join(categories)}\n")

    print()


def test_small_goal():
    """Test with a smaller, more achievable goal"""
    print("=" * 60)
    print("TEST 6: Small Goal (Fat Loss)")
    print("=" * 60 + "\n")

    db = NutritionalDatabase()
    goal = parse_goal("fat loss")  # Preset: 150g P, 50g F, 150g C

    print(f"Goal: {goal.protein_g}g P, {goal.fat_g}g F, {goal.carbs_g}g C")
    print(f"Target: {goal.calories_kcal:.0f} kcal\n")

    plan = generate_meal_plan(goal, db, diversity_weight=0.3, max_products=8)

    print(f"✅ Generated plan:")
    print(f"  Products: {plan.num_products}")
    print(f"  Diversity: {plan.diversity_score:.2f}")
    print(f"  Variance: {plan.variance_percent:.2f}%")
    print(f"  Within tolerance: {'✅' if plan.within_tolerance else '❌'}\n")

    print(f"Actual: {plan.total_nutrition.protein_g:.0f}g P, "
          f"{plan.total_nutrition.fat_g:.0f}g F, "
          f"{plan.total_nutrition.carbs_g:.0f}g C "
          f"({plan.total_nutrition.calories_kcal:.0f} kcal)\n")

    print("Products:")
    for selection in plan.selections:
        total = selection.total_nutrition
        print(f"  - {selection.product.name} x{selection.quantity}")
        print(f"    → {total.protein_g:.0f}g P, {total.fat_g:.0f}g F, {total.carbs_g:.0f}g C\n")

    print()


def test_goal_validation():
    """Test goal validation"""
    print("=" * 60)
    print("TEST 7: Goal Validation")
    print("=" * 60 + "\n")

    valid_goals = [
        "150g protein, 60g fat, 300g carbs",
        "muscle gain",
    ]

    invalid_goals = [
        "10g protein, 5g fat, 10g carbs",  # Too low
        "1000g protein, 500g fat, 2000g carbs",  # Too high
    ]

    print("Valid goals:")
    for goal_text in valid_goals:
        try:
            goal = parse_and_validate_goal(goal_text)
            print(f"  ✅ '{goal_text}' → Valid")
        except GoalParseError as e:
            print(f"  ❌ '{goal_text}' → {e}")

    print("\nInvalid goals:")
    for goal_text in invalid_goals:
        try:
            goal = parse_and_validate_goal(goal_text)
            print(f"  ❌ '{goal_text}' → Should have failed but passed!")
        except GoalParseError as e:
            print(f"  ✅ '{goal_text}' → Correctly rejected: {e}")

    print()


def main():
    """Run all tests"""
    print("\n" + "=" * 60)
    print("PHASE 2 TEST SUITE: MEAL PLANNING ALGORITHM")
    print("=" * 60 + "\n")

    try:
        test_goal_parsing()
        test_preset_goals()
        test_meal_plan_generation()
        test_validation()
        test_diversity_comparison()
        test_small_goal()
        test_goal_validation()

        print("=" * 60)
        print("✅ ALL TESTS COMPLETED")
        print("=" * 60)
        print()

    except Exception as e:
        print("\n" + "=" * 60)
        print(f"❌ TEST FAILED: {e}")
        print("=" * 60)
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
