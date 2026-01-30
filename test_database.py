#!/usr/bin/env python3
"""
Test script for nutritional database

This script tests:
- Database loading
- Product queries
- Filtering operations
- Statistics generation
"""

from meal_planner import NutritionalDatabase, MacroGoal


def test_database_loading():
    """Test database loading"""
    print("=" * 60)
    print("TEST 1: Database Loading")
    print("=" * 60)

    db = NutritionalDatabase()
    print(f"✅ Database loaded successfully")
    print(f"   Version: {db.version}")
    print(f"   Last updated: {db.last_updated}")
    print(f"   Total products: {len(db.products)}")
    print()

    return db


def test_product_queries(db: NutritionalDatabase):
    """Test product query functions"""
    print("=" * 60)
    print("TEST 2: Product Queries")
    print("=" * 60)

    # Get all products
    all_products = db.get_all_products()
    print(f"✅ Get all products: {len(all_products)} products")

    # Get by ID
    product = db.get_product_by_id("turkey_breast_001")
    if product:
        print(f"✅ Get by ID: {product.name}")
        print(f"   Protein: {product.nutrition_per_100g.protein_g}g/100g")
        print(f"   Total protein in package: {product.total_nutrition.protein_g}g")

    # Search by name
    results = db.search_by_name("индейка")
    print(f"✅ Search by name 'индейка': {len(results)} results")

    print()


def test_filtering(db: NutritionalDatabase):
    """Test filtering operations"""
    print("=" * 60)
    print("TEST 3: Filtering Operations")
    print("=" * 60)

    # High protein products
    high_protein = db.get_high_protein_products(min_protein=20.0)
    print(f"✅ High protein products (>20g): {len(high_protein)} products")
    for p in high_protein[:3]:
        print(f"   - {p.name}: {p.nutrition_per_100g.protein_g}g protein/100g")

    # High carb products
    high_carb = db.get_high_carb_products(min_carbs=50.0)
    print(f"✅ High carb products (>50g): {len(high_carb)} products")
    for p in high_carb[:3]:
        print(f"   - {p.name}: {p.nutrition_per_100g.carbs_g}g carbs/100g")

    # Products by category
    protein_products = db.get_products_by_category("protein")
    print(f"✅ Protein category: {len(protein_products)} products")

    # Filter by tags
    lean_products = db.get_products_by_tags(["lean"])
    print(f"✅ Lean products: {len(lean_products)} products")

    # Low calorie products
    low_cal = db.get_low_calorie_products(max_calories=100.0)
    print(f"✅ Low calorie products (<100 kcal): {len(low_cal)} products")

    print()


def test_macro_goal():
    """Test MacroGoal functionality"""
    print("=" * 60)
    print("TEST 4: Macro Goal")
    print("=" * 60)

    # Create a goal
    goal = MacroGoal(protein_g=180, fat_g=80, carbs_g=490)
    print(f"✅ Created macro goal:")
    print(f"   Protein: {goal.protein_g}g")
    print(f"   Fat: {goal.fat_g}g")
    print(f"   Carbs: {goal.carbs_g}g")
    print(f"   Calories: {goal.calories_kcal:.0f} kcal (auto-calculated)")
    print(f"   Tolerance: ±{goal.tolerance_percent}%")

    # Check tolerance ranges
    protein_range = goal.get_tolerance_range(goal.protein_g)
    print(f"✅ Protein tolerance range: {protein_range[0]:.1f}g - {protein_range[1]:.1f}g")

    print()


def test_statistics(db: NutritionalDatabase):
    """Test statistics generation"""
    print("=" * 60)
    print("TEST 5: Database Statistics")
    print("=" * 60)

    db.print_stats()


def test_product_nutrition_calculation(db: NutritionalDatabase):
    """Test nutrition calculations"""
    print("=" * 60)
    print("TEST 6: Nutrition Calculations")
    print("=" * 60)

    # Get turkey product
    turkey = db.get_product_by_id("turkey_breast_001")
    if turkey:
        print(f"Product: {turkey.name}")
        print(f"Weight: {turkey.weight_g}g")
        print()
        print(f"Per 100g:")
        print(f"  Protein: {turkey.nutrition_per_100g.protein_g}g")
        print(f"  Fat: {turkey.nutrition_per_100g.fat_g}g")
        print(f"  Carbs: {turkey.nutrition_per_100g.carbs_g}g")
        print()
        print(f"Per package (500g):")
        total = turkey.total_nutrition
        print(f"  Protein: {total.protein_g}g")
        print(f"  Fat: {total.fat_g}g")
        print(f"  Carbs: {total.carbs_g}g")
        print()
        print(f"For 3 packages:")
        total_3 = turkey.get_nutrition_for_quantity(3)
        print(f"  Protein: {total_3.protein_g}g")
        print(f"  Fat: {total_3.fat_g}g")
        print(f"  Carbs: {total_3.carbs_g}g")
        print(f"  Calories: {total_3.calories_kcal:.0f} kcal")

    print()


def main():
    """Run all tests"""
    print()
    print("🧪 NUTRITIONAL DATABASE TEST SUITE")
    print()

    try:
        # Test 1: Load database
        db = test_database_loading()

        # Test 2: Product queries
        test_product_queries(db)

        # Test 3: Filtering
        test_filtering(db)

        # Test 4: Macro goal
        test_macro_goal()

        # Test 5: Statistics
        test_statistics(db)

        # Test 6: Nutrition calculations
        test_product_nutrition_calculation(db)

        print()
        print("=" * 60)
        print("✅ ALL TESTS PASSED")
        print("=" * 60)
        print()

    except Exception as e:
        print()
        print("=" * 60)
        print(f"❌ TEST FAILED: {e}")
        print("=" * 60)
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
