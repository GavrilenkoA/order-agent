# Quick Start Guide

## 🚀 Get Started in 3 Commands

```bash
# 1. Activate environment
source venv/bin/activate

# 2. Run demo (shows full workflow without browser)
python demo_full_workflow.py

# 3. Run live execution (opens browser, adds to cart)
python execute_live.py
```

---

## 📋 What You Just Built

### Phase 1: Nutritional Database ✅
- 25 products with complete macro data
- 8 food categories
- Filtering and query system

### Phase 2: Meal Planning ✅
- Natural language goal parsing
- 8 preset goals
- Optimization algorithm with diversity
- Historical tracking

### Phase 3: Browser Automation ✅
- BrowserAgent class
- 20 action primitives
- CartManager state tracking
- Execution orchestration

---

## 🎯 Quick Examples

### Example 1: Generate a Meal Plan
```python
from meal_planner import parse_goal, generate_meal_plan

# Parse goal
goal = parse_goal("muscle gain")
# or
goal = parse_goal("180g protein, 80g fat, 490g carbs")

# Generate plan
plan = generate_meal_plan(goal, diversity_weight=0.3)

# View summary
print(plan.get_summary())
```

### Example 2: Execute Plan (Browser)
```python
from executor import PlanExecutor

executor = PlanExecutor()
report = executor.execute_meal_plan(plan, wait_for_login=True)

print(f"Success rate: {report.success_rate}%")
```

### Example 3: Query Database
```python
from meal_planner import NutritionalDatabase

db = NutritionalDatabase()

# Find high protein foods
high_protein = db.get_high_protein_products(min_protein=20.0)
for product in high_protein:
    print(f"{product.name}: {product.nutrition_per_100g.protein_g}g/100g")
```

---

## 🧪 Run Tests

```bash
# Test database (Phase 1)
python test_database.py

# Test meal planning (Phase 2)
python test_phase2.py

# Test agent navigation (Phase 3)
python test_phase3.py

# All should pass ✅
```

---

## 🎁 Available Presets

| Preset | Protein | Fat | Carbs | Calories |
|--------|---------|-----|-------|----------|
| muscle_gain | 180g | 80g | 490g | 3400 |
| fat_loss | 150g | 50g | 150g | 1650 |
| keto | 120g | 150g | 30g | 1950 |
| maintenance | 140g | 70g | 280g | 2310 |
| low_carb | 150g | 100g | 100g | 1900 |
| high_carb | 130g | 50g | 400g | 2570 |
| endurance | 120g | 60g | 450g | 2820 |

---

## 📂 Key Files

### Scripts to Run
- `demo_full_workflow.py` - Full demo without browser
- `execute_live.py` - Live browser execution
- `test_*.py` - Test suites

### Modules
- `meal_planner/` - Database, goal parsing, optimization
- `agents/` - Browser automation, cart management
- `executor/` - Execution orchestration

### Data
- `nutritional_db.json` - 25 products with macros
- `products.json` - Legacy product list

### Documentation
- `README.md` - Complete project overview
- `ARCHITECTURE.md` - Full system design
- `PHASE*_COMPLETE.md` - Technical reports

---

## 🔧 Configuration Options

### Meal Planning
```python
plan = generate_meal_plan(
    goal=goal,
    diversity_weight=0.3,    # 0.0-1.0 (higher = more variety)
    max_products=15,         # Max unique products
    prefer_fresh=True,       # Prefer perishable items
)
```

### Browser Execution
```python
executor = PlanExecutor(
    base_url="https://www.perekrestok.ru",
    user_data_dir="./user_data",  # Persistent login
    headless=False,               # Show browser
)
```

---

## ⚡ Quick Commands

```bash
# See all examples
python example_usage.py          # Database examples
python example_meal_planning.py  # Meal planning examples

# Run full demo
python demo_full_workflow.py

# Live execution (requires browser)
python execute_live.py

# Legacy script (Phase 0)
python add_2_cart.py
```

---

## 🐛 Troubleshooting

### "ModuleNotFoundError: No module named 'playwright'"
```bash
source venv/bin/activate
# Playwright should already be installed
```

### "Database not found"
```bash
# Should be in project root
ls nutritional_db.json
```

### Browser doesn't open
```bash
# Make sure headless=False
executor = PlanExecutor(headless=False)
```

---

## 📊 Performance

| Operation | Time |
|-----------|------|
| Goal parsing | <1ms |
| Meal plan generation | <100ms |
| Product search (browser) | 5-10s per product |
| Add to cart | 2-3s per action |
| Full execution (5 products) | 30-45s |

---

## 🎬 Try It Now!

### Demo Mode (No Browser)
```bash
python demo_full_workflow.py
```
Shows complete workflow with:
- Goal parsing
- Meal plan generation
- Validation
- Cart manager setup
- Execution plan

### Live Mode (With Browser)
```bash
python execute_live.py
```
Actually executes:
- Opens browser
- Navigates to Perekrestok.ru
- Waits for login
- Adds products to cart
- Generates report

---

## 📖 Learn More

- **README.md** - Project overview
- **ARCHITECTURE.md** - Full system design
- **PHASE1_COMPLETE.md** - Database details
- **PHASE2_COMPLETE.md** - Meal planning details
- **PHASE3_COMPLETE.md** - Browser automation details

---

## 🚀 Next Steps

1. **Run the demo** → `python demo_full_workflow.py`
2. **Test live execution** → `python execute_live.py`
3. **Explore the code** → Check out `meal_planner/` and `agents/`
4. **Customize** → Try different goals and settings
5. **Build Phase 4** → Add retry logic and cart verification

---

## ✅ System Status

**Phase 1:** ✅ Complete (Database)
**Phase 2:** ✅ Complete (Meal Planning)
**Phase 3:** ✅ Complete (Browser Automation)
**Phase 4:** 🚧 Planned (Execution Refinement)
**Phase 5:** 🚧 Planned (CLI & Integration)

**You're at:** 60% complete (3 of 5 phases done)

---

## 🎉 You're Ready!

The system is fully functional for:
- ✅ Parsing goals from natural language
- ✅ Generating optimized meal plans
- ✅ Executing plans with browser automation
- ✅ Tracking cart state
- ✅ Generating execution reports

**Go try it out!** 🚀
