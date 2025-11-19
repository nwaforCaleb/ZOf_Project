import math
import sys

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

def get_float_input(prompt, default=None):
    while True:
        try:
            value = input(prompt)
            if default is not None and value == "":
                return default
            return float(value)
        except ValueError:
            print("Invalid input. Please enter a number.")

def main():
    print("Welcome to Root-Finding CLI Application")
    print("Available methods:")
    print("1. Bisection Method")
    print("2. Regula Falsi (False Position) Method")
    print("3. Secant Method")
    print("4. Newton–Raphson Method")
    print("5. Fixed Point Iteration Method")
    print("6. Modified Secant Method")
    
    while True:
        try:
            method = int(input("Choose a method (1-6): "))
            if 1 <= method <= 6:
                break
            else:
                print("Invalid choice. Please select between 1 and 6.")
        except ValueError:
            print("Invalid input. Please enter a number between 1 and 6.")
    
    f_expr = input("Enter the function f(x) as a Python expression (e.g., 'x**2 - 2'): ").strip()
    if not f_expr:
        print("Function expression is required.")
        sys.exit(1)
    
    def f(x):
        return safe_eval(f_expr, x)
    
    if method == 4:  # Newton needs derivative
        def df(x):
            eps = 1e-8
            return (f(x + eps) - f(x - eps)) / (2 * eps)
    
    if method == 5:  # Fixed Point needs g(x)
        g_expr = input("Enter the function g(x) for fixed point iteration (e.g., 'math.sqrt(2 + x)'): ").strip()
        if not g_expr:
            print("g(x) expression is required for Fixed Point Iteration.")
            sys.exit(1)
        
        def g(x):
            return safe_eval(g_expr, x)
    
    # Get method-specific initial values
    if method in [1, 2]:  # Bisection, Regula Falsi
        a = get_float_input("Enter initial lower bound a: ")
        b = get_float_input("Enter initial upper bound b: ")
    elif method in [3]:  # Secant
        x0 = get_float_input("Enter initial guess x0: ")
        x1 = get_float_input("Enter initial guess x1: ")
    elif method in [4, 5]:  # Newton, Fixed Point
        x0 = get_float_input("Enter initial guess x0: ")
    elif method == 6:  # Modified Secant
        x0 = get_float_input("Enter initial guess x0: ")
        delta = get_float_input("Enter small perturbation delta (e.g., 0.01): ")
    
    max_iter = int(get_float_input("Enter maximum number of iterations (default 100): ", default=100))
    tol = get_float_input("Enter tolerance (default 1e-6): ", default=1e-6)
    
    print("\nStarting iteration...")
    print("Iteration | Approximation | f(Approx) | Error")
    print("-" * 50)
    
    iter_count = 0
    error = float('inf')
    
    if method == 1:  # Bisection
        if f(a) * f(b) >= 0:
            print("Warning: f(a) and f(b) should have opposite signs.")
        prev_c = None
        while error > tol and iter_count < max_iter:
            c = (a + b) / 2
            fc = f(c)
            if prev_c is not None:
                error = abs(c - prev_c)
            else:
                error = abs(b - a)
            print(f"{iter_count+1:9d} | {c:13.6f} | {fc:9.6f} | {error:9.6f}")
            if f(a) * fc < 0:
                b = c
            elif f(b) * fc < 0:
                a = c
            else:
                break  # exact root
            prev_c = c
            iter_count += 1
        root = c
        final_error = error
    
    elif method == 2:  # Regula Falsi
        if f(a) * f(b) >= 0:
            print("Warning: f(a) and f(b) should have opposite signs.")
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
            print(f"{iter_count+1:9d} | {c:13.6f} | {fc:9.6f} | {error:9.6f}")
            if f(a) * fc < 0:
                b = c
            elif f(b) * fc < 0:
                a = c
            else:
                break  # exact root
            prev_c = c
            iter_count += 1
        root = c
        final_error = error
    
    elif method == 3:  # Secant
        x_prev = x0
        x_curr = x1
        while error > tol and iter_count < max_iter:
            f_prev = f(x_prev)
            f_curr = f(x_curr)
            if f_curr - f_prev == 0:
                print("Division by zero encountered.")
                break
            x_next = x_curr - f_curr * (x_curr - x_prev) / (f_curr - f_prev)
            error = abs(x_next - x_curr)
            print(f"{iter_count+1:9d} | {x_next:13.6f} | {f(x_next):9.6f} | {error:9.6f}")
            x_prev = x_curr
            x_curr = x_next
            iter_count += 1
        root = x_curr
        final_error = error
    
    elif method == 4:  # Newton-Raphson
        x = x0
        while error > tol and iter_count < max_iter:
            fx = f(x)
            dfx = df(x)
            if dfx == 0:
                print("Derivative is zero.")
                break
            x_new = x - fx / dfx
            error = abs(x_new - x)
            print(f"{iter_count+1:9d} | {x_new:13.6f} | {f(x_new):9.6f} | {error:9.6f}")
            x = x_new
            iter_count += 1
        root = x
        final_error = error
    
    elif method == 5:  # Fixed Point Iteration
        x = x0
        while error > tol and iter_count < max_iter:
            x_new = g(x)
            error = abs(x_new - x)
            print(f"{iter_count+1:9d} | {x_new:13.6f} | {f(x_new):9.6f} | {error:9.6f}")
            x = x_new
            iter_count += 1
        root = x
        final_error = error
    
    elif method == 6:  # Modified Secant
        x = x0
        while error > tol and iter_count < max_iter:
            fx = f(x)
            f_delta = f(x + delta)
            if f_delta - fx == 0:
                print("Division by zero encountered.")
                break
            x_new = x - delta * fx / (f_delta - fx)
            error = abs(x_new - x)
            print(f"{iter_count+1:9d} | {x_new:13.6f} | {f(x_new):9.6f} | {error:9.6f}")
            x = x_new
            iter_count += 1
        root = x
        final_error = error
    
    print("-" * 50)
    print(f"Final estimated root: {root:.6f}")
    print(f"Final error: {final_error:.6f}")
    print(f"Number of iterations executed: {iter_count}")

if __name__ == "__main__":
    main()