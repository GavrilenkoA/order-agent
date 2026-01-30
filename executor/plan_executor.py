"""
Meal plan execution orchestrator

Coordinates browser automation to execute meal plans
"""

import time
from typing import List, Dict, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum

from agents import BrowserAgent, CartManager, CartAction, CartActionType, CartItem


class ExecutionStatus(Enum):
    """Status of execution"""
    SUCCESS = "success"
    PARTIAL = "partial"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class ExecutionResult:
    """Result of executing a single product"""
    product_id: str
    product_name: str
    quantity_requested: int
    quantity_added: int
    success: bool
    error: Optional[str] = None
    duration_seconds: float = 0.0


@dataclass
class ExecutionReport:
    """Complete execution report"""
    plan_id: str
    status: ExecutionStatus
    total_products: int
    successful: int
    failed: int
    results: List[ExecutionResult] = field(default_factory=list)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    total_duration_seconds: float = 0.0

    @property
    def success_rate(self) -> float:
        """Calculate success rate as percentage"""
        if self.total_products == 0:
            return 0.0
        return (self.successful / self.total_products) * 100.0

    def get_summary(self) -> str:
        """Get human-readable summary"""
        lines = [
            "=" * 60,
            "EXECUTION REPORT",
            "=" * 60,
            f"Plan ID: {self.plan_id}",
            f"Status: {self.status.value}",
            f"Success Rate: {self.success_rate:.1f}% ({self.successful}/{self.total_products})",
            f"Duration: {self.total_duration_seconds:.1f}s",
            "",
        ]

        if self.successful > 0:
            lines.append("✅ Successfully Added:")
            for result in self.results:
                if result.success:
                    lines.append(
                        f"   • {result.product_name} x{result.quantity_added} "
                        f"({result.duration_seconds:.1f}s)"
                    )
            lines.append("")

        if self.failed > 0:
            lines.append("❌ Failed:")
            for result in self.results:
                if not result.success:
                    error_msg = f" - {result.error}" if result.error else ""
                    lines.append(f"   • {result.product_name}{error_msg}")
            lines.append("")

        lines.append("=" * 60)

        return "\n".join(lines)


