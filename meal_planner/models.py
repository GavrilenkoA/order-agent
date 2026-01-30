"""
Data models for meal planning
"""

from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from datetime import datetime


@dataclass
class NutritionInfo:
    """Nutritional information per 100g"""
    protein_g: float
    fat_g: float
    carbs_g: float
    calories_kcal: float

    def multiply(self, factor: float) -> "NutritionInfo":
        """Scale nutrition by a factor (e.g., for different weights)"""
        return NutritionInfo(
            protein_g=self.protein_g * factor,
            fat_g=self.fat_g * factor,
            carbs_g=self.carbs_g * factor,
            calories_kcal=self.calories_kcal * factor,
        )

    def __add__(self, other: "NutritionInfo") -> "NutritionInfo":
        """Add two nutrition infos together"""
        return NutritionInfo(
            protein_g=self.protein_g + other.protein_g,
            fat_g=self.fat_g + other.fat_g,
            carbs_g=self.carbs_g + other.carbs_g,
            calories_kcal=self.calories_kcal + other.calories_kcal,
        )

    def __sub__(self, other: "NutritionInfo") -> "NutritionInfo":
        """Subtract nutrition info"""
        return NutritionInfo(
            protein_g=self.protein_g - other.protein_g,
            fat_g=self.fat_g - other.fat_g,
            carbs_g=self.carbs_g - other.carbs_g,
            calories_kcal=self.calories_kcal - other.calories_kcal,
        )

    def to_dict(self) -> Dict[str, float]:
        """Convert to dictionary"""
        return {
            "protein_g": round(self.protein_g, 2),
            "fat_g": round(self.fat_g, 2),
            "carbs_g": round(self.carbs_g, 2),
            "calories_kcal": round(self.calories_kcal, 2),
        }


@dataclass
class Product:
    """A product from the nutritional database"""
    id: str
    name: str
    weight_g: int
    price_rub: Optional[float]
    search_keywords: List[str]
    nutrition_per_100g: NutritionInfo
    category: str
    tags: List[str]
    perishable: bool
    min_quantity: int
    max_quantity: int

    @property
    def total_nutrition(self) -> NutritionInfo:
        """Get total nutrition for the entire package"""
        return self.nutrition_per_100g.multiply(self.weight_g / 100.0)

    def get_nutrition_for_quantity(self, quantity: int) -> NutritionInfo:
        """Get total nutrition for a given quantity of packages"""
        return self.total_nutrition.multiply(quantity)

    def get_search_query(self) -> str:
        """Generate search query string from name"""
        # Remove brand names and extra info for cleaner search
        return self.name

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Product":
        """Create Product from dictionary"""
        nutrition_data = data["nutrition_per_100g"]
        nutrition = NutritionInfo(
            protein_g=nutrition_data["protein_g"],
            fat_g=nutrition_data["fat_g"],
            carbs_g=nutrition_data["carbs_g"],
            calories_kcal=nutrition_data["calories_kcal"],
        )

        return cls(
            id=data["id"],
            name=data["name"],
            weight_g=data["weight_g"],
            price_rub=data.get("price_rub"),
            search_keywords=data["search_keywords"],
            nutrition_per_100g=nutrition,
            category=data["category"],
            tags=data["tags"],
            perishable=data["perishable"],
            min_quantity=data["min_quantity"],
            max_quantity=data["max_quantity"],
        )

    def to_dict(self) -> Dict[str, Any]:
        """Convert Product to dictionary"""
        return {
            "id": self.id,
            "name": self.name,
            "weight_g": self.weight_g,
            "price_rub": self.price_rub,
            "search_keywords": self.search_keywords,
            "nutrition_per_100g": self.nutrition_per_100g.to_dict(),
            "category": self.category,
            "tags": self.tags,
            "perishable": self.perishable,
            "min_quantity": self.min_quantity,
            "max_quantity": self.max_quantity,
        }


