# Goal-Based Meal Planning Architecture

## Overview
Transform the current keyword-based product search into an intelligent meal planning system that selects products based on nutritional goals (macros: protein, fat, carbs).

---

## Current State vs. Target State

### Current Architecture
```
products.json (manual product list)
    ↓
Search by name + weight
    ↓
Keyword matching
    ↓
Add to cart
```

### Target Architecture
```
nutritional_database.json (products with macros)
    ↓
Goal specification (e.g., "180g protein, 80g fat, 490g carbs")
    ↓
Meal planning algorithm (diverse combinations)
    ↓
Agent-based navigation & cart management
    ↓
Meal plan execution
```

---

## Core Components

### 1. Data Layer

#### 1.1 Nutritional Database (`nutritional_db.json`)
```json
{
  "products": [
    {
      "id": "turkey_breast_001",
      "name": "Филе индейки охлаждённое",
      "weight_g": 500,
      "price_rub": 450,
      "search_keywords": ["индейка", "филе", "500"],
      "nutrition_per_100g": {
        "protein_g": 21.0,
        "fat_g": 1.5,
        "carbs_g": 0.0,
        "calories_kcal": 98
      },
      "category": "protein",
      "tags": ["lean", "poultry", "fresh"],
      "perishable": true,
      "min_quantity": 1,
      "max_quantity": 10
    }
  ]
}
```

#### 1.2 Meal Plans Database (`meal_plans/`)
Store generated meal plans with execution history:
```json
{
  "plan_id": "2026-01-30_muscle_gain_001",
  "goal": {
    "protein_g": 180,
    "fat_g": 80,
    "carbs_g": 490,
    "calories_kcal": 3380
  },
  "products": [
    {"product_id": "turkey_breast_001", "quantity": 2, "macros": {...}},
    {"product_id": "rice_brown_002", "quantity": 3, "macros": {...}}
  ],
  "total_macros": {...},
  "variance_percent": 2.5,
  "diversity_score": 0.85,
  "created_at": "2026-01-30T10:00:00Z",
  "executed": false
}
```

---

### 2. Meal Planning Engine

#### 2.1 Goal Parser (`meal_planner/goal_parser.py`)
Parse natural language goals into structured targets:
```python
def parse_goal(goal_text: str) -> MacroGoal:
    """
    Input: "muscle gain: 180g protein, 80g fat, 490g carbs"
    Output: MacroGoal(protein=180, fat=80, carbs=490, tolerance=5)
    """
```

#### 2.2 Product Selector (`meal_planner/product_selector.py`)
Algorithm: **Constraint Satisfaction with Diversity Optimization**

**Approach:**
1. **Category-based pre-filtering**
   - Group products by macro profile (high-protein, high-carb, high-fat, balanced)
   - Filter by availability, price constraints, dietary restrictions

2. **Knapsack-inspired optimization**
   - Treat macro targets as multi-dimensional knapsack constraints
   - Use integer linear programming (ILP) or genetic algorithms
   - Objective function: Minimize `|target - actual|` across all macros

3. **Diversity injection**
   - Penalize repeated products across consecutive meal plans
   - Track historical selections in `meal_history.json`
   - Introduce randomness in equivalent-macro product choices
   - Category quotas: e.g., max 40% calories from single category

**Pseudocode:**
```python
def generate_meal_plan(goal: MacroGoal, diversity_weight: float = 0.3) -> MealPlan:
    candidates = load_product_database()
    history = load_meal_history(days=7)

    # Phase 1: Greedy macro fitting
    selected = []
    remaining_macros = goal.copy()

    while not macros_satisfied(remaining_macros):
        # Score products by macro contribution and diversity
        scores = []
        for product in candidates:
            macro_score = calculate_macro_fit(product, remaining_macros)
            diversity_score = calculate_diversity(product, history, selected)
            total_score = (1 - diversity_weight) * macro_score + diversity_weight * diversity_score
            scores.append((product, total_score))

        # Select best product
        best_product = max(scores, key=lambda x: x[1])[0]
        quantity = optimize_quantity(best_product, remaining_macros)
        selected.append((best_product, quantity))
        remaining_macros -= product.macros * quantity

    # Phase 2: Refinement (swap products to reduce variance)
    return refine_meal_plan(selected, goal)

def calculate_diversity(product, history, current_selection):
    """Lower score for recently used or already-selected products"""
    recency_penalty = sum(1 for h in history if product.id in h)
    duplication_penalty = sum(1 for s in current_selection if s.id == product.id)
    category_balance = calculate_category_distribution(current_selection + [product])
    return 1.0 / (1 + recency_penalty + duplication_penalty) * category_balance
```

