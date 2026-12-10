
def calculator(a, b, operation):

    if operation == "add":
        return a + b

    elif operation == "subtract":
        return a - b

    elif operation == "multiply":
        return a * b

    elif operation == "divide":
        if b == 0:
            return "Error: Cannot divide by zero"

        return a / b

    else:
        return "Invalid operation"


# Testing our calculator tool

print(calculator(450, 25, "multiply"))
print(calculator(100, 20, "add"))
print(calculator(100, 0, "divide"))
