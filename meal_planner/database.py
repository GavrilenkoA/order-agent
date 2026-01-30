"""
Nutritional database loader and query functions
"""

import json
from pathlib import Path
from typing import List, Optional, Dict, Any, Callable
from .models import Product, NutritionInfo


class NutritionalDatabase:
    """Load and query the nutritional database"""

    def __init__(self, db_path: Optional[Path] = None):
        """
        Initialize database

        Args:
            db_path: Path to nutritional_db.json. If None, uses default location.
        """
        if db_path is None:
            # Default to nutritional_db.json in the project root
            db_path = Path(__file__).parent.parent / "nutritional_db.json"

        self.db_path = Path(db_path)
        self.products: List[Product] = []
        self.products_by_id: Dict[str, Product] = {}
        self.categories: Dict[str, Dict[str, Any]] = {}
        self.macro_profiles: Dict[str, Dict[str, Any]] = {}
        self.version: str = ""
        self.last_updated: str = ""

        self.load()

    def load(self):
        """Load the database from JSON file"""
        if not self.db_path.exists():
            raise FileNotFoundError(f"Database not found at {self.db_path}")

        with open(self.db_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        self.version = data.get("version", "unknown")
        self.last_updated = data.get("last_updated", "unknown")
        self.categories = data.get("categories", {})
        self.macro_profiles = data.get("macro_profiles", {})

        # Load products
        self.products = []
        for product_data in data.get("products", []):
            product = Product.from_dict(product_data)
            self.products.append(product)
            self.products_by_id[product.id] = product

    def get_all_products(self) -> List[Product]:
        """Get all products"""
        return self.products.copy()

    def get_product_by_id(self, product_id: str) -> Optional[Product]:
        """Get a product by its ID"""
        return self.products_by_id.get(product_id)

    def filter_products(
        self,
        category: Optional[str] = None,
        tags: Optional[List[str]] = None,
        min_protein: Optional[float] = None,
        max_protein: Optional[float] = None,
        min_fat: Optional[float] = None,
        max_fat: Optional[float] = None,
        min_carbs: Optional[float] = None,
        max_carbs: Optional[float] = None,
        perishable: Optional[bool] = None,
        custom_filter: Optional[Callable[[Product], bool]] = None,
    ) -> List[Product]:
        """
        Filter products by various criteria

        Args:
            category: Filter by category (e.g., "protein", "grain")
            tags: Filter by tags (product must have ALL specified tags)
            min_protein: Minimum protein per 100g
            max_protein: Maximum protein per 100g
            min_fat: Minimum fat per 100g
            max_fat: Maximum fat per 100g
            min_carbs: Minimum carbs per 100g
            max_carbs: Maximum carbs per 100g
            perishable: Filter by perishability (True/False/None for no filter)
            custom_filter: Custom filter function that takes Product and returns bool

        Returns:
            List of products matching all criteria
        """
        results = self.products.copy()

        # Filter by category
        if category is not None:
            results = [p for p in results if p.category == category]

        # Filter by tags
        if tags is not None:
            results = [
                p for p in results if all(tag in p.tags for tag in tags)
            ]

        # Filter by protein
        if min_protein is not None:
            results = [
                p for p in results if p.nutrition_per_100g.protein_g >= min_protein
            ]
        if max_protein is not None:
            results = [
                p for p in results if p.nutrition_per_100g.protein_g <= max_protein
            ]

        # Filter by fat
        if min_fat is not None:
            results = [p for p in results if p.nutrition_per_100g.fat_g >= min_fat]
        if max_fat is not None:
            results = [p for p in results if p.nutrition_per_100g.fat_g <= max_fat]

        # Filter by carbs
        if min_carbs is not None:
            results = [
                p for p in results if p.nutrition_per_100g.carbs_g >= min_carbs
            ]
        if max_carbs is not None:
            results = [
                p for p in results if p.nutrition_per_100g.carbs_g <= max_carbs
            ]

        # Filter by perishability
        if perishable is not None:
            results = [p for p in results if p.perishable == perishable]

        # Apply custom filter
        if custom_filter is not None:
            results = [p for p in results if custom_filter(p)]

        return results

    def search_by_name(self, query: str) -> List[Product]:
        """
        Search products by name (case-insensitive)

        Args:
            query: Search query string

        Returns:
            List of products with names containing the query
        """
        query_lower = query.lower()
        return [p for p in self.products if query_lower in p.name.lower()]

    def get_high_protein_products(self, min_protein: float = 20.0) -> List[Product]:
        """Get products with high protein content"""
        return self.filter_products(min_protein=min_protein)

    def get_high_carb_products(self, min_carbs: float = 50.0) -> List[Product]:
        """Get products with high carb content"""
        return self.filter_products(min_carbs=min_carbs)

    def get_high_fat_products(self, min_fat: float = 30.0) -> List[Product]:
        """Get products with high fat content"""
        return self.filter_products(min_fat=min_fat)

    def get_low_calorie_products(self, max_calories: float = 100.0) -> List[Product]:
        """Get low calorie products"""
        return self.filter_products(
            custom_filter=lambda p: p.nutrition_per_100g.calories_kcal <= max_calories
        )

    def get_products_by_category(self, category: str) -> List[Product]:
        """Get all products in a category"""
        return self.filter_products(category=category)

    def get_products_by_tags(self, tags: List[str], match_all: bool = True) -> List[Product]:
        """
        Get products by tags

        Args:
            tags: List of tags to match
            match_all: If True, product must have ALL tags. If False, ANY tag.

        Returns:
            List of matching products
        """
        if match_all:
            return self.filter_products(tags=tags)
        else:
            # Match any tag
            return [
                p for p in self.products if any(tag in p.tags for tag in tags)
            ]

    def get_stats(self) -> Dict[str, Any]:
        """Get database statistics"""
        stats = {
            "version": self.version,
            "last_updated": self.last_updated,
            "total_products": len(self.products),
            "categories": {},
            "tags": {},
            "perishable_count": sum(1 for p in self.products if p.perishable),
            "non_perishable_count": sum(1 for p in self.products if not p.perishable),
        }

        # Count products per category
        for product in self.products:
            if product.category not in stats["categories"]:
                stats["categories"][product.category] = 0
            stats["categories"][product.category] += 1

            # Count tags
            for tag in product.tags:
                if tag not in stats["tags"]:
                    stats["tags"][tag] = 0
                stats["tags"][tag] += 1

        return stats

    def print_stats(self):
        """Print database statistics in a readable format"""
        stats = self.get_stats()

        print("=" * 60)
        print("NUTRITIONAL DATABASE STATISTICS")
        print("=" * 60)
        print(f"Version: {stats['version']}")
        print(f"Last Updated: {stats['last_updated']}")
        print(f"Total Products: {stats['total_products']}")
        print()

        print("Products by Category:")
        for category, count in sorted(stats["categories"].items()):
            print(f"  {category}: {count}")
        print()

        print(f"Perishable: {stats['perishable_count']}")
        print(f"Non-perishable: {stats['non_perishable_count']}")
        print()

        print("Top Tags:")
        sorted_tags = sorted(stats["tags"].items(), key=lambda x: x[1], reverse=True)
        for tag, count in sorted_tags[:10]:
            print(f"  {tag}: {count}")
        print("=" * 60)

    def export_to_csv(self, output_path: Path):
        """Export database to CSV format"""
        import csv

        with open(output_path, "w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)

            # Header
            writer.writerow([
                "ID",
                "Name",
                "Weight (g)",
                "Price (RUB)",
                "Protein (g/100g)",
                "Fat (g/100g)",
                "Carbs (g/100g)",
                "Calories (kcal/100g)",
                "Category",
                "Tags",
                "Perishable",
            ])

            # Data
            for product in self.products:
                writer.writerow([
                    product.id,
                    product.name,
                    product.weight_g,
                    product.price_rub or "",
                    product.nutrition_per_100g.protein_g,
                    product.nutrition_per_100g.fat_g,
                    product.nutrition_per_100g.carbs_g,
                    product.nutrition_per_100g.calories_kcal,
                    product.category,
                    ", ".join(product.tags),
                    "Yes" if product.perishable else "No",
                ])

    def reload(self):
        """Reload the database from file"""
        self.load()


# Convenience function for quick database access
def load_database(db_path: Optional[Path] = None) -> NutritionalDatabase:
    """
    Load the nutritional database

    Args:
        db_path: Path to database file. If None, uses default location.

    Returns:
        NutritionalDatabase instance
    """
    return NutritionalDatabase(db_path)
