#!/usr/bin/env python3
"""
Test suite for Phase 3: Agent-Based Navigation

Tests:
1. CartManager state tracking
2. CartManager diff calculation
3. BrowserAgent initialization
4. Action primitives
5. Mock execution flow
"""

from agents import CartManager, CartItem, CartAction, CartActionType, BrowserAgent
from meal_planner import MacroGoal, generate_meal_plan, NutritionalDatabase


def test_cart_manager_basic():
    """Test basic cart manager operations"""
    print("=" * 60)
    print("TEST 1: CartManager Basic Operations")
    print("=" * 60 + "\n")

    manager = CartManager()

    # Test empty state
    print("Initial state:")
    print(manager.current_state.get_summary())
    assert len(manager.current_state.items) == 0
    print("✅ Empty state correct\n")

    # Add items
    item1 = CartItem(
        product_id="turkey_001",
        product_name="Turkey Breast",
        quantity=2,
    )
    manager.current_state.add_item(item1)

    item2 = CartItem(
        product_id="rice_001",
        product_name="White Rice",
        quantity=1,
    )
    manager.current_state.add_item(item2)

    print("After adding items:")
    print(manager.current_state.get_summary())
    assert len(manager.current_state.items) == 2
    assert manager.current_state.total_items == 3
    print("✅ Items added correctly\n")

    # Update quantity
    manager.current_state.set_quantity("turkey_001", 3)
    print("After updating turkey quantity to 3:")
    print(manager.current_state.get_summary())
    assert manager.current_state.items["turkey_001"].quantity == 3
    assert manager.current_state.total_items == 4
    print("✅ Quantity updated correctly\n")

    # Remove item
    manager.current_state.remove_item("rice_001")
    print("After removing rice:")
    print(manager.current_state.get_summary())
    assert len(manager.current_state.items) == 1
    print("✅ Item removed correctly\n")

    print()


def test_cart_manager_diff():
    """Test cart diff calculation"""
    print("=" * 60)
    print("TEST 2: CartManager Diff Calculation")
    print("=" * 60 + "\n")

    manager = CartManager()

    # Set target state
    manager.target_state.add_item(CartItem("prod1", "Product 1", 2))
    manager.target_state.add_item(CartItem("prod2", "Product 2", 1))
    manager.target_state.add_item(CartItem("prod3", "Product 3", 3))

    print("Target state:")
    print(manager.target_state.get_summary())
    print()

    # Set current state (different from target)
    manager.current_state.add_item(CartItem("prod1", "Product 1", 1))  # Wrong quantity
    manager.current_state.add_item(CartItem("prod2", "Product 2", 1))  # Correct
    manager.current_state.add_item(CartItem("prod4", "Product 4", 1))  # Shouldn't be there

    print("Current state:")
    print(manager.current_state.get_summary())
    print()

    # Calculate diff
    actions = manager.calculate_diff()

    print("Required actions:")
    for action in actions:
        print(f"  • {action}")
    print()

    assert len(actions) == 3  # Add prod3, fix prod1 quantity, remove prod4
    print("✅ Diff calculation correct\n")

    # Show progress
    print(manager.get_progress_summary())
    print()


def test_cart_manager_meal_plan():
    """Test cart manager with meal plan"""
    print("=" * 60)
    print("TEST 3: CartManager with Meal Plan")
    print("=" * 60 + "\n")

    # Generate a meal plan
    db = NutritionalDatabase()
    goal = MacroGoal(protein_g=150, fat_g=60, carbs_g=300)
    plan = generate_meal_plan(goal, db, diversity_weight=0.2, max_products=5)

    print(f"Generated meal plan: {plan.plan_id}")
    print(f"Products: {plan.num_products}")
    print()

    # Create cart manager and set target
    manager = CartManager()
    manager.set_target_from_meal_plan(plan)

    print("Target state from meal plan:")
    print(manager.target_state.get_summary())
    print()

    # Calculate what needs to be done
    actions = manager.calculate_diff()

    print("Actions needed (starting from empty cart):")
    for action in actions:
        print(f"  • {action}")
    print()

    assert len(actions) == plan.num_products
    print("✅ Meal plan integration correct\n")

    print()


