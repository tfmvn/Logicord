def execute(context):
    variable_name = context.current_node["values"]["variableName"]

    fetched_value = context.variables.get(variable_name)

    return {"execution": "done", "outputs": {"value": fetched_value}}
