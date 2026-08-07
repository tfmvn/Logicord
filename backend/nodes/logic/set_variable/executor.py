def execute(context):
    values = context.current_node["values"]
    variable = values["variableName"]
    operation = values["operation"]
    amount = values["amount"]

    if operation == "set":
        context.variables[variable] = amount

    elif operation == "add":
        context.variables[variable] += amount

    elif operation == "subtract":
        context.variables[variable] -= amount

    elif operation == "multiply":
        context.variables[variable] *= amount

    elif operation == "divide":
        context.variables[variable] /= amount

    elif operation == "modulo":
        context.variables[variable] %= amount

    return {"execution" : "done", "outputs" : {}}
