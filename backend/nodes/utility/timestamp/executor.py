import time


def execute(context):
    return {"execution": "done", "outputs": {"result": int(time.time())}}
