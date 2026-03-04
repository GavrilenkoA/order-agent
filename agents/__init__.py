"""
Agent-based browser automation for order execution

This module provides:
- BrowserAgent: High-level browser automation
- CartManager: Cart state tracking and synchronization
- Action primitives: Low-level browser operations
- Store configurations: Perekrestok support
"""

from .browser_agent import BrowserAgent
from .cart_manager import CartManager, CartState, CartItem, CartAction, CartActionType
from .actions import (
    click_button,
    fill_input,
    wait_for_element,
    extract_text,
    extract_all_text,
    scroll_to_element,
    hover_element,
    normalize_text,
)
from .stores import (
    StoreConfig,
    STORES,
    PEREKRESTOK,
    get_store,
)

__version__ = "4.0.0"
__all__ = [
    # Browser agent
    "BrowserAgent",
    # Cart management
    "CartManager",
    "CartState",
    "CartItem",
    "CartAction",
    "CartActionType",
    # Actions
    "click_button",
    "fill_input",
    "wait_for_element",
    "extract_text",
    "extract_all_text",
    "scroll_to_element",
    "hover_element",
    "normalize_text",
    # Store configs
    "StoreConfig",
    "STORES",
    "PEREKRESTOK",
    "get_store",
]
