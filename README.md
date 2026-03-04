# Order Agent: Goal-Based Meal Planning with Browser Automation

Automated meal planning and grocery ordering system that generates optimal product selections based on nutritional goals and executes orders via browser automation.

---

## 🎯 What It Does

**Input:** "muscle gain: 180g protein, 80g fat, 490g carbs"

**Output:** Automatically selected products added to your online grocery cart

### Complete Workflow

```python
# 1. Parse nutritional goal
from meal_planner import parse_goal
goal = parse_goal("muscle gain: 180g protein, 80g fat, 490g carbs")

# 2. Generate meal plan (AI-optimized product selection)
from meal_planner import generate_meal_plan
plan = generate_meal_plan(goal, diversity_weight=0.3)

# 3. Execute plan (browser automation)
from executor import PlanExecutor
executor = PlanExecutor()
report = executor.execute_meal_plan(plan, wait_for_login=True)

# 4. View results
print(report.get_summary())
# Success rate: 85% (17/20 products added)
```

---

## ✅ Project Status

### Phase 1: Data Foundation ✅ **COMPLETE**
- ✅ Nutritional database with 25 products
- ✅ 8 food categories (protein, grain, dairy, etc.)
- ✅ Nutrition per 100g for all products
- ✅ Database query and filtering system

### Phase 2: Meal Planning Algorithm ✅ **COMPLETE**
- ✅ Natural language goal parsing
- ✅ 8 preset goals (muscle gain, fat loss, keto, etc.)
- ✅ Greedy optimization algorithm with diversity
- ✅ Historical tracking (prevents repetitive meals)
- ✅ Meal plan validation system

### Phase 3: Agent-Based Navigation ✅ **COMPLETE**
- ✅ BrowserAgent class (Playwright automation)
- ✅ 20 reusable action primitives
- ✅ CartManager (state tracking)
- ✅ PlanExecutor (orchestration)
- ✅ Execution reporting system

### Phase 4: Execution Refinement 🚧 **PLANNED**
- ⏳ Cart verification implementation
- ⏳ Retry logic with exponential backoff
- ⏳ Session recovery
- ⏳ Product substitution
- ⏳ Recovery strategies

### Phase 5: CLI & Integration 🚧 **PLANNED**
- ⏳ Unified CLI interface
- ⏳ Interactive mode
- ⏳ Configuration management
- ⏳ User documentation
- ⏳ Final integration

---

## 📦 Installation

```bash
# Clone repository
cd order-agent

# Activate existing venv
source venv/bin/activate

# Dependencies already installed:
# - playwright (browser automation)
# - All standard library modules
```

---

## 🚀 Quick Start

### 1. Run Tests
```bash
# Test database (Phase 1)
python test_database.py

# Test meal planning (Phase 2)
python test_phase2.py

# Test agent navigation (Phase 3)
python test_phase3.py
```

### 2. Generate Meal Plan
```python
from meal_planner import parse_goal, generate_meal_plan

# Use preset goal
goal = parse_goal("muscle gain")

# Or custom goal
goal = parse_goal("180g protein, 80g fat, 490g carbs")

# Generate plan
plan = generate_meal_plan(goal, diversity_weight=0.3)

# View summary
print(plan.get_summary())
```

### 3. Execute Plan (Browser Automation)
```python
from executor import PlanExecutor

executor = PlanExecutor()
report = executor.execute_meal_plan(
    meal_plan=plan,
    wait_for_login=True,  # Pause for manual login
)

print(report.get_summary())
```

---

## 📊 Features

### Nutritional Database
- **25 products** with complete macro data
- **8 categories:** protein, grain, dairy, nuts, fruit, vegetable, fat, supplement
- **Filtering:** By macros, category, tags, perishability
- **Queries:** 15+ query functions for product search

### Goal Parsing
- **Natural language:** "180g protein, 80g fat, 490g carbs"
- **8 presets:** muscle_gain, fat_loss, keto, maintenance, etc.
- **Validation:** Prevents unrealistic goals
- **Interactive builder:** CLI wizard for goal creation

### Meal Planning
- **Greedy optimization:** Fast (<100ms) macro-fitting
- **Diversity scoring:** Prevents repetitive meals
- **Historical tracking:** 7-day lookback
- **Validation:** Checks tolerance, diversity, budget
- **Configurable:** diversity_weight, max_products, tolerance