class PlanExecutor:
    """
    Execute meal plans using browser automation

    Coordinates BrowserAgent and CartManager to add products to cart
    """

    def __init__(
        self,
        base_url: str = "https://www.perekrestok.ru",
        user_data_dir: str = "./user_data",
        headless: bool = False,
    ):
        """
        Initialize plan executor

        Args:
            base_url: Website base URL
            user_data_dir: Browser user data directory
            headless: Run browser in headless mode
        """
        self.base_url = base_url
        self.user_data_dir = user_data_dir
        self.headless = headless

    def execute_meal_plan(
        self,
        meal_plan,
        wait_for_login: bool = True,
        retry_failed: bool = False,
        keep_open_for_checkout: bool = False,
    ) -> ExecutionReport:
        """
        Execute a meal plan

        Args:
            meal_plan: MealPlan object from meal_planner module
            wait_for_login: Wait for manual login before execution
            retry_failed: Retry failed products once
            keep_open_for_checkout: Keep browser open after execution for manual checkout

        Returns:
            ExecutionReport with results
        """
        # Initialize report
        report = ExecutionReport(
            plan_id=meal_plan.plan_id,
            status=ExecutionStatus.FAILED,
            total_products=len(meal_plan.selections),
            successful=0,
            failed=0,
            started_at=datetime.now(),
        )

        # Initialize cart manager
        cart_manager = CartManager()
        cart_manager.set_target_from_meal_plan(meal_plan)

        print(f"\n{'=' * 60}")
        print(f"🛒 EXECUTING MEAL PLAN: {meal_plan.plan_id}")
        print(f"{'=' * 60}")
        print(f"Products to add: {len(meal_plan.selections)}")
        print(f"Total items: {meal_plan.total_items}")
        print(f"{'=' * 60}\n")

        # Launch browser
        with BrowserAgent(self.base_url, self.user_data_dir, self.headless) as agent:
            # Navigate to home page
            if not agent.navigate_to_home():
                report.status = ExecutionStatus.FAILED
                report.completed_at = datetime.now()
                return report

            # Wait for manual login if needed
            if wait_for_login:
                agent.wait_for_manual_login()

            # Execute each product
            for idx, selection in enumerate(meal_plan.selections, 1):
                product = selection.product
                quantity = selection.quantity

                print(f"\n[{idx}/{len(meal_plan.selections)}] Processing...")
                print(f"Product: {product.name}")
                print(f"Quantity: {quantity}")

                # Start timing
                start_time = time.time()

                # Try to add product
                success = agent.add_product(
                    product_name=product.name,
                    search_query=product.get_search_query(),
                    keywords=product.search_keywords,
                    quantity=quantity,
                )

                # Calculate duration
                duration = time.time() - start_time

                # Create result
                result = ExecutionResult(
                    product_id=product.id,
                    product_name=product.name,
                    quantity_requested=quantity,
                    quantity_added=quantity if success else 0,
                    success=success,
                    duration_seconds=duration,
                )

                if success:
                    report.successful += 1
                    # Update cart manager
                    action = CartAction(
                        action_type=CartActionType.ADD,
                        product_id=product.id,
                        product_name=product.name,
                        quantity=quantity,
                    )
                    cart_manager.update_current_state(action)
                else:
                    report.failed += 1
                    result.error = "Could not add to cart"

                report.results.append(result)

                # Small pause between products
                time.sleep(1)

            # Show progress
            print("\n" + cart_manager.get_progress_summary())

            # Keep browser open for manual checkout if requested
            if keep_open_for_checkout:
                print("\n" + "=" * 60)
                print("🛒 КОРЗИНА ГОТОВА К ОПЛАТЕ!")
                print("=" * 60)
                print("\nБраузер остаётся открытым для ручной оплаты.")
                print("Когда закончите оплату, нажмите Enter для завершения...")
                input()

        # Finalize report
        report.completed_at = datetime.now()
        report.total_duration_seconds = (
            report.completed_at - report.started_at
        ).total_seconds()

        # Determine status
        if report.failed == 0:
            report.status = ExecutionStatus.SUCCESS
        elif report.successful > 0:
            report.status = ExecutionStatus.PARTIAL
        else:
            report.status = ExecutionStatus.FAILED

        return report

    def execute_product_list(
        self,
        products: List[Dict],
        wait_for_login: bool = True,
    ) -> ExecutionReport:
        """
        Execute a simple product list (legacy compatibility)

        Args:
            products: List of product dicts with keys:
                      - name: Product name
                      - weight: Product weight (optional)
                      - quantity: Quantity to add
                      - search_keywords: List of keywords for matching
            wait_for_login: Wait for manual login

        Returns:
            ExecutionReport with results
        """
        # Create a simple plan ID
        plan_id = f"product_list_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

        # Initialize report
        report = ExecutionReport(
            plan_id=plan_id,
            status=ExecutionStatus.FAILED,
            total_products=len(products),
            successful=0,
            failed=0,
            started_at=datetime.now(),
        )

        print(f"\n{'=' * 60}")
        print(f"🛒 ADDING PRODUCTS TO CART")
        print(f"{'=' * 60}")
        print(f"Total products: {len(products)}")
        print(f"{'=' * 60}\n")

        # Launch browser
        with BrowserAgent(self.base_url, self.user_data_dir, self.headless) as agent:
            # Navigate to home page
            if not agent.navigate_to_home():
                report.status = ExecutionStatus.FAILED
                report.completed_at = datetime.now()
                return report

            # Wait for manual login if needed
            if wait_for_login:
                agent.wait_for_manual_login()

            # Execute each product
            for idx, product_dict in enumerate(products, 1):
                name = product_dict.get("name", "")
                weight = product_dict.get("weight", "")
                quantity = product_dict.get("quantity", 1)
                keywords = product_dict.get("search_keywords", [])

                search_query = f"{name} {weight}".strip()

                print(f"\n[{idx}/{len(products)}] Processing...")
                print(f"Product: {name}")

                # Start timing
                start_time = time.time()

                # Try to add product
                success = agent.add_product(
                    product_name=name,
                    search_query=search_query,
                    keywords=keywords,
                    quantity=quantity,
                )

                # Calculate duration
                duration = time.time() - start_time

                # Create result
                result = ExecutionResult(
                    product_id=name,  # Use name as ID for simple lists
                    product_name=name,
                    quantity_requested=quantity,
                    quantity_added=quantity if success else 0,
                    success=success,
                    duration_seconds=duration,
                )

                if success:
                    report.successful += 1
                else:
                    report.failed += 1
                    result.error = "Could not add to cart"

                report.results.append(result)

                # Small pause between products
                time.sleep(1)

        # Finalize report
        report.completed_at = datetime.now()
        report.total_duration_seconds = (
            report.completed_at - report.started_at
        ).total_seconds()

        # Determine status
        if report.failed == 0:
            report.status = ExecutionStatus.SUCCESS
        elif report.successful > 0:
            report.status = ExecutionStatus.PARTIAL
        else:
            report.status = ExecutionStatus.FAILED

        return report
