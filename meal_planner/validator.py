"""
Meal plan validation

Validates meal plans against constraints:
- Macro targets and tolerance
- Budget constraints
- Category diversity
- Perishability balance
- Product quantity limits
"""

from typing import List, Tuple, Optional
from dataclasses import dataclass
from .models import MealPlan, MacroGoal


@dataclass
class ValidationResult:
    """Result of meal plan validation"""
    is_valid: bool
    errors: List[str]
    warnings: List[str]

    def __bool__(self) -> bool:
        """Allow using ValidationResult in boolean context"""
        return self.is_valid

    def print_report(self):
        """Print validation report"""
        if self.is_valid and not self.warnings:
            print("✅ Meal plan validation: PASSED")
            return

        if self.errors:
            print("❌ Meal plan validation: FAILED")
            print("\nErrors:")
            for error in self.errors:
                print(f"  - {error}")

        if self.warnings:
            print("\n⚠️  Warnings:")
            for warning in self.warnings:
                print(f"  - {warning}")

        if self.is_valid and self.warnings:
            print("\n✅ Overall: PASSED (with warnings)")


class MealPlanValidator:
    """Validate meal plans against various constraints"""

    def __init__(
        self,
        require_macro_tolerance: bool = True,
        max_budget: Optional[float] = None,
        min_diversity_score: float = 0.3,
        max_perishable_ratio: float = 0.8,
        min_categories: int = 3,
    ):
        """
        Initialize validator

        Args:
            require_macro_tolerance: If True, macros must be within tolerance
            max_budget: Maximum budget in RUB (None = no limit)
            min_diversity_score: Minimum acceptable diversity score
            max_perishable_ratio: Maximum ratio of perishable items (0.0-1.0)
            min_categories: Minimum number of food categories required
        """
        self.require_macro_tolerance = require_macro_tolerance
        self.max_budget = max_budget
        self.min_diversity_score = min_diversity_score
        self.max_perishable_ratio = max_perishable_ratio
        self.min_categories = min_categories

    def validate(self, plan: MealPlan) -> ValidationResult:
        """
        Validate a meal plan

        Args:
            plan: Meal plan to validate

        Returns:
            ValidationResult with errors and warnings
        """
        errors = []
        warnings = []

        # Check 1: Empty plan
        if not plan.selections:
            errors.append("Meal plan is empty (no products selected)")
            return ValidationResult(is_valid=False, errors=errors, warnings=warnings)

        # Check 2: Macro tolerance
        if self.require_macro_tolerance:
            if not plan.within_tolerance:
                checks = plan.goal.check_within_tolerance(plan.total_nutrition)
                failed_macros = [macro for macro, ok in checks.items() if not ok]
                errors.append(
                    f"Macros outside tolerance: {', '.join(failed_macros)}. "
                    f"Variance: {plan.variance_percent:.1f}%"
                )
        else:
            # Just warn if outside tolerance
            if not plan.within_tolerance:
                warnings.append(
                    f"Macros outside tolerance (variance: {plan.variance_percent:.1f}%)"
                )

        # Check 3: Budget constraint
        if self.max_budget is not None:
            total_cost = self._calculate_total_cost(plan)
            if total_cost is not None and total_cost > self.max_budget:
                errors.append(
                    f"Budget exceeded: {total_cost:.0f} RUB > {self.max_budget:.0f} RUB"
                )

        # Check 4: Diversity score
        if plan.diversity_score < self.min_diversity_score:
            warnings.append(
                f"Low diversity score: {plan.diversity_score:.2f} "
                f"(minimum recommended: {self.min_diversity_score:.2f})"
            )

        # Check 5: Category diversity
        categories = set(s.product.category for s in plan.selections)
        if len(categories) < self.min_categories:
            warnings.append(
                f"Low category diversity: {len(categories)} categories "
                f"(minimum recommended: {self.min_categories})"
            )

        # Check 6: Perishability balance
        perishable_ratio = self._calculate_perishable_ratio(plan)
        if perishable_ratio > self.max_perishable_ratio:
            warnings.append(
                f"High perishable ratio: {perishable_ratio:.1%} "
                f"(recommended max: {self.max_perishable_ratio:.0%}). "
                "Consider adding more shelf-stable items."
            )

        # Check 7: Product quantity limits
        for selection in plan.selections:
            if selection.quantity < selection.product.min_quantity:
                errors.append(
                    f"{selection.product.name}: quantity {selection.quantity} "
                    f"below minimum {selection.product.min_quantity}"
                )
            if selection.quantity > selection.product.max_quantity:
                errors.append(
                    f"{selection.product.name}: quantity {selection.quantity} "
                    f"exceeds maximum {selection.product.max_quantity}"
                )

        # Check 8: Extreme macro values
        total = plan.total_nutrition
        if total.protein_g > 500:
            warnings.append(f"Very high protein: {total.protein_g:.0f}g")
        if total.fat_g > 300:
            warnings.append(f"Very high fat: {total.fat_g:.0f}g")
        if total.carbs_g > 1000:
            warnings.append(f"Very high carbs: {total.carbs_g:.0f}g")
        if total.calories_kcal > 6000:
            warnings.append(f"Very high calories: {total.calories_kcal:.0f} kcal")

        # Check 9: Zero macro warnings
        if total.protein_g < 50:
            warnings.append(f"Low protein: {total.protein_g:.0f}g (consider increasing)")
        if total.fat_g < 20:
            warnings.append(f"Low fat: {total.fat_g:.0f}g (may be too low for health)")

        # Determine if valid
        is_valid = len(errors) == 0

        return ValidationResult(is_valid=is_valid, errors=errors, warnings=warnings)

    def _calculate_total_cost(self, plan: MealPlan) -> Optional[float]:
        """Calculate total cost of meal plan"""
        total = 0.0
        has_prices = False

        for selection in plan.selections:
            if selection.product.price_rub is not None:
                total += selection.product.price_rub * selection.quantity
                has_prices = True

        return total if has_prices else None

    def _calculate_perishable_ratio(self, plan: MealPlan) -> float:
        """Calculate ratio of perishable items"""
        if not plan.selections:
            return 0.0

        perishable_count = sum(
            1 for s in plan.selections if s.product.perishable
        )
        return perishable_count / len(plan.selections)


def validate_meal_plan(
    plan: MealPlan,
    strict: bool = False,
    max_budget: Optional[float] = None,
) -> ValidationResult:
    """
    Convenience function to validate a meal plan

    Args:
        plan: Meal plan to validate
        strict: If True, use strict validation (no warnings allowed)
        max_budget: Maximum budget constraint

    Returns:
        ValidationResult
    """
    validator = MealPlanValidator(
        require_macro_tolerance=strict,
        max_budget=max_budget,
        min_diversity_score=0.3 if not strict else 0.5,
        max_perishable_ratio=0.8,
        min_categories=3,
    )

    return validator.validate(plan)


def quick_validate(plan: MealPlan) -> bool:
    """
    Quick validation - returns True if plan is valid, False otherwise

    Args:
        plan: Meal plan to validate

    Returns:
        True if valid, False otherwise
    """
    result = validate_meal_plan(plan, strict=False)
    return result.is_valid
