import random

def execute(context):
    values = context.current_node["values"]
    min_val = values.get("min", 0.0)
    max_val = values.get("max", 1.0)
    return {"execution": "done", "outputs": {"result": random.uniform(min_val, max_val)}}
