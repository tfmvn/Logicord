from backend.engine.context import Context
from backend.registry.registry import Registry
import importlib.util


class Executor:
    def __init__(self, registry):
        self.registry = registry
        pass

    def execute_node(self, context):
        definition = self.registry.get(context.current_node["definitionId"])
        if definition is not None:
            executor_path = definition["node_path"] / "executor.py"
            spec = importlib.util.spec_from_file_location(
                definition["id"],
                executor_path,
            )
            if spec is None or spec.loader is None:
                raise RuntimeError(f"Failed to load executor: {executor_path}")
            node_executor = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(node_executor)
            return node_executor.execute(context)

    def route_outputs(self, context, outputs, connections):
        for output_port, output_value in outputs.items():
            for conn in connections:
                if (
                    conn["source"]["nodeId"] == context.current_node["id"]
                    and conn["source"]["portId"] == output_port
                ):
                    target_port = conn["target"]["portId"]
                    context.data[target_port] = output_value

    def execute(self, project):
        context = Context(project)
        nodes = project["graph"]["nodes"]
        entry_points = project["graph"]["metadata"]["entryPoints"]
        connections = project["graph"]["connections"]

        for entry_point in entry_points:
            for node in nodes:
                if entry_point == node["id"]:
                    context.current_node = node
                    result = self.execute_node(context)
                    next_port = result["execution"]
                    outputs = result["outputs"]
                    self.route_outputs(context, outputs, connections)

        found_next = True
        while found_next:
            found_next = False
            for conn in connections:
                if conn["source"]["nodeId"] != context.current_node["id"]:
                    continue

                if conn["source"]["portId"] != next_port:
                    continue

                for next_node in nodes:
                    if conn["target"]["nodeId"] == next_node["id"]:
                        context.current_node = next_node
                        result = self.execute_node(context)

                        next_port = result["execution"]
                        outputs = result["outputs"]

                        self.route_outputs(context, outputs, connections)

                        found_next = True
                        break

            if not found_next:
                break


data = {
    "$schema": "https://logicord.tfm4n.me/schemas/project.json",
    "metadata": {
        "name": "PingBot",
        "version": "1.0.0",
        "description": "A simple bot that responds with 'Pong!' when a user sends '!ping'.",
        "author": {"name": "Logicord Team"},
        "license": "MIT",
        "tags": ["utility", "beginner"],
        "created": "2024-01-15T10:00:00Z",
        "updated": "2024-01-20T14:30:00Z",
    },
    "variables": [
        {
            "name": "pongCount",
            "type": "Integer",
            "value": 0,
            "description": "Total number of pong responses sent.",
            "scope": "global",
        }
    ],
    "settings": {
        "autosave": True,
        "grid": {"enabled": True, "snap": True},
        "theme": "dark",
    },
    "runtime": {
        "plugins": ["plugins/discord.plugin.json"],
        "registry": "registry.json",
    },
    "graph": {
        "nodes": [
            {"id": "n-1", "definitionId": "discord:message_create", "values": {}},
            {
                "id": "n-2",
                "definitionId": "logic:get_variable",
                "values": {"variableName": "pongCount"},
            },
            {"id": "n-3", "definitionId": "logic:print", "values": {}},
        ],
        "connections": [
            {
                "id": "c-1",
                "source": {"nodeId": "n-1", "portId": "on_message"},
                "target": {"nodeId": "n-2", "portId": "execute"},
            },
            {
                "id": "c-2",
                "source": {"nodeId": "n-2", "portId": "done"},
                "target": {"nodeId": "n-3", "portId": "execute"},
            },
            {
                "id": "c-3",
                "source": {"nodeId": "n-2", "portId": "value"},
                "target": {"nodeId": "n-3", "portId": "value"},
            },
        ],
        "comments": [
            {
                "id": "comment-1",
                "text": "Respond with Pong! when the message content equals 'ping'.",
                "position": {"x": 100, "y": 300},
                "width": 300,
                "height": 60,
            }
        ],
        "groups": [
            {
                "id": "group-1",
                "title": "Ping Handler",
                "nodeIds": ["n-2", "n-3", "n-4"],
                "position": {"x": 400, "y": 50},
                "width": 500,
                "height": 300,
                "color": "#4a90d9",
            }
        ],
        "viewport": {"x": 250, "y": 200, "zoom": 1.2},
        "metadata": {
            "description": "Simple ping/pong Discord bot example.",
            "entryPoints": ["n-1"],
        },
    },
}

reg = Registry()
reg.load()
exe = Executor(reg)

exe.execute(data)
