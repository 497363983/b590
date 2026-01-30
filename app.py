from flask import Flask, render_template, request
import sqlite3
from werkzeug.exceptions import abort
from equation_solver import solve_equation

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your secret key'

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


@app.route('/graph')
def graph():
    return render_template('graph.html')

