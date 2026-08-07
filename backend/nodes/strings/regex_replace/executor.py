import re

def execute(context):
    value = str(context.data.get("value", ""))
    values = context.current_node["values"]
    pattern = values.get("pattern", "")
    replacement = values.get("replacement", "")
    return {"execution": "done", "outputs": {"result": re.sub(pattern, replacement, value)}}
