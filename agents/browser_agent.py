"""
Browser automation agent for order execution

High-level browser agent that coordinates product search, cart management,
and order execution using Playwright.
"""

import time
from typing import List, Optional, Dict, Tuple
from pathlib import Path
from playwright.sync_api import sync_playwright, Page, BrowserContext
from dataclasses import dataclass

from .actions import (
    fill_input,
    click_button_sync,
    wait_for_element,
    extract_text,
    extract_all_text,
    wait_for_network_idle,
    find_elements_by_multiple_selectors,
    normalize_text,
    get_element_count,
)
from .cart_manager import CartManager, CartAction, CartActionType, CartItem
from .stores import StoreConfig, get_store, PEREKRESTOK


@dataclass
class ProductCard:
    """A product card found in search results"""
    title: str
    index: int
    locator: any  # Playwright Locator
    match_score: float = 0.0


@dataclass
class SearchResult:
    """Result of a product search"""
    query: str
    found: bool
    products: List[ProductCard]
    matched_product: Optional[ProductCard] = None


class BrowserAgent:
    """
    High-level browser automation agent

    Handles:
    - Browser lifecycle management
    - Product search and matching
    - Cart operations (add, remove, adjust quantity)
    - State verification
    """

    def __init__(
        self,
        store: StoreConfig | str = "perekrestok",
        user_data_dir: str = "./user_data",
        headless: bool = False,
    ):
        """
        Initialize browser agent

        Args:
            store: StoreConfig instance or store name (perekrestok, dixy, 5ka)
            user_data_dir: Directory for browser user data (persistent context)
            headless: Whether to run browser in headless mode
        """
        # Resolve store config
        if isinstance(store, str):
            self.store = get_store(store)
        else:
            self.store = store

        self.base_url = self.store.base_url
        self.user_data_dir = Path(user_data_dir)
        self.headless = headless

        self.playwright = None
        self.context: Optional[BrowserContext] = None
        self.page: Optional[Page] = None

    def __enter__(self):
        """Context manager entry"""
        self.launch()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.close()

    def launch(self):
        """Launch browser and create page"""
        self.playwright = sync_playwright().start()

        self.context = self.playwright.chromium.launch_persistent_context(
            str(self.user_data_dir),
            headless=self.headless,
            viewport={"width": 1400, "height": 900},
        )

        if self.context.pages:
            self.page = self.context.pages[0]
        else:
            self.page = self.context.new_page()

    def close(self):
        """Close browser and cleanup"""
        if self.context:
            self.context.close()
        if self.playwright:
            self.playwright.stop()

    def navigate_to_home(self, timeout: int = 60000) -> bool:
        """
        Navigate to home page

        Args:
            timeout: Timeout in milliseconds

        Returns:
            True if successful
        """
        try:
            self.page.goto(self.base_url, timeout=timeout)
            return True
        except Exception as e:
            print(f"❌ Failed to navigate to {self.base_url}: {e}")
            return False

    def wait_for_manual_login(self):
        """
        Pause for manual login

        Waits for user to complete login process manually
        """
        print("\n⏸️  Please log in to the website if needed")
        print("Press Enter when ready to continue...")
        input()

    def search_product(
        self,
        query: str,
        keywords: Optional[List[str]] = None,
    ) -> SearchResult:
        """
        Search for a product

        Args:
            query: Search query string
            keywords: Optional list of keywords for matching

        Returns:
            SearchResult object
        """
        print(f"\n{'=' * 60}")
        print(f"🔍 Searching: {query}")
        print(f"{'=' * 60}")

        try:
            # Fill search input
            success = fill_input(
                self.page,
                self.store.search_input,
                query,
                clear_first=True,
                press_enter=self.store.search_submit is None,
            )

            if not success:
                print("❌ Search input not found")
                return SearchResult(query=query, found=False, products=[])

            # Click search button if needed
            if self.store.search_submit:
                self.page.click(self.store.search_submit)

            # Wait for results
            wait_for_network_idle(self.page, timeout=10000, delay=3000)

            print(f"📄 Search page: {self.page.url}")

            # Find product cards
            products_locator = find_elements_by_multiple_selectors(
                self.page,
                self.store.product_selectors,
            )

            if products_locator is None:
                print("❌ No products found")
                return SearchResult(query=query, found=False, products=[])

            count = products_locator.count()
            print(f"✅ Found {count} products")

            # Extract product cards
            product_cards = []
            for i in range(min(count, 20)):  # Check first 20
                try:
                    title = products_locator.nth(i).inner_text(timeout=2000)
                    if title:
                        card = ProductCard(
                            title=title.strip(),
                            index=i,
                            locator=products_locator.nth(i),
                        )
                        product_cards.append(card)
                except Exception:
                    continue

            if not product_cards:
                print("❌ Could not extract product information")
                return SearchResult(query=query, found=False, products=[])

            # Match product if keywords provided
            matched_product = None
            if keywords:
                matched_product = self._match_product(product_cards, keywords)

            return SearchResult(
                query=query,
                found=True,
                products=product_cards,
                matched_product=matched_product,
            )

        except Exception as e:
            print(f"❌ Search failed: {e}")
            return SearchResult(query=query, found=False, products=[])

    def _match_product(
        self,
        product_cards: List[ProductCard],
        keywords: List[str],
        threshold: float = 0.5,
    ) -> Optional[ProductCard]:
        """
        Match a product based on keywords

        Args:
            product_cards: List of ProductCard objects
            keywords: Keywords to match (ignored - always returns first product)
            threshold: Minimum match ratio (ignored)

        Returns:
            First ProductCard from search results
        """
        # Simple strategy: always use first product from search results
        if product_cards:
            best_match = product_cards[0]
            print(f"✅ Using first result: {best_match.title}")
            return best_match

        return None

    def add_to_cart_from_search(
        self,
        product_card: ProductCard,
        quantity: int = 1,
    ) -> bool:
        """
        Add product to cart from search results page

        Args:
            product_card: ProductCard to add
            quantity: Quantity to add

        Returns:
            True if successful
        """
        try:
            # Try to find add button near the product card
            # Get parent container of the product link
            try:
                parent = product_card.locator.locator('..')  # Go up to parent
                add_button = parent.locator(self.store.add_to_cart_button).first
                if add_button.count() > 0:
                    add_button.wait_for(timeout=3000, state='visible')
                    add_button.click()
                    print("🛒 Product added to cart (from card)")
                    time.sleep(1)
                    if quantity > 1:
                        self._set_quantity(quantity)
                    return True
            except:
                pass

            # Fallback: find all "add to cart" buttons and use index matching
            add_buttons = self.page.locator(self.store.add_to_cart_button)

            if add_buttons.count() > 0:
                # Try to use the same index as the product card
                button_index = min(product_card.index, add_buttons.count() - 1)
                target_button = add_buttons.nth(button_index)

                target_button.wait_for(timeout=5000, state='visible')
                target_button.scroll_into_view_if_needed()
                time.sleep(0.3)
                target_button.click()
                print(f"🛒 Product added to cart (button {button_index})")
                time.sleep(1)

                # Set quantity if > 1
                if quantity > 1:
                    self._set_quantity(quantity)

                return True
            else:
                print("⚠️  No 'add to cart' buttons found")
                return False

        except Exception as e:
            print(f"⚠️  Could not add from search page: {e}")
            return False

    def add_to_cart_from_product_page(
        self,
        product_card: ProductCard,
        quantity: int = 1,
    ) -> bool:
        """
        Add product to cart from product detail page

        Args:
            product_card: ProductCard to add
            quantity: Quantity to add

        Returns:
            True if successful
        """
        try:
            # Scroll product into view to avoid overlays
            try:
                product_card.locator.scroll_into_view_if_needed(timeout=3000)
                time.sleep(0.5)
            except:
                pass

            # Click product to go to detail page - use force if needed
            try:
                product_card.locator.click(timeout=5000)
            except Exception as e:
                # If regular click fails, try force click to bypass overlays
                print(f"  Regular click failed, trying force click...")
                try:
                    product_card.locator.click(force=True, timeout=5000)
                except:
                    # Last resort: use JavaScript click
                    print(f"  Force click failed, trying JavaScript click...")
                    self.page.evaluate("(element) => element.click()", product_card.locator.element_handle())

            time.sleep(2)

            # Find and click "Add to cart" button
            add_button = self.page.locator(self.store.add_to_cart_button_detail).first
            add_button.wait_for(timeout=5000, state='visible')
            add_button.click()

            print("🛒 Product added to cart")
            time.sleep(0.5)

            # Set quantity if > 1
            if quantity > 1:
                self._set_quantity(quantity)

            return True

        except Exception as e:
            print(f"❌ Could not add from product page: {e}")
            return False

    def _set_quantity(self, quantity: int) -> bool:
        """
        Set product quantity using +/- buttons

        Args:
            quantity: Target quantity

        Returns:
            True if successful
        """
        if quantity <= 1:
            return True

        print(f"➕ Setting quantity to {quantity}...")

        try:
            plus_button = self.page.locator(self.store.quantity_plus).first
            plus_button.wait_for(timeout=5000, state='visible')

            for i in range(quantity - 1):
                plus_button.click()
                time.sleep(0.3)

            print(f"✅ Quantity set to {quantity}")
            return True

        except Exception as e:
            print(f"⚠️  Could not set quantity: {e}")
            return False

    def add_product(
        self,
        product_name: str,
        search_query: str,
        keywords: List[str],
        quantity: int = 1,
    ) -> bool:
        """
        Complete product addition workflow

        Args:
            product_name: Product name (for logging)
            search_query: Search query
            keywords: Keywords for matching
            quantity: Quantity to add

        Returns:
            True if successful
        """
        # Search
        result = self.search_product(search_query, keywords)

        if not result.found or not result.matched_product:
            print(f"❌ Product not found: {product_name}")
            return False

        # Try to add from search page
        success = self.add_to_cart_from_search(result.matched_product, quantity)

        if not success:
            # Fallback: try product page
            print("Trying product detail page...")
            success = self.add_to_cart_from_product_page(result.matched_product, quantity)

        if success:
            print(f"✅ Successfully added: {product_name}")
        else:
            print(f"❌ Failed to add: {product_name}")

        return success

    def verify_cart(self) -> List[CartItem]:
        """
        Navigate to cart and verify contents

        Returns:
            List of CartItem objects in cart
        """
        # TODO: Implement cart navigation and parsing
        # This will require understanding the cart page structure
        print("⚠️  Cart verification not yet implemented")
        return []

    def get_cart_count(self) -> int:
        """
        Get number of items in cart from cart icon

        Returns:
            Number of items in cart
        """
        try:
            # Look for cart count badge
            count_element = self.page.locator(self.store.cart_count)
            count_text = count_element.first.inner_text(timeout=2000)

            # Extract number
            import re
            match = re.search(r'\d+', count_text)
            if match:
                return int(match.group())

        except Exception:
            pass

        return 0