def test_browser_agent_init():
    """Test browser agent initialization"""
    print("=" * 60)
    print("TEST 4: BrowserAgent Initialization")
    print("=" * 60 + "\n")

    # Test initialization without launching
    agent = BrowserAgent(
        base_url="https://www.perekrestok.ru",
        user_data_dir="./user_data",
        headless=False,
    )

    print(f"Base URL: {agent.base_url}")
    print(f"User data dir: {agent.user_data_dir}")
    print(f"Headless: {agent.headless}")
    print()

    assert agent.base_url == "https://www.perekrestok.ru"
    assert agent.playwright is None  # Not launched yet
    print("✅ BrowserAgent initialization correct\n")

    print("Note: Browser launch not tested (requires Playwright)")
    print()


def test_action_primitives():
    """Test action primitive functions"""
    print("=" * 60)
    print("TEST 5: Action Primitives")
    print("=" * 60 + "\n")

    from agents.actions import normalize_text

    # Test text normalization
    test_cases = [
        ("  Hello   World  ", "hello world"),
        ("UPPERCASE", "uppercase"),
        ("Mixed  Case   Text", "mixed case text"),
        ("  \t Tabs\n  Newlines  ", "tabs newlines"),
    ]

    print("Testing normalize_text():")
    for input_text, expected in test_cases:
        result = normalize_text(input_text)
        assert result == expected, f"Failed: '{input_text}' -> '{result}' (expected '{expected}')"
        print(f"  ✅ '{input_text}' -> '{result}'")

    print()
    print("✅ Action primitives working correctly\n")
    print()


def test_execution_report():
    """Test execution report"""
    print("=" * 60)
    print("TEST 6: Execution Report")
    print("=" * 60 + "\n")

    from executor import ExecutionReport, ExecutionResult, ExecutionStatus
    from datetime import datetime

    # Create a report
    report = ExecutionReport(
        plan_id="test_plan_001",
        status=ExecutionStatus.PARTIAL,
        total_products=3,
        successful=2,
        failed=1,
        started_at=datetime.now(),
        completed_at=datetime.now(),
        total_duration_seconds=45.2,
    )

    # Add results
    report.results.append(ExecutionResult(
        product_id="prod1",
        product_name="Product 1",
        quantity_requested=2,
        quantity_added=2,
        success=True,
        duration_seconds=15.3,
    ))

    report.results.append(ExecutionResult(
        product_id="prod2",
        product_name="Product 2",
        quantity_requested=1,
        quantity_added=1,
        success=True,
        duration_seconds=12.1,
    ))

    report.results.append(ExecutionResult(
        product_id="prod3",
        product_name="Product 3",
        quantity_requested=1,
        quantity_added=0,
        success=False,
        error="Product not found",
        duration_seconds=17.8,
    ))

    # Test success rate
    assert report.success_rate == 66.67 or abs(report.success_rate - 66.67) < 0.01
    print(f"Success rate: {report.success_rate:.1f}%")
    print("✅ Success rate calculation correct\n")

    # Test summary
    summary = report.get_summary()
    print("Execution report summary:")
    print(summary)
    print()


def test_cart_action_types():
    """Test cart action types"""
    print("=" * 60)
    print("TEST 7: Cart Action Types")
    print("=" * 60 + "\n")

    # Test different action types
    actions = [
        CartAction(CartActionType.ADD, "prod1", "Product 1", quantity=2),
        CartAction(CartActionType.REMOVE, "prod2", "Product 2"),
        CartAction(CartActionType.INCREASE, "prod3", "Product 3", quantity=1),
        CartAction(CartActionType.DECREASE, "prod4", "Product 4", quantity=1),
        CartAction(CartActionType.SET_QUANTITY, "prod5", "Product 5", target_quantity=5),
    ]

    print("Cart actions:")
    for action in actions:
        print(f"  • {action}")

    print()
    print("✅ All action types working\n")
    print()


def main():
    """Run all tests"""
    print("\n" + "=" * 60)
    print("PHASE 3 TEST SUITE: AGENT-BASED NAVIGATION")
    print("=" * 60 + "\n")

    try:
        test_cart_manager_basic()
        test_cart_manager_diff()
        test_cart_manager_meal_plan()
        test_browser_agent_init()
        test_action_primitives()
        test_execution_report()
        test_cart_action_types()

        print("=" * 60)
        print("✅ ALL TESTS COMPLETED")
        print("=" * 60)
        print("\nNote: Browser automation tests require manual execution")
        print("Use test_browser_live.py for live browser testing")
        print()

    except Exception as e:
        print("\n" + "=" * 60)
        print(f"❌ TEST FAILED: {e}")
        print("=" * 60)
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