### Browser Automation
- **Persistent context:** Maintains login across sessions
- **Smart matching:** Keyword-based product search
- **Fallback strategies:** Multiple selector attempts
- **Quantity management:** Automatic +/- button clicking
- **Cart state tracking:** Tracks expected vs actual

### Execution
- **Orchestration:** Coordinates browser + cart manager
- **Progress tracking:** Real-time status updates
- **Detailed reports:** Success rates, durations, errors
- **Legacy compatibility:** Works with old product lists

---

## 🎯 Preset Goals

| Preset | Protein | Fat | Carbs | Calories | Use Case |
|--------|---------|-----|-------|----------|----------|
| muscle_gain | 180g | 80g | 490g | 3400 | Bulking |
| muscle_gain_aggressive | 200g | 90g | 550g | 3810 | Aggressive bulk |
| fat_loss | 150g | 50g | 150g | 1650 | Cutting |
| maintenance | 140g | 70g | 280g | 2310 | Maintenance |
| keto | 120g | 150g | 30g | 1950 | Ketogenic |
| low_carb | 150g | 100g | 100g | 1900 | Low-carb |
| high_carb | 130g | 50g | 400g | 2570 | Endurance |
| endurance | 120g | 60g | 450g | 2820 | Marathon |

---

## 📁 Project Structure

```
order-agent/
├── meal_planner/              # Phase 1 & 2
│   ├── database.py            # Product database queries
│   ├── models.py              # Data models
│   ├── goal_parser.py         # Natural language parsing
│   ├── product_selector.py    # Optimization algorithm
│   └── validator.py           # Plan validation
├── agents/                    # Phase 3
│   ├── browser_agent.py       # Browser automation
│   ├── cart_manager.py        # Cart state tracking
│   └── actions.py             # Action primitives
├── executor/                  # Phase 3
│   └── plan_executor.py       # Orchestration
├── nutritional_db.json        # 25 products with macros
├── products.json              # Legacy product list
├── add_2_cart.py              # Legacy script (Phase 0)
├── test_database.py           # Phase 1 tests
├── test_phase2.py             # Phase 2 tests
├── test_phase3.py             # Phase 3 tests
├── example_usage.py           # Database examples
├── example_meal_planning.py   # Meal planning examples
└── README.md                  # This file
```

---

## 📖 Documentation

- **ARCHITECTURE.md** - Full 5-phase system design (22KB)
- **PHASE1_COMPLETE.md** - Data foundation technical report (9KB)
- **PHASE2_COMPLETE.md** - Meal planning technical report (14KB)
- **PHASE3_COMPLETE.md** - Agent navigation technical report (14KB)
- **README_PHASE2.md** - Phase 2 quick start guide (6KB)

---

## 🧪 Testing

All tests passing:

```bash
# Phase 1: Database (6 tests)
$ python test_database.py
✅ Database Loading
✅ Product Queries
✅ Filtering Operations
✅ Macro Goal
✅ Database Statistics
✅ Nutrition Calculations

# Phase 2: Meal Planning (7 tests)
$ python test_phase2.py
✅ Goal Parsing
✅ Preset Goals
✅ Meal Plan Generation
✅ Meal Plan Validation
✅ Diversity Comparison
✅ Small Goal (Fat Loss)
✅ Goal Validation

# Phase 3: Agent Navigation (7 tests)
$ python test_phase3.py
✅ CartManager Basic Operations
✅ CartManager Diff Calculation
✅ CartManager with Meal Plan
✅ BrowserAgent Initialization
✅ Action Primitives
✅ Execution Report
✅ Cart Action Types
```

**Total:** 20 test suites, all passing ✅

---

## 🎬 Examples

### Example 1: Database Queries
```python
from meal_planner import NutritionalDatabase

db = NutritionalDatabase()

# Find high protein foods
high_protein = db.get_high_protein_products(min_protein=20.0)
for product in high_protein:
    print(f"{product.name}: {product.nutrition_per_100g.protein_g}g/100g")
```

### Example 2: Generate Meal Plan
```python
from meal_planner import parse_goal, generate_meal_plan

goal = parse_goal("muscle gain")
plan = generate_meal_plan(goal, diversity_weight=0.3)

print(f"Products: {plan.num_products}")
print(f"Variance: {plan.variance_percent:.1f}%")
print(f"Diversity: {plan.diversity_score:.2f}")
```

