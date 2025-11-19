import streamlit as st
import math
import pandas as pd

def safe_eval(expr, x):
    allowed_names = {
        "x": x,
        "math": math,
        "sin": math.sin,
        "cos": math.cos,
        "tan": math.tan,
        "exp": math.exp,
        "log": math.log,
        "sqrt": math.sqrt,
        "pi": math.pi,
        "e": math.e,
        "abs": abs
    }
    return eval(expr, {"__builtins__": None}, allowed_names)

st.title("Root-Finding Web GUI")

method_options = [
    "Bisection Method",
    "Regula Falsi (False Position) Method",
    "Secant Method",
    "Newton–Raphson Method",
    "Fixed Point Iteration Method",
    "Modified Secant Method"
]
selected_method = st.selectbox("Select a method:", method_options)
method_index = method_options.index(selected_method) + 1

f_expr = st.text_input("Enter the function f(x) as a Python expression (e.g., 'x**2 - 2'):")

if not f_expr:
    st.warning("Please enter the function f(x).")
else:
    def f(x):
        return safe_eval(f_expr, x)

    if method_index == 4:  # Newton needs derivative approximation
        def df(x):
            eps = 1e-8
            return (f(x + eps) - f(x - eps)) / (2 * eps)

    g_expr = None
    if method_index == 5:  # Fixed Point needs g(x)
        g_expr = st.text_input("Enter the function g(x) for fixed point iteration (e.g., 'math.sqrt(2 + x)'):")
        if not g_expr:
            st.warning("Please enter g(x) for Fixed Point Iteration.")
        else:
            def g(x):
                return safe_eval(g_expr, x)

    # Inputs for parameters
    col1, col2 = st.columns(2)
    with col1:
        max_iter = st.number_input("Maximum number of iterations:", min_value=1, value=100)
    with col2:
        tol = st.number_input("Tolerance:", value=1e-6, format="%.10f")

    # Method-specific inputs
    if method_index in [1, 2]:  # Bisection, Regula Falsi
        a = st.number_input("Initial lower bound a:")
        b = st.number_input("Initial upper bound b:")
    elif method_index == 3:  # Secant
        x0 = st.number_input("Initial guess x0:")
        x1 = st.number_input("Initial guess x1:")
    elif method_index in [4, 5]:  # Newton, Fixed Point
        x0 = st.number_input("Initial guess x0:")
    elif method_index == 6:  # Modified Secant
        x0 = st.number_input("Initial guess x0:")
        delta = st.number_input("Small perturbation delta:", value=0.01)

    if st.button("Compute"):
        if method_index == 5 and not g_expr:
            st.error("g(x) is required for Fixed Point Iteration.")
            st.stop()

        iterations = []
        iter_count = 0
        error = float('inf')

        if method_index == 1:  # Bisection
            if f(a) * f(b) >= 0:
                st.warning("f(a) and f(b) should have opposite signs for guaranteed convergence.")
            prev_c = None
            while error > tol and iter_count < max_iter:
                c = (a + b) / 2
                fc = f(c)
                if prev_c is not None:
                    error = abs(c - prev_c)
                else:
                    error = abs(b - a)
                iterations.append({"Iteration": iter_count + 1, "Approximation": c, "f(Approx)": fc, "Error": error})
                if f(a) * fc < 0:
                    b = c
                elif f(b) * fc < 0:
                    a = c
                else:
                    break
                prev_c = c
                iter_count += 1
            root = c if 'c' in locals() else None

        elif method_index == 2:  # Regula Falsi
            if f(a) * f(b) >= 0:
                st.warning("f(a) and f(b) should have opposite signs for guaranteed convergence.")
            prev_c = None
            while error > tol and iter_count < max_iter:
                fa = f(a)
                fb = f(b)
                c = (a * fb - b * fa) / (fb - fa)
                fc = f(c)
                if prev_c is not None:
                    error = abs(c - prev_c)
                else:
                    error = abs(b - a)
                iterations.append({"Iteration": iter_count + 1, "Approximation": c, "f(Approx)": fc, "Error": error})
                if f(a) * fc < 0:
                    b = c
                elif f(b) * fc < 0:
                    a = c
                else:
                    break
                prev_c = c
                iter_count += 1
            root = c if 'c' in locals() else None

        elif method_index == 3:  # Secant
            x_prev = x0
            x_curr = x1
            while error > tol and iter_count < max_iter:
                f_prev = f(x_prev)
                f_curr = f(x_curr)
                if f_curr - f_prev == 0:
                    st.error("Division by zero encountered.")
                    break
                x_next = x_curr - f_curr * (x_curr - x_prev) / (f_curr - f_prev)
                error = abs(x_next - x_curr)
                iterations.append({"Iteration": iter_count + 1, "Approximation": x_next, "f(Approx)": f(x_next), "Error": error})
                x_prev = x_curr
                x_curr = x_next
                iter_count += 1
            root = x_curr if 'x_curr' in locals() else None

        elif method_index == 4:  # Newton-Raphson
            x = x0
            while error > tol and iter_count < max_iter:
                fx = f(x)
                dfx = df(x)
                if dfx == 0:
                    st.error("Derivative is zero.")
                    break
                x_new = x - fx / dfx
                error = abs(x_new - x)
                iterations.append({"Iteration": iter_count + 1, "Approximation": x_new, "f(Approx)": f(x_new), "Error": error})
                x = x_new
                iter_count += 1
            root = x if 'x' in locals() else None

        elif method_index == 5:  # Fixed Point Iteration
            x = x0
            while error > tol and iter_count < max_iter:
                x_new = g(x)
                error = abs(x_new - x)
                iterations.append({"Iteration": iter_count + 1, "Approximation": x_new, "f(Approx)": f(x_new), "Error": error})
                x = x_new
                iter_count += 1
            root = x if 'x' in locals() else None

        elif method_index == 6:  # Modified Secant
            x = x0
            while error > tol and iter_count < max_iter:
                fx = f(x)
                f_delta = f(x + delta)
                if f_delta - fx == 0:
                    st.error("Division by zero encountered.")
                    break
                x_new = x - delta * fx / (f_delta - fx)
                error = abs(x_new - x)
                iterations.append({"Iteration": iter_count + 1, "Approximation": x_new, "f(Approx)": f(x_new), "Error": error})
                x = x_new
                iter_count += 1
            root = x if 'x' in locals() else None

        if iterations:
            df = pd.DataFrame(iterations)
            st.subheader("Iteration Details")
            st.dataframe(df)
        
        if root is not None:
            st.subheader("Final Result")
            st.write(f"Estimated root: {root:.6f}")
            st.write(f"Final error: {error:.6f}")
            st.write(f"Number of iterations: {iter_count}")
        else:
            st.error("Computation did not start due to invalid inputs.")