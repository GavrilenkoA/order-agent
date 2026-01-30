"""
Low-level browser action primitives

Reusable Playwright operations for browser automation
"""

import re
import time
from typing import List, Optional
from playwright.sync_api import Page, Locator, TimeoutError as PlaywrightTimeoutError


def normalize_text(text: str) -> str:
    """
    Normalize text for comparison

    Args:
        text: Text to normalize

    Returns:
        Normalized text (lowercase, collapsed whitespace, stripped)
    """
    return re.sub(r"\s+", " ", text.lower()).strip()


async def click_button(
    page: Page,
    selector: str,
    wait_for_navigation: bool = False,
    timeout: int = 5000,
) -> bool:
    """
    Click a button or element

    Args:
        page: Playwright page
        selector: CSS selector
        wait_for_navigation: Wait for page navigation after click
        timeout: Timeout in milliseconds

    Returns:
        True if successful, False otherwise
    """
    try:
        element = page.locator(selector).first
        element.wait_for(timeout=timeout, state='visible')
        element.click()

        if wait_for_navigation:
            page.wait_for_load_state("networkidle", timeout=10000)

        return True
    except Exception as e:
        print(f"❌ Click failed for '{selector}': {e}")
        return False


def click_button_sync(
    page: Page,
    selector: str,
    wait_for_navigation: bool = False,
    timeout: int = 5000,
) -> bool:
    """
    Synchronous version of click_button

    Args:
        page: Playwright page
        selector: CSS selector
        wait_for_navigation: Wait for page navigation after click
        timeout: Timeout in milliseconds

    Returns:
        True if successful, False otherwise
    """
    try:
        element = page.locator(selector).first
        element.wait_for(timeout=timeout, state='visible')
        element.click()

        if wait_for_navigation:
            try:
                page.wait_for_load_state("networkidle", timeout=10000)
            except:
                pass

        return True
    except Exception as e:
        print(f"❌ Click failed for '{selector}': {e}")
        return False


def fill_input(
    page: Page,
    selector: str,
    text: str,
    clear_first: bool = True,
    press_enter: bool = False,
    timeout: int = 5000,
) -> bool:
    """
    Fill an input field

    Args:
        page: Playwright page
        selector: CSS selector
        text: Text to fill
        clear_first: Clear input before filling
        press_enter: Press Enter after filling
        timeout: Timeout in milliseconds

    Returns:
        True if successful, False otherwise
    """
    try:
        element = page.locator(selector).first
        element.wait_for(timeout=timeout, state='visible')

        if clear_first:
            element.fill("")

        element.fill(text)

        if press_enter:
            element.press("Enter")

        return True
    except Exception as e:
        print(f"❌ Fill failed for '{selector}': {e}")
        return False


def wait_for_element(
    page: Page,
    selector: str,
    state: str = 'visible',
    timeout: int = 5000,
) -> bool:
    """
    Wait for an element to reach a certain state

    Args:
        page: Playwright page
        selector: CSS selector
        state: Element state ('visible', 'attached', 'detached', 'hidden')
        timeout: Timeout in milliseconds

    Returns:
        True if element reached state, False otherwise
    """
    try:
        element = page.locator(selector).first
        element.wait_for(timeout=timeout, state=state)
        return True
    except PlaywrightTimeoutError:
        return False
    except Exception as e:
        print(f"❌ Wait failed for '{selector}': {e}")
        return False


def extract_text(
    page: Page,
    selector: str,
    timeout: int = 2000,
) -> Optional[str]:
    """
    Extract text from an element

    Args:
        page: Playwright page
        selector: CSS selector
        timeout: Timeout in milliseconds

    Returns:
        Extracted text or None if failed
    """
    try:
        element = page.locator(selector).first
        text = element.inner_text(timeout=timeout)
        return text.strip() if text else None
    except Exception:
        return None


def extract_all_text(
    page: Page,
    selector: str,
    timeout: int = 2000,
) -> List[str]:
    """
    Extract text from all matching elements

    Args:
        page: Playwright page
        selector: CSS selector
        timeout: Timeout in milliseconds

    Returns:
        List of extracted texts
    """
    try:
        elements = page.locator(selector)
        count = elements.count()
        texts = []

        for i in range(count):
            try:
                text = elements.nth(i).inner_text(timeout=timeout)
                if text:
                    texts.append(text.strip())
            except Exception:
                continue

        return texts
    except Exception:
        return []


