"""
Cart state management and synchronization

Tracks expected vs actual cart state and calculates required actions
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set
from enum import Enum


class CartActionType(Enum):
    """Types of cart actions"""
    ADD = "add"
    REMOVE = "remove"
    INCREASE = "increase"
    DECREASE = "decrease"
    SET_QUANTITY = "set_quantity"


@dataclass
class CartItem:
    """An item in the cart"""
    product_id: str
    product_name: str
    quantity: int
    price: Optional[float] = None
    verified: bool = False  # Whether this item was verified in actual cart

    def __hash__(self):
        return hash(self.product_id)


@dataclass
class CartAction:
    """An action to perform on the cart"""
    action_type: CartActionType
    product_id: str
    product_name: str
    quantity: int = 1  # For add/increase/decrease
    target_quantity: Optional[int] = None  # For set_quantity

    def __str__(self) -> str:
        if self.action_type == CartActionType.ADD:
            return f"Add {self.product_name} x{self.quantity}"
        elif self.action_type == CartActionType.REMOVE:
            return f"Remove {self.product_name}"
        elif self.action_type == CartActionType.INCREASE:
            return f"Increase {self.product_name} by {self.quantity}"
        elif self.action_type == CartActionType.DECREASE:
            return f"Decrease {self.product_name} by {self.quantity}"
        elif self.action_type == CartActionType.SET_QUANTITY:
            return f"Set {self.product_name} to {self.target_quantity}"
        return f"Unknown action for {self.product_name}"


@dataclass
class CartState:
    """Current state of the shopping cart"""
    items: Dict[str, CartItem] = field(default_factory=dict)
    total_items: int = 0
    last_updated: Optional[str] = None

    def add_item(self, item: CartItem):
        """Add or update an item in the cart"""
        if item.product_id in self.items:
            # Update existing item
            existing = self.items[item.product_id]
            existing.quantity += item.quantity
        else:
            # Add new item
            self.items[item.product_id] = item

        self._recalculate_total()

    def remove_item(self, product_id: str):
        """Remove an item from the cart"""
        if product_id in self.items:
            del self.items[product_id]
            self._recalculate_total()

    def set_quantity(self, product_id: str, quantity: int):
        """Set the quantity of an item"""
        if product_id in self.items:
            self.items[product_id].quantity = quantity
            self._recalculate_total()

    def get_item(self, product_id: str) -> Optional[CartItem]:
        """Get an item by product ID"""
        return self.items.get(product_id)

    def has_item(self, product_id: str) -> bool:
        """Check if cart has an item"""
        return product_id in self.items

    def clear(self):
        """Clear all items from cart"""
        self.items.clear()
        self.total_items = 0

    def _recalculate_total(self):
        """Recalculate total number of items"""
        self.total_items = sum(item.quantity for item in self.items.values())

    def get_summary(self) -> str:
        """Get a human-readable summary"""
        if not self.items:
            return "Cart is empty"

        lines = [f"Cart ({len(self.items)} products, {self.total_items} items):"]
        for item in self.items.values():
            verified_marker = "✓" if item.verified else " "
            lines.append(f"  [{verified_marker}] {item.product_name} x{item.quantity}")

        return "\n".join(lines)


class CartManager:
    """Manages cart state and synchronization"""

    def __init__(self):
        """Initialize cart manager"""
        self.current_state = CartState()
        self.target_state = CartState()

    def set_target_from_meal_plan(self, meal_plan):
        """
        Set target cart state from a meal plan

        Args:
            meal_plan: MealPlan object from meal_planner module
        """
        self.target_state = CartState()

        for selection in meal_plan.selections:
            item = CartItem(
                product_id=selection.product.id,
                product_name=selection.product.name,
                quantity=selection.quantity,
            )
            self.target_state.add_item(item)

    def set_target_from_product_list(self, products: List[Dict]):
        """
        Set target cart state from a list of product dicts

        Args:
            products: List of dicts with 'id', 'name', 'quantity'
        """
        self.target_state = CartState()

        for product_dict in products:
            item = CartItem(
                product_id=product_dict.get('id', product_dict['name']),
                product_name=product_dict['name'],
                quantity=product_dict.get('quantity', 1),
            )
            self.target_state.add_item(item)

    def update_current_state(self, action: CartAction):
        """
        Update current cart state based on an action

        Args:
            action: CartAction that was performed
        """
        if action.action_type == CartActionType.ADD:
            item = CartItem(
                product_id=action.product_id,
                product_name=action.product_name,
                quantity=action.quantity,
            )
            self.current_state.add_item(item)

        elif action.action_type == CartActionType.REMOVE:
            self.current_state.remove_item(action.product_id)

        elif action.action_type == CartActionType.INCREASE:
            if self.current_state.has_item(action.product_id):
                item = self.current_state.get_item(action.product_id)
                item.quantity += action.quantity
                self.current_state._recalculate_total()

        elif action.action_type == CartActionType.DECREASE:
            if self.current_state.has_item(action.product_id):
                item = self.current_state.get_item(action.product_id)
                item.quantity = max(0, item.quantity - action.quantity)
                self.current_state._recalculate_total()

        elif action.action_type == CartActionType.SET_QUANTITY:
            if action.target_quantity is not None:
                self.current_state.set_quantity(action.product_id, action.target_quantity)

    def calculate_diff(self) -> List[CartAction]:
        """
        Calculate actions needed to match target state

        Returns:
            List of CartAction objects
        """
        actions = []

        # Track which target items we've handled
        handled_ids: Set[str] = set()

        # Check items in target
        for product_id, target_item in self.target_state.items.items():
            handled_ids.add(product_id)

            current_item = self.current_state.get_item(product_id)

            if current_item is None:
                # Item not in cart, need to add
                actions.append(CartAction(
                    action_type=CartActionType.ADD,
                    product_id=product_id,
                    product_name=target_item.product_name,
                    quantity=target_item.quantity,
                ))
            elif current_item.quantity != target_item.quantity:
                # Item exists but wrong quantity
                actions.append(CartAction(
                    action_type=CartActionType.SET_QUANTITY,
                    product_id=product_id,
                    product_name=target_item.product_name,
                    target_quantity=target_item.quantity,
                ))

        # Check items in current state that shouldn't be there
        for product_id, current_item in self.current_state.items.items():
            if product_id not in handled_ids:
                # Item in cart but not in target, remove it
                actions.append(CartAction(
                    action_type=CartActionType.REMOVE,
                    product_id=product_id,
                    product_name=current_item.product_name,
                ))

        return actions

    def verify_state(self, actual_items: List[CartItem]):
        """
        Verify current state against actual cart contents

        Args:
            actual_items: List of CartItem objects from actual cart

        Returns:
            True if state matches, False otherwise
        """
        # Create a state from actual items
        actual_state = CartState()
        for item in actual_items:
            item.verified = True
            actual_state.add_item(item)

        # Update current state
        self.current_state = actual_state

        # Compare with target
        if len(actual_state.items) != len(self.target_state.items):
            return False

        for product_id, target_item in self.target_state.items.items():
            actual_item = actual_state.get_item(product_id)
            if actual_item is None:
                return False
            if actual_item.quantity != target_item.quantity:
                return False

        return True

    def get_progress_summary(self) -> str:
        """
        Get a summary of progress towards target

        Returns:
            Human-readable progress summary
        """
        current_count = len(self.current_state.items)
        target_count = len(self.target_state.items)
        current_total = self.current_state.total_items
        target_total = self.target_state.total_items

        lines = [
            "Cart Progress:",
            f"  Products: {current_count}/{target_count}",
            f"  Total items: {current_total}/{target_total}",
        ]

        # Show which items are complete
        complete = []
        incomplete = []

        for product_id, target_item in self.target_state.items.items():
            current_item = self.current_state.get_item(product_id)

            if current_item and current_item.quantity == target_item.quantity:
                complete.append(f"✓ {target_item.product_name}")
            elif current_item:
                incomplete.append(
                    f"⚠ {target_item.product_name} "
                    f"({current_item.quantity}/{target_item.quantity})"
                )
            else:
                incomplete.append(f"✗ {target_item.product_name}")

        if complete:
            lines.append("\nComplete:")
            lines.extend(f"  {item}" for item in complete)

        if incomplete:
            lines.append("\nIncomplete:")
            lines.extend(f"  {item}" for item in incomplete)

        return "\n".join(lines)

    def is_complete(self) -> bool:
        """Check if current state matches target state"""
        actions = self.calculate_diff()
        return len(actions) == 0

    def reset(self):
        """Reset both current and target states"""
        self.current_state = CartState()
        self.target_state = CartState()
