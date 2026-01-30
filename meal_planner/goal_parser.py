"""
Goal parser for converting natural language goals to MacroGoal objects

Supports formats:
- "180g protein, 80g fat, 490g carbs"
- "muscle gain: 180g protein, 80g fat, 490g carbs"
- "protein: 180, fat: 80, carbs: 490"
- Preset goals: "muscle gain", "fat loss", "maintenance"
"""

import re
from typing import Optional, Dict, Any
from .models import MacroGoal


# Preset macro goals for common fitness objectives
PRESET_GOALS = {
    "muscle_gain": MacroGoal(protein_g=180, fat_g=80, carbs_g=490, tolerance_percent=5.0),
    "muscle_gain_aggressive": MacroGoal(protein_g=200, fat_g=90, carbs_g=550, tolerance_percent=5.0),
    "fat_loss": MacroGoal(protein_g=150, fat_g=50, carbs_g=150, tolerance_percent=5.0),
    "maintenance": MacroGoal(protein_g=140, fat_g=70, carbs_g=280, tolerance_percent=5.0),
    "keto": MacroGoal(protein_g=120, fat_g=150, carbs_g=30, tolerance_percent=5.0),
    "low_carb": MacroGoal(protein_g=150, fat_g=100, carbs_g=100, tolerance_percent=5.0),
    "high_carb": MacroGoal(protein_g=130, fat_g=50, carbs_g=400, tolerance_percent=5.0),
    "endurance": MacroGoal(protein_g=120, fat_g=60, carbs_g=450, tolerance_percent=5.0),
}


class GoalParseError(Exception):
    """Raised when goal parsing fails"""
    pass


def parse_goal(goal_text: str, tolerance_percent: float = 5.0) -> MacroGoal:
    """
    Parse a goal string into a MacroGoal object

    Args:
        goal_text: Natural language goal description
        tolerance_percent: Macro tolerance percentage (default 5%)

    Returns:
        MacroGoal object

    Raises:
        GoalParseError: If parsing fails

    Examples:
        >>> parse_goal("180g protein, 80g fat, 490g carbs")
        MacroGoal(protein_g=180, fat_g=80, carbs_g=490)

        >>> parse_goal("muscle gain: 180g protein, 80g fat, 490g carbs")
        MacroGoal(protein_g=180, fat_g=80, carbs_g=490)

        >>> parse_goal("protein: 180, fat: 80, carbs: 490")
        MacroGoal(protein_g=180, fat_g=80, carbs_g=490)

        >>> parse_goal("muscle gain")
        MacroGoal(protein_g=180, fat_g=80, carbs_g=490)
    """
    goal_text = goal_text.strip().lower()

    # Normalize text for preset matching (remove special chars, collapse spaces)
    normalized_text = goal_text.replace("_", " ").replace("-", " ")
    normalized_text = " ".join(normalized_text.split())  # Collapse multiple spaces

    # Check for preset goals
    for preset_name, preset_goal in PRESET_GOALS.items():
        # Normalize preset name (convert underscores to spaces)
        normalized_preset = preset_name.replace("_", " ")

        # Check if preset name is in the text
        if normalized_preset in normalized_text:
            # If there are additional macros specified after the preset name, use those instead
            if any(marker in goal_text for marker in ["protein", "fat", "carbs"]):
                # Check if these markers come AFTER the preset name
                preset_pos = normalized_text.find(normalized_preset)
                macro_positions = [
                    normalized_text.find(marker)
                    for marker in ["protein", "fat", "carbs"]
                    if marker in normalized_text
                ]
                if macro_positions and min(macro_positions) > preset_pos:
                    # Macros come after preset, so parse them
                    break

            # Return the preset goal
            return MacroGoal(
                protein_g=preset_goal.protein_g,
                fat_g=preset_goal.fat_g,
                carbs_g=preset_goal.carbs_g,
                tolerance_percent=tolerance_percent,
            )

    # Parse explicit macro values
    parsed = _parse_explicit_macros(goal_text)

    if parsed["protein"] is None or parsed["fat"] is None or parsed["carbs"] is None:
        raise GoalParseError(
            f"Could not parse goal: '{goal_text}'. "
            f"Expected format: 'XXXg protein, XXXg fat, XXXg carbs' or preset name."
        )

    return MacroGoal(
        protein_g=parsed["protein"],
        fat_g=parsed["fat"],
        carbs_g=parsed["carbs"],
        calories_kcal=parsed.get("calories"),
        tolerance_percent=tolerance_percent,
    )


def _parse_explicit_macros(text: str) -> Dict[str, Optional[float]]:
    """
    Parse explicit macro values from text

    Supports patterns:
    - "180g protein" or "protein 180g" or "protein: 180g"
    - "protein: 180" (assumes grams)
    - "180 protein" (no unit, assumes grams)
    """
    result = {
        "protein": None,
        "fat": None,
        "carbs": None,
        "calories": None,
    }

    # Regex patterns for different formats
    patterns = [
        # "180g protein" - number before macro name (requires 'g' to avoid false matches)
        r"(\d+(?:\.\d+)?)\s*g\s+(protein|fat|carbs?|calories?)",
        # "protein: 180" or "protein:180g" - requires colon
        r"(protein|fat|carbs?|calories?)\s*:\s*(\d+(?:\.\d+)?)\s*g?",
        # "protein 180g" - macro name before number with 'g'
        r"(protein|fat|carbs?|calories?)\s+(\d+(?:\.\d+)?)\s*g",
    ]

    for pattern in patterns:
        matches = re.finditer(pattern, text, re.IGNORECASE)
        for match in matches:
            groups = match.groups()

            # Determine which group is the number and which is the macro name
            if groups[0].replace(".", "").isdigit():
                value = float(groups[0])
                macro = groups[1].lower()
            else:
                macro = groups[0].lower()
                value = float(groups[1])

            # Normalize macro name
            if "protein" in macro:
                result["protein"] = value
            elif "fat" in macro:
                result["fat"] = value
            elif "carb" in macro:
                result["carbs"] = value
            elif "calor" in macro or "kcal" in macro:
                result["calories"] = value

    return result


