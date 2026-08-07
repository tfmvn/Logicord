def execute(context):
    values = context.current_node["values"]
    value = str(values.get("value", ""))
    if value == str(values.get("case1_value", "")):
        return {"execution": "case1", "outputs": {}}
    elif value == str(values.get("case2_value", "")):
        return {"execution": "case2", "outputs": {}}
    elif value == str(values.get("case3_value", "")):
        return {"execution": "case3", "outputs": {}}
    return {"execution": "default", "outputs": {}}
