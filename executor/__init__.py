"""
Execution orchestration for meal plans

This module provides:
- PlanExecutor: Execute meal plans with browser automation
- ExecutionReport: Track and report execution results
"""

from .plan_executor import PlanExecutor, ExecutionReport, ExecutionResult, ExecutionStatus

__version__ = "3.0.0"
__all__ = [
    "PlanExecutor",
    "ExecutionReport",
    "ExecutionResult",
    "ExecutionStatus",
]