def get_preset_goals() -> Dict[str, MacroGoal]:
    """
    Get all available preset goals

    Returns:
        Dictionary of preset name to MacroGoal
    """
    return PRESET_GOALS.copy()


def list_preset_goals() -> str:
    """
    Get a formatted string listing all preset goals

    Returns:
        Formatted string with all presets
    """
    lines = ["Available Preset Goals:", ""]

    for name, goal in PRESET_GOALS.items():
        display_name = name.replace("_", " ").title()
        lines.append(f"  {display_name}:")
        lines.append(f"    Protein: {goal.protein_g}g")
        lines.append(f"    Fat: {goal.fat_g}g")
        lines.append(f"    Carbs: {goal.carbs_g}g")
        lines.append(f"    Calories: {goal.calories_kcal:.0f} kcal")
        lines.append("")

    return "\n".join(lines)


def validate_goal(goal: MacroGoal) -> tuple[bool, Optional[str]]:
    """
    Validate that a macro goal is reasonable

    Args:
        goal: MacroGoal to validate

    Returns:
        (is_valid, error_message)
    """
    # Check for negative values
    if goal.protein_g < 0 or goal.fat_g < 0 or goal.carbs_g < 0:
        return False, "Macro values cannot be negative"

    # Check for zero values
    if goal.protein_g == 0:
        return False, "Protein cannot be zero"

    # Check for unreasonably low values
    if goal.protein_g < 50:
        return False, "Protein too low (<50g). Minimum 50g recommended."

    if goal.fat_g < 20 and goal.carbs_g < 50:
        return False, "Both fat and carbs are very low. At least one should be higher."

    # Check for unreasonably high values (likely typos)
    if goal.protein_g > 500:
        return False, "Protein too high (>500g). Did you mean 250g?"

    if goal.fat_g > 300:
        return False, "Fat too high (>300g). Did you mean 150g?"

    if goal.carbs_g > 1000:
        return False, "Carbs too high (>1000g). Did you mean 500g?"

    # Check total calories are reasonable
    if goal.calories_kcal and goal.calories_kcal < 1000:
        return False, "Total calories too low (<1000 kcal)"

    if goal.calories_kcal and goal.calories_kcal > 6000:
        return False, "Total calories too high (>6000 kcal)"

    return True, None


def parse_and_validate_goal(goal_text: str, tolerance_percent: float = 5.0) -> MacroGoal:
    """
    Parse and validate a goal string

    Args:
        goal_text: Goal string to parse
        tolerance_percent: Tolerance percentage

    Returns:
        Validated MacroGoal

    Raises:
        GoalParseError: If parsing or validation fails
    """
    goal = parse_goal(goal_text, tolerance_percent)
    is_valid, error = validate_goal(goal)

    if not is_valid:
        raise GoalParseError(f"Invalid goal: {error}")

    return goal


def interactive_goal_builder() -> MacroGoal:
    """
    Interactive CLI wizard for building a macro goal

    Returns:
        MacroGoal object
    """
    print("\n" + "=" * 60)
    print("INTERACTIVE GOAL BUILDER")
    print("=" * 60 + "\n")

    # Option 1: Use preset
    print("Choose an option:")
    print("  1. Use a preset goal")
    print("  2. Enter custom macros")
    print()

    choice = input("Enter choice (1 or 2): ").strip()

    if choice == "1":
        # Show presets
        print("\n" + list_preset_goals())
        preset_name = input("Enter preset name: ").strip().lower().replace(" ", "_")

        if preset_name in PRESET_GOALS:
            goal = PRESET_GOALS[preset_name]
            print(f"\n✅ Selected preset: {preset_name}")
            print(f"   Protein: {goal.protein_g}g")
            print(f"   Fat: {goal.fat_g}g")
            print(f"   Carbs: {goal.carbs_g}g")
            print(f"   Calories: {goal.calories_kcal:.0f} kcal")
            return goal
        else:
            print(f"❌ Unknown preset: {preset_name}")
            print("Falling back to custom input...\n")

    # Option 2: Custom macros
    print("\nEnter your macro targets:")

    while True:
        try:
            protein = float(input("  Protein (g): ").strip())
            fat = float(input("  Fat (g): ").strip())
            carbs = float(input("  Carbs (g): ").strip())

            tolerance_input = input("  Tolerance % (default 5.0): ").strip()
            tolerance = float(tolerance_input) if tolerance_input else 5.0

            goal = MacroGoal(
                protein_g=protein,
                fat_g=fat,
                carbs_g=carbs,
                tolerance_percent=tolerance,
            )

            # Validate
            is_valid, error = validate_goal(goal)
            if not is_valid:
                print(f"\n❌ {error}")
                print("Please try again.\n")
                continue

            print(f"\n✅ Goal created:")
            print(f"   Protein: {goal.protein_g}g")
            print(f"   Fat: {goal.fat_g}g")
            print(f"   Carbs: {goal.carbs_g}g")
            print(f"   Calories: {goal.calories_kcal:.0f} kcal")
            print(f"   Tolerance: ±{goal.tolerance_percent}%")

            return goal

        except ValueError as e:
            print(f"\n❌ Invalid input: {e}")
            print("Please enter numeric values.\n")