#### 2.3 Meal Plan Validator (`meal_planner/validator.py`)
Ensure plans meet constraints:
- Macro targets within tolerance (default ±5%)
- Budget constraints (if specified)
- Perishability balance (fresh vs. frozen ratios)
- Category diversity (no single-food-group plans)

---

### 3. Agent-Based Navigation System

#### 3.1 Browser Agent (`agents/browser_agent.py`)
Enhanced Playwright agent with stateful navigation:

```python
class BrowserAgent:
    def __init__(self, context: PlaywrightContext):
        self.context = context
        self.current_page = None
        self.cart_state = CartState()

    async def search_product(self, query: str) -> List[ProductCard]:
        """Navigate to search, return product cards"""

    async def add_to_cart(self, product_card: ProductCard, quantity: int) -> bool:
        """Click add button, handle quantity, verify cart update"""

    async def verify_cart_contents(self) -> List[CartItem]:
        """Navigate to cart, parse all items"""

    async def adjust_quantity(self, product_id: str, new_quantity: int):
        """Modify existing cart item quantity"""

    async def remove_from_cart(self, product_id: str):
        """Remove item from cart"""
```

#### 3.2 Action Primitives (`agents/actions.py`)
Low-level reusable actions:
```python
async def click_button(page, selector, wait_for_navigation=False)
async def fill_input(page, selector, text, clear_first=True)
async def wait_for_element(page, selector, timeout=5000)
async def extract_text(page, selector) -> str
async def extract_all_text(page, selector) -> List[str]
async def scroll_to_element(page, selector)
async def hover_element(page, selector)
```

#### 3.3 Cart Manager (`agents/cart_manager.py`)
Stateful cart tracking:
```python
class CartManager:
    def __init__(self):
        self.items: Dict[str, CartItem] = {}
        self.target_state: Dict[str, int] = {}

    def set_target(self, meal_plan: MealPlan):
        """Set target cart state from meal plan"""

    def calculate_diff(self) -> CartDiff:
        """Compare current cart to target, return actions needed"""

    def update_state(self, action: CartAction):
        """Update internal state after successful action"""
```

---

### 4. Execution Orchestrator

#### 4.1 Plan Executor (`executor/plan_executor.py`)
Main execution loop:
```python
async def execute_meal_plan(plan: MealPlan, browser: BrowserAgent):
    cart_manager = CartManager()
    cart_manager.set_target(plan)

    for product, quantity in plan.products:
        try:
            # Search for product
            results = await browser.search_product(product.search_query)

            # Match product using existing keyword algorithm
            matched = match_product(results, product.search_keywords)

            if not matched:
                log_failure(product, "not found")
                continue

            # Add to cart
            success = await browser.add_to_cart(matched, quantity)

            if success:
                cart_manager.update_state(AddAction(product, quantity))
                log_success(product)
            else:
                log_failure(product, "add failed")

        except Exception as e:
            log_error(product, e)
            # Decision: continue or abort?

    # Verify final cart state
    actual_cart = await browser.verify_cart_contents()
    report = generate_execution_report(cart_manager.target_state, actual_cart)
    return report
```

#### 4.2 Recovery Strategies (`executor/recovery.py`)
Handle failures gracefully:
- **Product not found:** Try alternative products with similar macros
- **Cart action failed:** Retry with exponential backoff
- **Session expired:** Re-authenticate and resume
- **Macro target unreachable:** Partial plan completion with report

---

### 5. User Interface

#### 5.1 CLI Interface (`cli.py`)
```bash
# Generate meal plan from goal
python cli.py plan --goal "180g protein, 80g fat, 490g carbs" --diversity high

# Execute existing plan
python cli.py execute --plan-id "2026-01-30_muscle_gain_001"

# Show nutrition database stats
python cli.py db-stats

# Add product to nutrition database
python cli.py add-product --interactive
```

#### 5.2 Interactive Goal Builder
```python
def interactive_goal_builder():
    """
    Wizard-style goal creation:
    1. Select goal type (muscle gain, fat loss, maintenance, custom)
    2. Input macros (auto-calculate from presets or manual)
    3. Set constraints (budget, dietary restrictions, etc.)
    4. Preview sample plan
    5. Save and execute
    """
```

---

## Implementation Phases

### Phase 1: Data Foundation (Week 1)
- [ ] Create `nutritional_db.json` schema
- [ ] Migrate existing products from `products.json` to nutritional format
- [ ] Add nutritional data for 20-30 common products (manual research)
- [ ] Implement product database loader and query functions

### Phase 2: Meal Planning Algorithm (Week 2)
- [ ] Implement `goal_parser.py` (parse macro goals)
- [ ] Build basic `product_selector.py` (greedy macro fitting)
- [ ] Add diversity scoring and historical tracking
- [ ] Create `meal_plan_validator.py`
- [ ] Unit tests for optimization algorithm