@dataclass
class MacroGoal:
    """Target macronutrient goals"""
    protein_g: float
    fat_g: float
    carbs_g: float
    calories_kcal: Optional[float] = None
    tolerance_percent: float = 5.0  # ±5% tolerance by default

    def __post_init__(self):
        """Calculate calories if not provided"""
        if self.calories_kcal is None:
            # Standard calorie calculation: 4 cal/g protein, 9 cal/g fat, 4 cal/g carbs
            self.calories_kcal = (
                self.protein_g * 4 + self.fat_g * 9 + self.carbs_g * 4
            )

    def get_tolerance_range(self, macro_value: float) -> tuple[float, float]:
        """Get min/max range for a macro value based on tolerance"""
        tolerance = macro_value * (self.tolerance_percent / 100.0)
        return (macro_value - tolerance, macro_value + tolerance)

    def check_within_tolerance(self, actual: NutritionInfo) -> Dict[str, bool]:
        """Check if actual nutrition is within tolerance for each macro"""
        protein_range = self.get_tolerance_range(self.protein_g)
        fat_range = self.get_tolerance_range(self.fat_g)
        carbs_range = self.get_tolerance_range(self.carbs_g)

        return {
            "protein": protein_range[0] <= actual.protein_g <= protein_range[1],
            "fat": fat_range[0] <= actual.fat_g <= fat_range[1],
            "carbs": carbs_range[0] <= actual.carbs_g <= carbs_range[1],
        }

    def calculate_variance(self, actual: NutritionInfo) -> float:
        """Calculate total variance percentage from target"""
        protein_var = abs(actual.protein_g - self.protein_g) / self.protein_g
        fat_var = abs(actual.fat_g - self.fat_g) / self.fat_g
        carbs_var = abs(actual.carbs_g - self.carbs_g) / self.carbs_g

        # Average variance across all macros
        return (protein_var + fat_var + carbs_var) / 3.0 * 100.0

    def to_dict(self) -> Dict[str, float]:
        """Convert to dictionary"""
        return {
            "protein_g": self.protein_g,
            "fat_g": self.fat_g,
            "carbs_g": self.carbs_g,
            "calories_kcal": self.calories_kcal,
            "tolerance_percent": self.tolerance_percent,
        }


@dataclass
class ProductSelection:
    """A product and quantity selection for a meal plan"""
    product: Product
    quantity: int

    @property
    def total_nutrition(self) -> NutritionInfo:
        """Get total nutrition for this selection"""
        return self.product.get_nutrition_for_quantity(self.quantity)

    @property
    def total_weight_g(self) -> int:
        """Get total weight in grams"""
        return self.product.weight_g * self.quantity

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "product_id": self.product.id,
            "product_name": self.product.name,
            "quantity": self.quantity,
            "nutrition": self.total_nutrition.to_dict(),
            "weight_g": self.total_weight_g,
        }


@dataclass
class MealPlan:
    """A complete meal plan with selected products"""
    plan_id: str
    goal: MacroGoal
    selections: List[ProductSelection] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    executed: bool = False
    diversity_score: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)

    @property
    def total_nutrition(self) -> NutritionInfo:
        """Calculate total nutrition from all selections"""
        if not self.selections:
            return NutritionInfo(0, 0, 0, 0)

        total = self.selections[0].total_nutrition
        for selection in self.selections[1:]:
            total = total + selection.total_nutrition

        return total

    @property
    def variance_percent(self) -> float:
        """Calculate variance from goal"""
        return self.goal.calculate_variance(self.total_nutrition)

    @property
    def within_tolerance(self) -> bool:
        """Check if plan is within tolerance"""
        checks = self.goal.check_within_tolerance(self.total_nutrition)
        return all(checks.values())

    @property
    def num_products(self) -> int:
        """Get number of unique products"""
        return len(self.selections)

    @property
    def total_items(self) -> int:
        """Get total number of items (sum of quantities)"""
        return sum(s.quantity for s in self.selections)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization"""
        return {
            "plan_id": self.plan_id,
            "goal": self.goal.to_dict(),
            "selections": [s.to_dict() for s in self.selections],
            "total_nutrition": self.total_nutrition.to_dict(),
            "variance_percent": round(self.variance_percent, 2),
            "within_tolerance": self.within_tolerance,
            "diversity_score": round(self.diversity_score, 2),
            "num_products": self.num_products,
            "total_items": self.total_items,
            "created_at": self.created_at.isoformat(),
            "executed": self.executed,
            "metadata": self.metadata,
        }

    def add_selection(self, product: Product, quantity: int):
        """Add a product selection to the meal plan"""
        self.selections.append(ProductSelection(product=product, quantity=quantity))

    def get_summary(self) -> str:
        """Get a human-readable summary of the meal plan"""
        lines = [
            f"Meal Plan: {self.plan_id}",
            f"Created: {self.created_at.strftime('%Y-%m-%d %H:%M')}",
            "",
            "Goal:",
            f"  Protein: {self.goal.protein_g}g",
            f"  Fat: {self.goal.fat_g}g",
            f"  Carbs: {self.goal.carbs_g}g",
            f"  Calories: {self.goal.calories_kcal:.0f} kcal",
            "",
            "Actual:",
            f"  Protein: {self.total_nutrition.protein_g:.1f}g",
            f"  Fat: {self.total_nutrition.fat_g:.1f}g",
            f"  Carbs: {self.total_nutrition.carbs_g:.1f}g",
            f"  Calories: {self.total_nutrition.calories_kcal:.0f} kcal",
            "",
            f"Variance: {self.variance_percent:.2f}%",
            f"Within Tolerance: {'✅ Yes' if self.within_tolerance else '❌ No'}",
            f"Diversity Score: {self.diversity_score:.2f}",
            "",
            f"Products ({self.num_products} unique, {self.total_items} total items):",
        ]

        for selection in self.selections:
            lines.append(
                f"  - {selection.product.name} x{selection.quantity} "
                f"({selection.total_weight_g}g)"
            )

        return "\n".join(lines)
