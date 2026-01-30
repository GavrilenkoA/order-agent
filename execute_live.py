#!/usr/bin/env python3
"""
Live Execution Test

Actually executes a meal plan with browser automation.
WARNING: This will open a browser and attempt to add products to cart.
"""

from meal_planner import parse_goal, generate_meal_plan
from executor import PlanExecutor

# Minimum order amount for Perekrestok.ru
MIN_ORDER_RUB = 700
# Average product price estimate (for planning when prices unavailable)
AVG_PRODUCT_PRICE_RUB = 150


def estimate_order_total(plan) -> float:
    """Estimate order total from plan selections"""
    total = 0.0
    for selection in plan.selections:
        if selection.product.price_rub:
            total += selection.product.price_rub * selection.quantity
        else:
            # Use average estimate if price unknown
            total += AVG_PRODUCT_PRICE_RUB * selection.quantity
    return total


def check_minimum_order(plan) -> tuple:
    """
    Check if estimated order meets minimum requirement
    
    Returns:
        (meets_minimum, estimated_total)
    """
    estimated = estimate_order_total(plan)
    return estimated >= MIN_ORDER_RUB, estimated


def main():
    print("\n" + "=" * 70)
    print("🌐 LIVE EXECUTION TEST")
    print("=" * 70)
    print("\nThis will:")
    print("  1. Generate a meal plan")
    print("  2. Launch a browser")
    print("  3. Navigate to Perekrestok.ru")
    print("  4. Wait for you to log in")
    print("  5. Automatically add products to cart")
    print()

    # Ask for confirmation
    response = input("Continue? (yes/no): ").strip().lower()
    if response not in ['yes', 'y']:
        print("Cancelled.")
        return

    print("\n" + "=" * 70)
    print("STEP 1: Generate Meal Plan")
    print("=" * 70 + "\n")

    # Let user choose goal
    print("Choose a goal:")
    print("  1. Muscle Gain (180g P, 80g F, 490g C)")
    print("  2. Fat Loss (150g P, 50g F, 150g C)")
    print("  3. Custom")
    print()

    choice = input("Enter choice (1-3): ").strip()

    if choice == "1":
        goal = parse_goal("muscle gain")
    elif choice == "2":
        goal = parse_goal("fat loss")
    elif choice == "3":
        custom_goal = input("Enter goal (e.g., '180g protein, 80g fat, 490g carbs'): ").strip()
        goal = parse_goal(custom_goal)
    else:
        print("Invalid choice, using muscle gain")
        goal = parse_goal("muscle gain")

    print(f"\n✅ Goal: {goal.protein_g}g P, {goal.fat_g}g F, {goal.carbs_g}g C")

    # Generate plan
    print("\nGenerating meal plan...")
    plan = generate_meal_plan(goal, diversity_weight=0.3, max_products=8)

    print(f"\n✅ Plan generated: {plan.plan_id}")
    print(f"   Products: {plan.num_products}")
    print(f"   Total items: {plan.total_items}")
    print(f"   Diversity: {plan.diversity_score:.2f}")
    
    # Show actual vs goal macros
    actual = plan.total_nutrition
    print(f"\n📊 Nutrition comparison:")
    print(f"   Goal:   {goal.protein_g:.0f}g P | {goal.fat_g:.0f}g F | {goal.carbs_g:.0f}g C")
    print(f"   Actual: {actual.protein_g:.0f}g P | {actual.fat_g:.0f}g F | {actual.carbs_g:.0f}g C")
    print(f"   Variance: {plan.variance_percent:.1f}% {'✅' if plan.within_tolerance else '⚠️'}")
    print()

    # Show products with nutrition breakdown
    print("Products to add:")
    for i, selection in enumerate(plan.selections, 1):
        price_info = ""
        if selection.product.price_rub:
            price_info = f" (~{selection.product.price_rub * selection.quantity:.0f}₽)"
        n = selection.total_nutrition
        weight = selection.product.weight_g * selection.quantity
        print(f"  {i}. {selection.product.name} x{selection.quantity} ({weight}г){price_info}")
        print(f"     → {n.protein_g:.0f}г P | {n.fat_g:.0f}г F | {n.carbs_g:.0f}г C")
    print()

    # Check minimum order amount
    meets_minimum, estimated_total = check_minimum_order(plan)
    print(f"💰 Estimated total: ~{estimated_total:.0f}₽")
    print(f"   Minimum order on Perekrestok.ru: {MIN_ORDER_RUB}₽")
    
    if not meets_minimum:
        print(f"\n⚠️  WARNING: Estimated total ({estimated_total:.0f}₽) is below minimum ({MIN_ORDER_RUB}₽)")
        print("   Options:")
        print("   1. Continue anyway (you can add more items manually)")
        print("   2. Double all quantities to increase total")
        print("   3. Cancel and regenerate with more products")
        print()
        
        adjust_choice = input("Enter choice (1/2/3): ").strip()
        
        if adjust_choice == "2":
            # Double quantities
            print("\n📦 Doubling quantities...")
            for selection in plan.selections:
                new_qty = min(selection.quantity * 2, selection.product.max_quantity)
                selection.quantity = new_qty
            
            # Recalculate
            _, new_total = check_minimum_order(plan)
            actual = plan.total_nutrition
            print(f"   New estimated total: ~{new_total:.0f}₽")
            print(f"   New macros: {actual.protein_g:.0f}g P | {actual.fat_g:.0f}g F | {actual.carbs_g:.0f}g C")
            print("\nUpdated products:")
            for i, selection in enumerate(plan.selections, 1):
                print(f"  {i}. {selection.product.name} x{selection.quantity}")
            print()
            
        elif adjust_choice == "3":
            print("\n🔄 Regenerating with more products...")
            plan = generate_meal_plan(goal, diversity_weight=0.3, max_products=15)
            _, new_total = check_minimum_order(plan)
            actual = plan.total_nutrition
            print(f"   New plan: {plan.num_products} products, {plan.total_items} items")
            print(f"   New estimated total: ~{new_total:.0f}₽")
            print(f"   New macros: {actual.protein_g:.0f}g P | {actual.fat_g:.0f}g F | {actual.carbs_g:.0f}g C")
            print("\nNew products:")
            for i, selection in enumerate(plan.selections, 1):
                n = selection.total_nutrition
                print(f"  {i}. {selection.product.name} x{selection.quantity}")
                print(f"     → {n.protein_g:.0f}г P | {n.fat_g:.0f}г F | {n.carbs_g:.0f}г C")
            print()
    else:
        print(f"   ✅ Order meets minimum requirement")
    print()

    # Confirm execution
    response = input("Execute this plan? (yes/no): ").strip().lower()
    if response not in ['yes', 'y']:
        print("Cancelled.")
        return

    print("\n" + "=" * 70)
    print("STEP 2: Execute with Browser")
    print("=" * 70 + "\n")

    # Create executor
    executor = PlanExecutor(
        base_url="https://www.perekrestok.ru",
        user_data_dir="./user_data",
        headless=False,  # Show browser
    )

    # Execute
    print("Launching browser...\n")
    report = executor.execute_meal_plan(
        meal_plan=plan,
        wait_for_login=True,  # Will pause for manual login
        keep_open_for_checkout=True,  # Keep browser open for manual payment
    )

    # Show results
    print("\n" + "=" * 70)
    print("EXECUTION RESULTS")
    print("=" * 70 + "\n")

    print(report.get_summary())

    print("\nDetailed results:")
    for result in report.results:
        status = "✅" if result.success else "❌"
        print(f"  {status} {result.product_name}")
        print(f"     Requested: {result.quantity_requested}, "
              f"Added: {result.quantity_added}")
        print(f"     Duration: {result.duration_seconds:.1f}s")
        if result.error:
            print(f"     Error: {result.error}")
        print()

    # Save report
    import json
    from datetime import datetime

    report_file = f"execution_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(report_file, 'w', encoding='utf-8') as f:
        json.dump({
            "plan_id": report.plan_id,
            "status": report.status.value,
            "success_rate": report.success_rate,
            "total_duration": report.total_duration_seconds,
            "results": [
                {
                    "product_name": r.product_name,
                    "success": r.success,
                    "quantity_requested": r.quantity_requested,
                    "quantity_added": r.quantity_added,
                    "duration": r.duration_seconds,
                    "error": r.error,
                }
                for r in report.results
            ]
        }, f, indent=2, ensure_ascii=False)

    print(f"\n📄 Report saved to: {report_file}")
    print("\n✅ Execution complete!")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Execution cancelled by user")
    except Exception as e:
        print(f"\n\n❌ Execution failed: {e}")
        import traceback
        traceback.print_exc()
