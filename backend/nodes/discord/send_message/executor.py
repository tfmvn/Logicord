def execute(context):
    values = context.current_node["values"]

    channel = "2387482937498234" #channel id
    content = values["content"]

    if channel is None:
        print(content)  # temporary fallback
    else:
        # later:
        # await channel.send(content)
        pass

    return {"execution" : "done", "outputs" : {}}
