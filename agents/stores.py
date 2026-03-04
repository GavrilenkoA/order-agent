"""
Store configurations for Perekrestok

CSS selectors for search, product cards, cart operations.
Other stores (Dixy, 5ka) can be added later with their selectors.
"""

from dataclasses import dataclass
from typing import List, Optional


@dataclass
class StoreConfig:
    """Configuration for a grocery store"""
    name: str
    base_url: str
    search_input: str                    # CSS selector for search input
    search_submit: Optional[str]         # Button to click if Enter doesn't work
    product_selectors: List[str]         # Selectors to try for product cards
    add_to_cart_button: str              # Add to cart from search results
    add_to_cart_button_detail: str       # Add to cart on product detail page
    quantity_plus: str                   # Increase quantity button
    quantity_minus: str                  # Decrease quantity button
    cart_count: str                      # Cart item count badge


# Perekrestok - fully tested and working
PEREKRESTOK = StoreConfig(
    name="perekrestok",
    base_url="https://www.perekrestok.ru",
    search_input="input[placeholder*='Поиск']",
    search_submit=None,
    product_selectors=[
        ".product-card a",
        "a[href*='/product/']",
        "[data-testid*='product']",
        "article a",
        "[class*='product'] a",
    ],
    add_to_cart_button='button[aria-label*="корзин"], button:has-text("В корзину")',
    add_to_cart_button_detail='button[aria-label="В корзину"]',
    quantity_plus='button[aria-label="Увеличить количество"]',
    quantity_minus='button[aria-label="Уменьшить количество"]',
    cart_count='[class*="cart"][class*="count"], [class*="badge"]',
)


# Store lookup by name
STORES = {
    "perekrestok": PEREKRESTOK,
}


def get_store(name: str) -> StoreConfig:
    """
    Get store configuration by name

    Args:
        name: Store name (currently only perekrestok)

    Returns:
        StoreConfig for the requested store

    Raises:
        ValueError: If store name is not found
    """
    name_lower = name.lower()
    if name_lower not in STORES:
        available = ", ".join(STORES.keys())
        raise ValueError(f"Unknown store '{name}'. Available stores: {available}")
    return STORES[name_lower]
