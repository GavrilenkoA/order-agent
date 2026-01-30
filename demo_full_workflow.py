#!/usr/bin/env python3
"""
Full System Demo: End-to-End Workflow

Demonstrates:
1. Goal parsing (Phase 2)
2. Meal plan generation (Phase 2)
3. Meal plan validation (Phase 2)
4. Cart manager setup (Phase 3)
5. Execution preparation (Phase 3)

Note: Stops before actual browser execution (requires real website)
"""

from meal_planner import (
    parse_goal,
    generate_meal_plan,
    validate_meal_plan,
    NutritionalDatabase,
)
from agents import CartManager
from executor import PlanExecutor


def demo_goal_parsing():
    """Demo: Parse different goal formats"""
    print("\n" + "=" * 70)
    print("STEP 1: GOAL PARSING")
    print("=" * 70 + "\n")

    goals_to_try = [
        "muscle gain",
        "180g protein, 80g fat, 490g carbs",
        "fat loss",
        "protein: 150, fat: 60, carbs: 200",
    ]

    parsed_goals = []

    for goal_text in goals_to_try:
        print(f"Input: '{goal_text}'")
        goal = parse_goal(goal_text)
        print(f"  → Protein: {goal.protein_g}g")
        print(f"  → Fat: {goal.fat_g}g")
        print(f"  → Carbs: {goal.carbs_g}g")
        print(f"  → Calories: {goal.calories_kcal:.0f} kcal")
        print(f"  → Tolerance: ±{goal.tolerance_percent}%")
        print()
        parsed_goals.append(goal)

    # Return one for next steps
    return parsed_goals[0]  # Use "muscle gain"


def demo_meal_plan_generation(goal):
    """Demo: Generate meal plan"""
    print("\n" + "=" * 70)
    print("STEP 2: MEAL PLAN GENERATION")
    print("=" * 70 + "\n")

    print(f"Goal: {goal.protein_g}g P, {goal.fat_g}g F, {goal.carbs_g}g C")
    print(f"Generating meal plan with diversity weight 0.3...\n")

    # Load database
    db = NutritionalDatabase()
    print(f"Database: {len(db.products)} products available\n")

    # Generate plan
    plan = generate_meal_plan(
        goal=goal,
        db=db,
        diversity_weight=0.3,
        max_products=10,
        prefer_fresh=True,
    )

    print(f"✅ Plan generated: {plan.plan_id}\n")

    # Show summary
    print(plan.get_summary())

    return plan


def demo_validation(plan):
    """Demo: Validate meal plan"""
    print("\n" + "=" * 70)
    print("STEP 3: MEAL PLAN VALIDATION")
    print("=" * 70 + "\n")

    result = validate_meal_plan(plan, strict=False)

    print("Validation results:")
    result.print_report()

    return result.is_valid


def demo_cart_manager(plan):
    """Demo: Cart manager setup"""
    print("\n" + "=" * 70)
    print("STEP 4: CART MANAGER SETUP")
    print("=" * 70 + "\n")

    manager = CartManager()

    # Set target from meal plan
    manager.set_target_from_meal_plan(plan)

    print("Target cart state:")
    print(manager.target_state.get_summary())
    print()

    # Calculate actions needed (starting from empty cart)
    actions = manager.calculate_diff()

    print(f"Actions needed (from empty cart): {len(actions)}")
    for i, action in enumerate(actions, 1):
        print(f"  {i}. {action}")
    print()

    return manager


def demo_execution_plan(plan, manager):
    """Demo: Show execution plan (without actual browser)"""
    print("\n" + "=" * 70)
    print("STEP 5: EXECUTION PLAN")
    print("=" * 70 + "\n")

    print("This is what would happen during execution:\n")

    for idx, selection in enumerate(plan.selections, 1):
        product = selection.product
        quantity = selection.quantity

        print(f"[{idx}/{len(plan.selections)}] {product.name}")
        print(f"  Search query: {product.get_search_query()}")
        print(f"  Keywords: {', '.join(product.search_keywords[:3])}")
        print(f"  Quantity: {quantity}")
        print(f"  Macros contribution:")
        total_nutrition = product.get_nutrition_for_quantity(quantity)
        print(f"    Protein: {total_nutrition.protein_g:.1f}g")
        print(f"    Fat: {total_nutrition.fat_g:.1f}g")
        print(f"    Carbs: {total_nutrition.carbs_g:.1f}g")
        print()

    print("After execution, cart manager would verify:")
    print(manager.get_progress_summary())


