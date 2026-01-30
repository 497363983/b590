from flask import Flask, flash, render_template, request
import os
import re
import secrets
import sqlite3
from werkzeug.exceptions import abort
from equation_solver import solve_equation

app = Flask(__name__)
# In production, set SECRET_KEY in the environment to keep sessions stable and secure.
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY") or secrets.token_hex(32)

_ALLOWED_IDENTIFIERS = {
    "x",
    "y",
    "sin",
    "cos",
    "tan",
    "asin",
    "acos",
    "atan",
    "sqrt",
    "abs",
    "log",
    "ln",
    "exp",
    "pi",
    "e",
}


def _sanitize_function_input(raw_value: str) -> str:
    # Keep input small to reduce abuse/DoS risk.
    raw_value = (raw_value or "").strip()
    if not raw_value:
        raise ValueError("Please enter a function (e.g. y = x^2).")
    if len(raw_value) > 200:
        raise ValueError("Function is too long.")

    # Accept either "x^2" or "y = x^2" style inputs.
    if raw_value.count("=") > 1:
        raise ValueError("Please provide a single expression (e.g. y = sin(x)).")
    if "=" in raw_value:
        left, right = [part.strip() for part in raw_value.split("=", 1)]
        if left and left.lower().replace(" ", "") not in {"y", "f(x)", "y(x)"}:
            raise ValueError("Left side must be 'y' (e.g. y = f(x)).")
        raw_value = right

    # Reject characters outside a conservative whitelist.
    if not re.fullmatch(r"[0-9A-Za-z+\-*/^().,\s]*", raw_value):
        raise ValueError("Function contains unsupported characters.")

    # Only allow known identifiers (defence-in-depth; JS will validate too).
    identifiers = re.findall(r"[A-Za-z]+", raw_value)
    unknown = sorted({name.lower() for name in identifiers} - _ALLOWED_IDENTIFIERS)
    if unknown:
        raise ValueError(f"Unsupported function/identifier: {', '.join(unknown)}")

    # Normalise to what the front-end parser expects.
    expression = re.sub(r"\s+", "", raw_value)
    expression = expression.replace("**", "^")
    expression = re.sub(r"\bln\(", "log(", expression, flags=re.IGNORECASE)

    # Block extremely large constant exponents (simple DoS guard).
    if re.search(r"\^\d{3,}", expression):
        raise ValueError("Exponent is too large.")

    return expression

@app.route('/')
def index():
    return render_template("index.html")

@app.route('/about')
def about():
    return render_template('about.html')


@app.route('/equation', methods=['GET', 'POST'])
def equation():
    answer = ""

    if request.method == 'POST':
        # Get the form data
        equation_input = request.form.get('equation', '').strip()
        variable_input = request.form.get('variable', '').strip()

        # Validate that both fields have content
        if equation_input and variable_input:
            # Use our equation solver to get the answer
            answer = solve_equation(equation_input, variable_input)
        else:
            answer = "Please fill in both the equation and variable fields."

    return render_template('equationSolver.html', answer=answer)


@app.route('/graph', methods=['GET', 'POST'])
def graph():
    function_input = ""
    function_expr = ""

    if request.method == "POST":
        function_input = request.form.get("function", "")
        try:
            function_expr = _sanitize_function_input(function_input)
        except ValueError as e:
            flash(str(e))
            function_expr = ""

    return render_template("graph.html", function_input=function_input, function_expr=function_expr)
