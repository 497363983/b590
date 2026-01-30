# equation_solver.py
import sympy as sp
from sympy.parsing.sympy_parser import parse_expr
from sympy import symbols, Eq, solve
import re


def solve_equation(equation_str, variable_str):
    """
    Solves a mathematical equation for a specified variable.

    Args:
        equation_str (str): The equation as a string (e.g., "23 - a = 4*a - 2")
        variable_str (str): The variable to solve for (e.g., "a")

    Returns:
        str: The solution(s) as a formatted string, or an error message

    Example:
        solve_equation("23 - a = 4*a - 2", "a") returns "a = 5"
    """
    try:
        # Clean up the input strings
        equation_str = equation_str.strip()
        variable_str = variable_str.strip()

        # Validate inputs
        if not equation_str or not variable_str:
            return "Error: Please provide both an equation and a variable to solve for."

        # Check if equation contains an equals sign
        if '=' not in equation_str:
            return "Error: Equation must contain an equals sign (=)."

        # Split the equation at the equals sign
        left_side, right_side = equation_str.split('=', 1)

        # Define the variable as a symbol
        variable = symbols(variable_str)

        # Parse both sides of the equation
        # We need to handle implicit multiplication (like 4a instead of 4*a)
        left_expr = parse_expr(left_side, transformations='all')
        right_expr = parse_expr(right_side, transformations='all')

        # Create the equation object (left_side = right_side becomes left_side - right_side = 0)
        equation = Eq(left_expr, right_expr)

        # Solve the equation
        solutions = solve(equation, variable)

        # Format the output
        if not solutions:
            return f"No solution found for variable '{variable_str}'."
        elif len(solutions) == 1:
            # Single solution
            solution = solutions[0]
            return f"{variable_str} = {solution}"
        else:
            # Multiple solutions
            solution_strings = [f"{variable_str} = {sol}" for sol in solutions]
            return "Multiple solutions: " + ", ".join(solution_strings)

    except Exception as e:
        # Handle various types of errors that might occur
        error_msg = str(e)

        # Provide more user-friendly error messages for common issues
        if "name" in error_msg.lower() and "not defined" in error_msg.lower():
            return f"Error: Unknown variable or function in equation. Make sure all variables are properly defined."
        elif "invalid syntax" in error_msg.lower():
            return "Error: Invalid equation syntax. Please check your equation format."
        else:
            return f"Error solving equation: {error_msg}"


def validate_equation_format(equation_str):
    """
    Validates basic equation format before attempting to solve.

    Args:
        equation_str (str): The equation string to validate

    Returns:
        tuple: (is_valid: bool, error_message: str)
    """
    # Check for equals sign
    if '=' not in equation_str:
        return False, "Equation must contain an equals sign (=)"

    # Check for multiple equals signs
    if equation_str.count('=') > 1:
        return False, "Equation should contain only one equals sign (=)"

    # Check for empty sides
    left, right = equation_str.split('=', 1)
    if not left.strip() or not right.strip():
        return False, "Both sides of the equation must contain expressions"

    return True, ""


# Example usage and test function
def test_solver():
    """
    Test function to verify the equation solver works correctly.
    You can run this to test various equation types.
    """
    test_cases = [
        ("23 - a = 4*a - 2", "a"),  # Should give a = 5
        ("2*x + 3 = 7", "x"),  # Should give x = 2
        ("y**2 - 4 = 0", "y"),  # Should give y = -2, 2
    ]

    print("Testing equation solver:")
    for equation, variable in test_cases:
        result = solve_equation(equation, variable)
        print(f"Equation: {equation}, Variable: {variable}")
        print(f"Result: {result}\n")


if __name__ == "__main__":
    # Run tests if this file is executed directly
    test_solver()