### Example 3: Execute Plan
```python
from executor import PlanExecutor

executor = PlanExecutor(headless=False)
report = executor.execute_meal_plan(plan, wait_for_login=True)

print(f"Success rate: {report.success_rate}%")
print(f"Duration: {report.total_duration_seconds:.1f}s")
```

### Example 4: Legacy Product List
```python
from executor import PlanExecutor
import json

# Load legacy format
with open("products.json") as f:
    data = json.load(f)

executor = PlanExecutor()
report = executor.execute_product_list(
    products=data["products"],
    wait_for_login=True,
)

print(report.get_summary())
```

---

## 🔧 Configuration

### Browser Settings
```python
from agents import BrowserAgent

agent = BrowserAgent(
    base_url="https://www.perekrestok.ru",
    user_data_dir="./user_data",  # Persistent login
    headless=False,               # Show browser
)
```

### Meal Planning Settings
```python
plan = generate_meal_plan(
    goal=goal,
    diversity_weight=0.3,    # 0.0-1.0 (higher = more variety)
    max_products=15,         # Max unique products
    prefer_fresh=True,       # Prefer perishable items
)
```

### Execution Settings
```python
executor = PlanExecutor(
    base_url="https://www.perekrestok.ru",
    user_data_dir="./user_data",
    headless=False,
)

report = executor.execute_meal_plan(
    meal_plan=plan,
    wait_for_login=True,     # Pause for manual login
    retry_failed=False,      # Retry failures (not impl)
)
```

---

## 📊 Performance

| Operation | Time | Notes |
|-----------|------|-------|
| Database load | <50ms | 25 products |
| Goal parsing | <1ms | All formats |
| Meal plan generation | <100ms | Greedy algorithm |
| Product search | 5-10s | Per product |
| Add to cart | 2-3s | Per action |
| Full execution (5 products) | 30-45s | Including waits |

---

## 🐛 Known Limitations

### Phase 3 (Current)
1. **Cart verification incomplete** - `verify_cart()` is a stub
2. **No retry logic** - Failed products not retried automatically
3. **No recovery strategies** - Manual intervention needed
4. **Single-threaded** - Products added sequentially
5. **Russian site only** - Hardcoded for Perekrestok.ru

### Database
1. **Prices not filled** - All `price_rub` fields are `null`
2. **Limited products** - Only 25 products in database
3. **Large packages** - 1kg products dominate selections
4. **Manual data** - Nutrition requires manual research

### Algorithm
1. **Simple optimization** - Greedy, not exact
2. **Low diversity** - 2-4 products typical due to package sizes
3. **No micro-optimization** - Only tracks macros, not vitamins/minerals
4. **No meal grouping** - Products not grouped by meal

---

## 🚀 Future Enhancements

### Phase 4 (Planned)
- Complete cart verification
- Retry logic with exponential backoff
- Session expiration handling
- Product substitution (alternatives)
- Recovery strategies

### Post-MVP
- Multi-day meal planning (weekly plans)
- Recipe integration (meal suggestions)
- Price optimization (minimize cost)
- LLM-powered matching (GPT-4 for fuzzy matching)
- Multi-store support (beyond Perekrestok)
- Mobile app (barcode scanning)
- Social features (share meal plans)

---

## 📝 Version History

| Version | Phase | Status | Date |
|---------|-------|--------|------|
| 1.0 | Phase 1: Data Foundation | ✅ Complete | 2026-01-30 |
| 2.0 | Phase 2: Meal Planning | ✅ Complete | 2026-01-30 |
| 3.0 | Phase 3: Agent Navigation | ✅ Complete | 2026-01-30 |
| 4.0 | Phase 4: Execution Refinement | 🚧 Planned | TBD |
| 5.0 | Phase 5: CLI & Integration | 🚧 Planned | TBD |

---

## 🤝 Contributing

This is a personal project for automated grocery ordering. Not currently accepting contributions.

---

## 📄 License

Private project - all rights reserved.

---

## 🙏 Acknowledgments

- **Playwright** - Browser automation framework
- **Perekrestok.ru** - Target grocery website
- **USDA FoodData** - Nutritional data source

---

## 📧 Contact

Questions about the architecture? Review the documentation:
- ARCHITECTURE.md - Full system design
- PHASE*_COMPLETE.md - Technical reports for each phase

---

**Status:** 3 out of 5 phases complete (60% done)
**Next:** Phase 4 - Execution Refinement & Recovery Strategies


#### collect.py
Не все из списка есть, но отмечает будто добавил 
