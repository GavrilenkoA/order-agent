"""
Product selection algorithm for meal planning

Uses greedy macro-fitting with diversity optimization to select
products that meet macro goals while maintaining variety.
"""

import json
from pathlib import Path
from typing import List, Dict, Optional, Set
from datetime import datetime, timedelta
from .models import MacroGoal, Product, MealPlan, NutritionInfo, ProductSelection
from .database import NutritionalDatabase


class MealHistory:
    """Track historical meal plans for diversity scoring"""

    def __init__(self, history_file: Optional[Path] = None):
        """
        Initialize meal history

        Args:
            history_file: Path to history JSON file. If None, uses default location.
        """
        if history_file is None:
            history_file = Path(__file__).parent.parent / "meal_history.json"

        self.history_file = Path(history_file)
        self.history: List[Dict] = []
        self.load()

    def load(self):
        """Load history from file"""
        if not self.history_file.exists():
            self.history = []
            return

        try:
            with open(self.history_file, "r", encoding="utf-8") as f:
                self.history = json.load(f)
        except Exception:
            self.history = []

    def save(self):
        """Save history to file"""
        try:
            with open(self.history_file, "w", encoding="utf-8") as f:
                json.dump(self.history, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Warning: Could not save meal history: {e}")

    def add_plan(self, plan: MealPlan):
        """Add a meal plan to history"""
        entry = {
            "plan_id": plan.plan_id,
            "created_at": plan.created_at.isoformat(),
            "product_ids": [s.product.id for s in plan.selections],
            "categories": [s.product.category for s in plan.selections],
        }
        self.history.append(entry)
        self.save()

    def get_recent_plans(self, days: int = 7) -> List[Dict]:
        """Get plans from the last N days"""
        cutoff = datetime.now() - timedelta(days=days)
        recent = []

        for entry in self.history:
            try:
                created = datetime.fromisoformat(entry["created_at"])
                if created >= cutoff:
                    recent.append(entry)
            except Exception:
                continue

        return recent

    def get_product_frequency(self, days: int = 7) -> Dict[str, int]:
        """Get frequency count of products used in recent plans"""
        recent = self.get_recent_plans(days)
        frequency = {}

        for plan in recent:
            for product_id in plan.get("product_ids", []):
                frequency[product_id] = frequency.get(product_id, 0) + 1

        return frequency

    def get_category_frequency(self, days: int = 7) -> Dict[str, int]:
        """Get frequency count of categories used in recent plans"""
        recent = self.get_recent_plans(days)
        frequency = {}

        for plan in recent:
            for category in plan.get("categories", []):
                frequency[category] = frequency.get(category, 0) + 1

        return frequency


class ProductSelector:
    """Select products to meet macro goals with diversity optimization"""

    def __init__(
        self,
        db: NutritionalDatabase,
        history: Optional[MealHistory] = None,
    ):
        """
        Initialize product selector

        Args:
            db: Nutritional database
            history: Meal history for diversity tracking
        """
        self.db = db
        self.history = history or MealHistory()

    def select_products(
        self,
        goal: MacroGoal,
        diversity_weight: float = 0.3,
        max_products: int = 15,
        prefer_fresh: bool = True,
    ) -> MealPlan:
        """
        Select products to meet macro goal

        Args:
            goal: Target macro goal
            diversity_weight: Weight for diversity (0.0-1.0). Higher = more variety.
            max_products: Maximum number of unique products to select
            prefer_fresh: If True, prefer perishable (fresh) items when scores are equal

        Returns:
            MealPlan with selected products
        """
        # Generate plan ID
        plan_id = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}"

        # Create meal plan
        plan = MealPlan(plan_id=plan_id, goal=goal)

        # Get candidate products
        candidates = self.db.get_all_products()

        # Track remaining macros
        remaining = NutritionInfo(
            protein_g=goal.protein_g,
            fat_g=goal.fat_g,
            carbs_g=goal.carbs_g,
            calories_kcal=goal.calories_kcal or 0,
        )

        # Track selected product IDs to avoid duplicates
        selected_ids: Set[str] = set()

        # Phase 1: Greedy selection
        iteration = 0
        max_iterations = 500  # Prevent infinite loops

        while not self._macros_satisfied(remaining, goal) and iteration < max_iterations:
            iteration += 1

            # Score all candidates
            scores = []
            for product in candidates:
                if product.id in selected_ids:
                    # Already selected, but can increase quantity
                    score = self._score_product_for_quantity_increase(
                        product, remaining, goal, plan, diversity_weight
                    )
                else:
                    # New product
                    score = self._score_product(
                        product, remaining, goal, selected_ids, diversity_weight, prefer_fresh
                    )

                scores.append((product, score))

            # Select best product
            scores.sort(key=lambda x: x[1], reverse=True)
            best_product, best_score = scores[0]

            # Check if score is too low (no good options left)
            # But only break if we have significant remaining macros
            remaining_ratio = (
                remaining.protein_g / goal.protein_g +
                remaining.fat_g / goal.fat_g +
                remaining.carbs_g / goal.carbs_g
            ) / 3.0
            
            if best_score < 0.001 and remaining_ratio < 0.1:
                break

            # Check if we've reached max products and this is a new product
            if len(selected_ids) >= max_products and best_product.id not in selected_ids:
                break

            # Determine quantity
            if best_product.id in selected_ids:
                # Increase quantity of existing product
                for selection in plan.selections:
                    if selection.product.id == best_product.id:
                        if selection.quantity < best_product.max_quantity:
                            selection.quantity += 1
                            remaining = remaining - best_product.total_nutrition
                        break
            else:
                # Add new product
                quantity = self._optimize_quantity(best_product, remaining, goal)
                quantity = max(best_product.min_quantity, min(quantity, best_product.max_quantity))

                plan.add_selection(best_product, quantity)
                selected_ids.add(best_product.id)

                # Update remaining macros
                nutrition_added = best_product.get_nutrition_for_quantity(quantity)
                remaining = remaining - nutrition_added

        # Phase 2: Refinement (try to reduce variance)
        plan = self._refine_plan(plan, goal)

        # Calculate diversity score
        plan.diversity_score = self._calculate_diversity_score(plan)

        return plan

    def _score_product(
        self,
        product: Product,
        remaining: NutritionInfo,
        goal: MacroGoal,
        selected_ids: Set[str],
        diversity_weight: float,
        prefer_fresh: bool,
    ) -> float:
        """
        Score a product for selection

        Higher score = better fit
        """
        # Macro fit score (how well does it contribute to remaining macros)
        macro_score = self._calculate_macro_fit(product, remaining, goal)

        # Diversity score (penalize recently used products)
        diversity_score = self._calculate_product_diversity(product, selected_ids)

        # Freshness bonus
        freshness_score = 1.1 if (prefer_fresh and product.perishable) else 1.0

        # Combined score
        total_score = (
            (1 - diversity_weight) * macro_score +
            diversity_weight * diversity_score
        ) * freshness_score

        return total_score

    def _score_product_for_quantity_increase(
        self,
        product: Product,
        remaining: NutritionInfo,
        goal: MacroGoal,
        plan: MealPlan,
        diversity_weight: float,
    ) -> float:
        """Score a product for increasing its quantity"""
        # Get current quantity
        current_quantity = 0
        for selection in plan.selections:
            if selection.product.id == product.id:
                current_quantity = selection.quantity
                break

        # If at max, can't increase
        if current_quantity >= product.max_quantity:
            return 0.0

        # Macro fit score
        macro_score = self._calculate_macro_fit(product, remaining, goal)

        # Light penalty for increasing quantity (still prefer some diversity)
        quantity_penalty = 0.2 * (current_quantity / product.max_quantity)

        # When we have high remaining macros, be more willing to increase quantities
        remaining_ratio = (
            remaining.protein_g / goal.protein_g +
            remaining.fat_g / goal.fat_g +
            remaining.carbs_g / goal.carbs_g
        ) / 3.0
        
        # If we still need a lot of macros, reduce diversity preference
        effective_diversity_weight = diversity_weight * (1 - remaining_ratio)

        return macro_score * (1 - quantity_penalty) * (1 - effective_diversity_weight * 0.5)

    def _calculate_macro_fit(
        self,
        product: Product,
        remaining: NutritionInfo,
        goal: MacroGoal,
    ) -> float:
        """
        Calculate how well a product fits the remaining macros

        Returns score 0.0+
        """
        nutrition = product.total_nutrition

        # Calculate percentage of remaining macros this product provides
        # Reward products that fill more of what we need
        protein_contrib = nutrition.protein_g / max(remaining.protein_g, 0.1)
        fat_contrib = nutrition.fat_g / max(remaining.fat_g, 0.1)
        carbs_contrib = nutrition.carbs_g / max(remaining.carbs_g, 0.1)

        # Normalize contributions (cap at 1.0 for each to avoid over-rewarding)
        protein_contrib = min(protein_contrib, 1.0)
        fat_contrib = min(fat_contrib, 1.0)
        carbs_contrib = min(carbs_contrib, 1.0)

        # Light penalty for over-contribution (adding too much of one macro)
        # Only penalize significant over-contribution
        protein_over = max(0, nutrition.protein_g - remaining.protein_g)
        fat_over = max(0, nutrition.fat_g - remaining.fat_g)
        carbs_over = max(0, nutrition.carbs_g - remaining.carbs_g)
        
        protein_penalty = (protein_over / goal.protein_g) * 0.3
        fat_penalty = (fat_over / goal.fat_g) * 0.3
        carbs_penalty = (carbs_over / goal.carbs_g) * 0.3

        # Score is contribution minus penalties
        contribution_score = (protein_contrib + fat_contrib + carbs_contrib) / 3.0
        penalty_score = (protein_penalty + fat_penalty + carbs_penalty) / 3.0

        return max(0.01, contribution_score - penalty_score)

    def _calculate_product_diversity(
        self,
        product: Product,
        selected_ids: Set[str],
    ) -> float:
        """
        Calculate diversity score for a product

        Returns score 0.0-1.0 (higher = more diverse)
        """
        # Get historical frequency
        frequency = self.history.get_product_frequency(days=7)
        recent_uses = frequency.get(product.id, 0)

        # Penalize recently used products
        recency_score = 1.0 / (1.0 + recent_uses)

        # Penalize if category is over-represented in current selection
        selected_products = [self.db.get_product_by_id(pid) for pid in selected_ids]
        selected_products = [p for p in selected_products if p is not None]

        category_count = sum(1 for p in selected_products if p.category == product.category)
        category_score = 1.0 / (1.0 + category_count)

        # Combined diversity score
        return (recency_score + category_score) / 2.0

    def _optimize_quantity(
        self,
        product: Product,
        remaining: NutritionInfo,
        goal: MacroGoal,
    ) -> int:
        """
        Determine optimal quantity for a product

        Returns quantity (min_quantity to max_quantity)
        """
        # Calculate how many packages would fit within remaining macros
        nutrition_per_package = product.total_nutrition

        # For each macro, calculate max packages
        # Fill up to 60% of remaining macros with one product (balance between diversity and coverage)
        conservative_factor = 0.6

        max_by_protein = (remaining.protein_g * conservative_factor) / max(nutrition_per_package.protein_g, 0.1)
        max_by_fat = (remaining.fat_g * conservative_factor) / max(nutrition_per_package.fat_g, 0.1)
        max_by_carbs = (remaining.carbs_g * conservative_factor) / max(nutrition_per_package.carbs_g, 0.1)

        # Take the minimum (limiting macro), but ensure at least 1
        max_quantity = max(1, min(max_by_protein, max_by_fat, max_by_carbs))

        # Round to nearest integer, with minimum of 1
        quantity = max(1, round(max_quantity))

        # Clamp to product limits
        quantity = max(product.min_quantity, min(quantity, product.max_quantity))

        return quantity

    def _macros_satisfied(self, remaining: NutritionInfo, goal: MacroGoal) -> bool:
        """Check if macros are satisfied (within tolerance or exceeded)"""
        # Consider satisfied if remaining is less than 5% of original goal
        # All macros must be met (or exceeded, i.e. remaining <= 0)
        threshold = 0.05

        protein_met = remaining.protein_g <= goal.protein_g * threshold
        fat_met = remaining.fat_g <= goal.fat_g * threshold
        carbs_met = remaining.carbs_g <= goal.carbs_g * threshold

        # ALL macros must be met
        return protein_met and fat_met and carbs_met

    def _refine_plan(self, plan: MealPlan, goal: MacroGoal) -> MealPlan:
        """
        Refine plan to reduce variance

        Try to adjust quantities to get closer to target
        """
        # If already within tolerance, no need to refine
        if plan.within_tolerance:
            return plan

        # Try reducing quantities of over-contributed macros
        for selection in plan.selections:
            if selection.quantity > selection.product.min_quantity:
                # Try reducing quantity by 1
                test_quantity = selection.quantity - 1

                # Calculate new total if we reduce
                old_nutrition = selection.total_nutrition
                new_nutrition = selection.product.get_nutrition_for_quantity(test_quantity)
                difference = old_nutrition - new_nutrition

                # Check if this would improve variance
                new_total = plan.total_nutrition - difference
                new_variance = goal.calculate_variance(new_total)

                if new_variance < plan.variance_percent:
                    selection.quantity = test_quantity

        return plan

    def _calculate_diversity_score(self, plan: MealPlan) -> float:
        """
        Calculate diversity score for a meal plan

        Returns score 0.0-1.0 (higher = more diverse)
        """
        if not plan.selections:
            return 0.0

        # Category diversity
        categories = set(s.product.category for s in plan.selections)
        category_score = len(categories) / 8.0  # 8 total categories

        # Product count (more unique products = more diverse)
        product_score = min(len(plan.selections) / 10.0, 1.0)

        # Quantity distribution (prefer even distribution)
        quantities = [s.quantity for s in plan.selections]
        avg_quantity = sum(quantities) / len(quantities)
        variance = sum((q - avg_quantity) ** 2 for q in quantities) / len(quantities)
        distribution_score = 1.0 / (1.0 + variance)

        # Combined score
        return (category_score + product_score + distribution_score) / 3.0


def generate_meal_plan(
    goal: MacroGoal,
    db: Optional[NutritionalDatabase] = None,
    diversity_weight: float = 0.3,
    max_products: int = 15,
    prefer_fresh: bool = True,
) -> MealPlan:
    """
    Convenience function to generate a meal plan

    Args:
        goal: Target macro goal
        db: Nutritional database (loads default if None)
        diversity_weight: Diversity preference (0.0-1.0)
        max_products: Maximum unique products
        prefer_fresh: Prefer perishable items

    Returns:
        MealPlan
    """
    if db is None:
        db = NutritionalDatabase()

    selector = ProductSelector(db)
    return selector.select_products(
        goal=goal,
        diversity_weight=diversity_weight,
        max_products=max_products,
        prefer_fresh=prefer_fresh,
    )
