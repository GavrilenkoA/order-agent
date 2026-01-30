"""
Meal Planning Module for Goal-Based Nutrition

This module provides functionality for:
- Loading nutritional database
- Parsing macro goals
- Generating meal plans based on nutritional targets
- Managing product selection with diversity
- Validating meal plans
"""

from .models import MacroGoal, Product, MealPlan, NutritionInfo, ProductSelection
from .database import NutritionalDatabase
from .goal_parser import (
    parse_goal,
    parse_and_validate_goal,
    get_preset_goals,
    list_preset_goals,
    interactive_goal_builder,
    GoalParseError,
)
from .product_selector import (
    ProductSelector,
    MealHistory,
    generate_meal_plan,
)
from .validator import (
    MealPlanValidator,
    ValidationResult,
    validate_meal_plan,
    quick_validate,
)

__version__ = "2.0.0"
__all__ = [
    # Models
    "MacroGoal",
    "Product",
    "MealPlan",
    "NutritionInfo",
    "ProductSelection",
    # Database
    "NutritionalDatabase",
    # Goal parsing
    "parse_goal",
    "parse_and_validate_goal",
    "get_preset_goals",
    "list_preset_goals",
    "interactive_goal_builder",
    "GoalParseError",
    # Product selection
    "ProductSelector",
    "MealHistory",
    "generate_meal_plan",
    # Validation
    "MealPlanValidator",
    "ValidationResult",
    "validate_meal_plan",
    "quick_validate",
]