### Phase 3: Agent Navigation (Week 3)
- [ ] Refactor existing Playwright code into `BrowserAgent` class
- [ ] Implement action primitives library
- [ ] Build `CartManager` with state tracking
- [ ] Add cart verification and sync logic

### Phase 4: Orchestration (Week 4)
- [ ] Build `PlanExecutor` with retry logic
- [ ] Implement recovery strategies
- [ ] Add execution reporting and logging
- [ ] Create meal plan history tracking

### Phase 5: CLI & Integration (Week 5)
- [ ] Build CLI interface for all operations
- [ ] Add interactive goal builder
- [ ] Integration testing with real Perekrestok.ru site
- [ ] Documentation and usage examples

---

## Technology Stack

### Core
- **Python 3.12+** (existing)
- **Playwright 1.57+** (existing browser automation)

### New Dependencies
- **PuLP** or **OR-Tools** (linear programming for meal optimization)
- **pydantic** (data validation for schemas)
- **click** (CLI framework)
- **sqlite3** (optional: persistent storage for history)

### Optional Enhancements
- **OpenAI API** (LLM-based product matching and goal parsing)
- **pandas** (nutritional data analysis)
- **matplotlib** (meal plan visualization)

---

## Data Flow Diagram

```
┌─────────────────────────────────────────────────────────┐
│                    USER INPUT                           │
│  "muscle gain: 180g protein, 80g fat, 490g carbs"      │
└──────────────────────┬──────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────┐
│              GOAL PARSER                                │
│  MacroGoal(protein=180, fat=80, carbs=490, tol=5)      │
└──────────────────────┬──────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────┐
│         PRODUCT SELECTOR                                │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐    │
│  │ Load DB     │→ │ Optimize    │→ │ Diversify   │    │
│  │ 300 products│  │ Macro Fit   │  │ + History   │    │
│  └─────────────┘  └─────────────┘  └─────────────┘    │
└──────────────────────┬──────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────┐
│              MEAL PLAN                                  │
│  [Turkey 2x, Rice 3x, Blueberries 1x, ...]             │
│  Total: 181g protein, 79g fat, 492g carbs (✓)          │
└──────────────────────┬──────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────┐
│         PLAN EXECUTOR                                   │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐    │
│  │ Browser     │→ │ Search &    │→ │ Add to      │    │
│  │ Agent       │  │ Match       │  │ Cart        │    │
│  └─────────────┘  └─────────────┘  └─────────────┘    │
└──────────────────────┬──────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────┐
│         CART VERIFICATION                               │
│  Expected: 8 items | Actual: 8 items | Success: 100%   │
└──────────────────────┬──────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────┐
│       EXECUTION REPORT                                  │
│  ✅ 8/8 products added                                  │
│  📊 Macros achieved: 181g/79g/492g                     │
│  💰 Total cost: 3,450 RUB                              │
└─────────────────────────────────────────────────────────┘
```

---

## Key Design Decisions

### 1. Optimization Algorithm Choice
**Decision:** Greedy algorithm with diversity post-processing (Phase 1), ILP for future enhancement

**Rationale:**
- Greedy is fast and "good enough" for initial MVP
- Product space is small (~300 items), exact optimization is feasible later
- Diversity via post-processing is easier to tune than multi-objective optimization

### 2. Database Storage
**Decision:** JSON files initially, SQLite optional for history

**Rationale:**
- Consistency with existing `products.json` approach
- Easy manual editing of nutritional data
- Git-friendly (version control)
- SQLite for query-heavy history tracking

### 3. Agent vs. Scripted Navigation
**Decision:** Hybrid - agent-based high-level actions, scripted primitives

**Rationale:**
- Existing Playwright code works well for primitives
- Agent layer adds flexibility for recovery and state management
- Balance between structure and adaptability

### 4. Diversity Implementation
**Decision:** Historical tracking + category quotas + randomness

**Rationale:**
- Simple to implement and explain
- No complex ML needed
- User-configurable diversity weight

### 5. Macro Tolerance
**Decision:** Default ±5%, user-configurable

**Rationale:**
- Perfect macro matching is often impossible with discrete products
- 5% tolerance is nutritionally insignificant (~9g protein on 180g target)
- Flexibility prevents failed plan generation

---

## Risk Mitigation

