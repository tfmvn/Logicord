def execute(context):
    content = context.data["content"]
    target = context.current_node["values"]["value"]
    operator = context.current_node["values"]["operator"]

    is_match = False

    if operator == "equals":
        is_match = content == target
    elif operator == "not_equals":
        is_match = content != target
    elif operator == "contains":
        is_match = str(target) in str(content)
    elif operator == "starts_with":
        is_match = str(content).startswith(str(target))
    elif operator == "ends_with":
        is_match = str(content).endswith(str(target))

    elif operator == "greater_than":
        try:
            is_match = float(content) > float(target)
        except ValueError:
            is_match = False 

    elif operator == "less_than":
        try:
            is_match = float(content) < float(target)
        except ValueError:
            is_match = False

    if is_match:
        return {
            "execution": "true",
            "outputs": {},
        }
    else:
        return {
            "execution": "false",
            "outputs": {},
        }