def demo_execution_dry_run():
    """Demo: Show what actual execution looks like (dry run)"""
    print("\n" + "=" * 70)
    print("STEP 6: EXECUTION DRY RUN")
    print("=" * 70 + "\n")

    print("If you were to execute with:")
    print()
    print("  from executor import PlanExecutor")
    print("  executor = PlanExecutor(headless=False)")
    print("  report = executor.execute_meal_plan(plan, wait_for_login=True)")
    print()
    print("The system would:")
    print("  1. Launch Chromium browser (persistent context)")
    print("  2. Navigate to https://www.perekrestok.ru")
    print("  3. Pause for you to log in manually")
    print("  4. For each product:")
    print("     a. Search using keywords")
    print("     b. Match product (50% keyword threshold)")
    print("     c. Click 'Add to cart' button")
    print("     d. Set quantity using +/- buttons")
    print("     e. Update cart manager state")
    print("  5. Generate execution report")
    print()
    print("Estimated time: ~30-45 seconds for 5 products")
    print("Success rate (typical): 70-90%")


def demo_alternative_goals():
    """Demo: Try different goals to see variety"""
    print("\n" + "=" * 70)
    print("BONUS: DIFFERENT GOALS COMPARISON")
    print("=" * 70 + "\n")

    db = NutritionalDatabase()

    goals_to_compare = [
        ("Muscle Gain", "muscle gain"),
        ("Fat Loss", "fat loss"),
        ("Keto", "keto"),
    ]

    for name, goal_text in goals_to_compare:
        goal = parse_goal(goal_text)
        plan = generate_meal_plan(goal, db, diversity_weight=0.3, max_products=8)

        print(f"{name}:")
        print(f"  Goal: {goal.protein_g}g P, {goal.fat_g}g F, {goal.carbs_g}g C")
        print(f"  Products selected: {plan.num_products}")
        print(f"  Actual macros: {plan.total_nutrition.protein_g:.0f}g P, "
              f"{plan.total_nutrition.fat_g:.0f}g F, "
              f"{plan.total_nutrition.carbs_g:.0f}g C")
        print(f"  Variance: {plan.variance_percent:.1f}%")
        print(f"  Diversity: {plan.diversity_score:.2f}")
        print(f"  Products: {', '.join([s.product.name[:30] for s in plan.selections[:3]])}")
        if len(plan.selections) > 3:
            print(f"           ... and {len(plan.selections) - 3} more")
        print()


def main():
    """Run complete demo"""
    print("\n" + "=" * 70)
    print("🚀 FULL SYSTEM DEMO: GOAL-BASED MEAL PLANNING")
    print("=" * 70)
    print("\nThis demo shows all 3 phases working together:")
    print("  Phase 1: Nutritional database")
    print("  Phase 2: Meal planning algorithm")
    print("  Phase 3: Agent-based navigation")
    print()

    try:
        # Step 1: Parse goal
        goal = demo_goal_parsing()

        # Step 2: Generate meal plan
        plan = demo_meal_plan_generation(goal)

        # Step 3: Validate
        is_valid = demo_validation(plan)

        if not is_valid:
            print("\n⚠️  Plan has warnings but can still be executed")

        # Step 4: Setup cart manager
        manager = demo_cart_manager(plan)

        # Step 5: Show execution plan
        demo_execution_plan(plan, manager)

        # Step 6: Dry run explanation
        demo_execution_dry_run()

        # Bonus: Compare different goals
        demo_alternative_goals()

        # Final summary
        print("\n" + "=" * 70)
        print("✅ DEMO COMPLETE")
        print("=" * 70)
        print("\nNext steps:")
        print("  1. Review the meal plan above")
        print("  2. To actually execute (requires browser):")
        print("     python execute_live.py")
        print("  3. Or modify the goal and try again:")
        print("     goal = parse_goal('your custom goal')")
        print()
        print("System is ready for real execution! 🎉")
        print()

    except Exception as e:
        print("\n" + "=" * 70)
        print(f"❌ DEMO FAILED: {e}")
        print("=" * 70)
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