| Risk | Impact | Mitigation |
|------|--------|------------|
| Nutritional data inaccurate | High | Cross-reference multiple sources, allow manual corrections |
| Product not found on site | Medium | Fallback to similar products, retry with relaxed keywords |
| Website UI changes | High | Abstract selectors into config, add multiple selector strategies |
| Optimization too slow | Low | Start with greedy, profile and optimize later |
| Cart state desync | Medium | Periodic verification steps, reconciliation logic |
| Session expires mid-execution | Medium | Checkpoint progress, resume from last successful action |

---

## Success Metrics

### Phase 1-2 (Algorithm)
- Generate valid meal plan in <5 seconds
- Macro accuracy within ±5% for 95% of plans
- Diversity score >0.7 over 7-day period

### Phase 3-4 (Execution)
- 95% success rate for product addition
- <2 minutes execution time for 10-product plan
- Zero cart state desyncs in testing

### Phase 5 (Integration)
- End-to-end plan generation + execution in <3 minutes
- User satisfaction with meal variety
- <5% manual intervention rate

---

## Future Enhancements (Post-MVP)

1. **Multi-day meal planning** - Generate weekly plans with daily variety
2. **Recipe integration** - Suggest meals/recipes based on selected products
3. **Price optimization** - Minimize cost while meeting macros
4. **Delivery scheduling** - Optimize for perishability and delivery timing
5. **LLM-powered matching** - Use GPT-4 for fuzzy product matching and substitutions
6. **Multi-store support** - Expand beyond Perekrestok to other supermarkets
7. **Mobile app** - Native app with barcode scanning for nutrition data
8. **Social features** - Share meal plans, rate products

---

## File Structure (Post-Implementation)

```
order-agent/
├── add_2_cart.py              # Legacy script (keep for reference)
├── products.json              # Legacy product list
├── nutritional_db.json        # Main product database with macros
├── meal_history.json          # Historical meal plans
├── cli.py                     # Main CLI entry point
├── requirements.txt           # Updated dependencies
├── README.md                  # Updated documentation
├── ARCHITECTURE.md            # This document
│
├── meal_planner/
│   ├── __init__.py
│   ├── goal_parser.py         # Parse natural language goals
│   ├── product_selector.py    # Optimization algorithm
│   ├── validator.py           # Plan validation
│   └── models.py              # Pydantic data models
│
├── agents/
│   ├── __init__.py
│   ├── browser_agent.py       # High-level browser automation
│   ├── cart_manager.py        # Cart state management
│   └── actions.py             # Reusable Playwright actions
│
├── executor/
│   ├── __init__.py
│   ├── plan_executor.py       # Main execution orchestrator
│   └── recovery.py            # Error recovery strategies
│
├── utils/
│   ├── __init__.py
│   ├── logger.py              # Structured logging
│   └── config.py              # Configuration management
│
├── meal_plans/                # Generated meal plans (gitignored)
│   └── 2026-01-30_muscle_gain_001.json
│
├── tests/
│   ├── test_goal_parser.py
│   ├── test_product_selector.py
│   ├── test_browser_agent.py
│   └── test_integration.py
│
└── user_data/                 # Playwright browser context (existing)
```

---

## Example Usage

### Command Line
```bash
# Quick meal plan generation and execution
python cli.py auto --goal "180g protein, 80g fat, 490g carbs"

# Step-by-step workflow
python cli.py plan --goal "muscle gain preset" --save-as my_plan
python cli.py review --plan-id my_plan
python cli.py execute --plan-id my_plan

# Database management
python cli.py db-add-product --name "Greek Yogurt" --protein 10 --fat 5 --carbs 4
python cli.py db-search --min-protein 20 --category protein
python cli.py db-export --format csv
```

### Python API
```python
from meal_planner import MacroGoal, generate_meal_plan
from executor import execute_meal_plan
from agents import BrowserAgent

# Create goal
goal = MacroGoal(protein=180, fat=80, carbs=490, tolerance=5)

# Generate plan
plan = generate_meal_plan(goal, diversity_weight=0.3)
print(f"Plan: {len(plan.products)} products, {plan.diversity_score} diversity")

# Execute
async with BrowserAgent() as browser:
    report = await execute_meal_plan(plan, browser)
    print(f"Success rate: {report.success_rate}%")
```

---

## Questions for Implementation

1. **Macro tolerance:** Is ±5% acceptable, or should it be tighter/looser?
2. **Price constraints:** Should we include budget limits in goal specification?
3. **Meal frequency:** Single bulk order or daily/weekly plans?
4. **Product freshness:** Prioritize fresh vs. frozen based on order frequency?
5. **Dietary restrictions:** Support for vegetarian/vegan/allergen filters?
6. **Portion sizes:** Optimize for whole packages or allow partial quantities?

---

## Next Steps

1. Review and approve this architecture
2. Clarify questions above
3. Begin Phase 1 implementation (nutritional database)
4. Iterate based on real-world testing