def scroll_to_element(page: Page, selector: str) -> bool:
    """
    Scroll to make an element visible

    Args:
        page: Playwright page
        selector: CSS selector

    Returns:
        True if successful, False otherwise
    """
    try:
        element = page.locator(selector).first
        element.scroll_into_view_if_needed()
        return True
    except Exception as e:
        print(f"❌ Scroll failed for '{selector}': {e}")
        return False


def hover_element(page: Page, selector: str, timeout: int = 5000) -> bool:
    """
    Hover over an element

    Args:
        page: Playwright page
        selector: CSS selector
        timeout: Timeout in milliseconds

    Returns:
        True if successful, False otherwise
    """
    try:
        element = page.locator(selector).first
        element.wait_for(timeout=timeout, state='visible')
        element.hover()
        return True
    except Exception as e:
        print(f"❌ Hover failed for '{selector}': {e}")
        return False


def find_elements_by_multiple_selectors(
    page: Page,
    selectors: List[str],
) -> Optional[Locator]:
    """
    Try multiple selectors and return the first one that finds elements

    Args:
        page: Playwright page
        selectors: List of CSS selectors to try

    Returns:
        Locator for found elements, or None
    """
    for selector in selectors:
        elements = page.locator(selector)
        count = elements.count()
        if count > 0:
            return elements

    return None


def wait_for_network_idle(
    page: Page,
    timeout: int = 10000,
    delay: int = 3000,
) -> bool:
    """
    Wait for network to be idle (with initial delay)

    Args:
        page: Playwright page
        timeout: Timeout in milliseconds
        delay: Initial delay before waiting

    Returns:
        True if successful, False otherwise
    """
    try:
        if delay > 0:
            time.sleep(delay / 1000.0)

        page.wait_for_load_state("networkidle", timeout=timeout)
        return True
    except Exception:
        return False


def get_element_count(page: Page, selector: str) -> int:
    """
    Get count of elements matching selector

    Args:
        page: Playwright page
        selector: CSS selector

    Returns:
        Number of matching elements
    """
    try:
        elements = page.locator(selector)
        return elements.count()
    except Exception:
        return 0


def click_element_by_text(
    page: Page,
    element_type: str,
    text: str,
    partial_match: bool = True,
    timeout: int = 5000,
) -> bool:
    """
    Click an element by its text content

    Args:
        page: Playwright page
        element_type: Element type (e.g., 'button', 'a', 'div')
        text: Text to match
        partial_match: Allow partial text matching
        timeout: Timeout in milliseconds

    Returns:
        True if successful, False otherwise
    """
    try:
        if partial_match:
            selector = f"{element_type}:has-text('{text}')"
        else:
            selector = f"{element_type}:text-is('{text}')"

        element = page.locator(selector).first
        element.wait_for(timeout=timeout, state='visible')
        element.click()
        return True
    except Exception as e:
        print(f"❌ Click by text failed for '{text}': {e}")
        return False


def press_key(
    page: Page,
    selector: str,
    key: str,
    timeout: int = 5000,
) -> bool:
    """
    Press a key on an element

    Args:
        page: Playwright page
        selector: CSS selector
        key: Key to press (e.g., 'Enter', 'Escape', 'ArrowDown')
        timeout: Timeout in milliseconds

    Returns:
        True if successful, False otherwise
    """
    try:
        element = page.locator(selector).first
        element.wait_for(timeout=timeout, state='visible')
        element.press(key)
        return True
    except Exception as e:
        print(f"❌ Key press failed for '{selector}': {e}")
        return False


def is_element_visible(page: Page, selector: str, timeout: int = 1000) -> bool:
    """
    Check if an element is visible

    Args:
        page: Playwright page
        selector: CSS selector
        timeout: Timeout in milliseconds

    Returns:
        True if visible, False otherwise
    """
    try:
        element = page.locator(selector).first
        element.wait_for(timeout=timeout, state='visible')
        return True
    except Exception:
        return False


def get_attribute(
    page: Page,
    selector: str,
    attribute: str,
    timeout: int = 2000,
) -> Optional[str]:
    """
    Get an attribute value from an element

    Args:
        page: Playwright page
        selector: CSS selector
        attribute: Attribute name
        timeout: Timeout in milliseconds

    Returns:
        Attribute value or None
    """
    try:
        element = page.locator(selector).first
        value = element.get_attribute(attribute, timeout=timeout)
        return value
    except Exception:
        return None
