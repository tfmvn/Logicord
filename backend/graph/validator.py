from backend.registry.registry import Registry


class GraphValidator:
    def __init__(self, registry):
        self.errors = {}
        self.registry = registry
        self.project_template = {
            "metadata": {
                "name": "",
                "version": "",
                "description": "",
                "author": {"name": ""},
            },
            "variables": [],
            "settings": {
                "autosave": True,
                "grid": {"enabled": True, "snap": True},
                "theme": "",
            },
            "graph": {
                "nodes": [],
                "connections": [],
                "viewport": {"x": 0, "y": 0, "zoom": 1.0},
                "metadata": {"entryPoints": []},
                "comments": [],
                "groups": [],
            },
        }

    def search(self, template, project, path=""):
        for field in template:
            current_path = f"{path}.{field}" if path else field

            if field in project:
                if type(template[field]) == type(project[field]):
                    if isinstance(template[field], dict) and isinstance(
                        project[field], dict
                    ):
                        self.search(template[field], project[field], current_path)
                    elif isinstance(template[field], list) and isinstance(
                        project[field], list
                    ):
                        pass
                else:
                    error = {
                        "type": "type_error",
                        "message": f"Expected {type(template[field]).__name__}, got {type(project[field]).__name__}",
                        "expected": type(template[field]).__name__,
                        "received": type(project[field]).__name__,
                    }
                    self.errors[current_path] = error

            else:
                error = {
                    "type": "missing_field",
                    "message": "Missing required field",
                    "expected_type": "str",
                }

                self.errors[current_path] = error

    def validate_node_definitions(self, project):
        graph = project["graph"]
        nodes = graph["nodes"]

        for i, node in enumerate(nodes):
            node_id = node["definitionId"]
            if not self.registry.get(node_id):
                error = {
                    "type": "unknown_node_definition",
                    "message": "Unknown node definition",
                    "definition_id": node_id,
                }
                self.errors[f"graph.nodes[{i}].definitionId"] = error
            else:
                pass

    def validate_connection(self, project):
        nodes = project["graph"]["nodes"]
        connections = project["graph"]["connections"]

        node_ids = [node_id["id"] for node_id in nodes]

        seen = set()
        conn_ids = [
            nid
            for conn in connections
            for nid in (conn["source"]["nodeId"], conn["target"]["nodeId"])
            if not (nid in seen or seen.add(nid))
        ]

        for i, conn_id in enumerate(conn_ids):
            if conn_id not in node_ids:
                error = {
                    "type": "unknown_node",
                    "message": "Connection references an unknown node.",
                    "node_id": conn_id,
                }
                self.errors[f"graph.connections[{i}].source.nodeId"] = error
            else:
                pass

    def validate(self, project):
        self.errors = {}
        self.search(self.project_template, project, "")

        if self.errors:
            return self.errors

        self.validate_node_definitions(project)

        if self.errors:
            return self.errors

        return project


data = {
    "$schema": "https://logicord.tfm4n.me/schemas/project.json",
    "metadata": {
        "name": "PingBot",
        "version": "1.0.0",
        "description": "A simple bot that responds with 'Pong!' when a user sends 'ping'.",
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
            {
                "id": "n-1",
                "definitionId": "discord:message_create",
                "position": {"x": 100, "y": 100},
                "values": {"prefix": "!"},
            },
            {
                "id": "n-2",
                "definitionId": "logic:branch",
                "position": {"x": 400, "y": 100},
            },
            {
                "id": "n-3",
                "definitionId": "discord:send_message",
                "position": {"x": 700, "y": 50},
                "values": {"content": "Pong! 🏓"},
            },
            {
                "id": "n-4",
                "definitionId": "logic:set_variable",
                "position": {"x": 700, "y": 250},
                "values": {
                    "variableName": "pongCount",
                    "operation": "increment",
                    "amount": 1,
                },
            },
        ],
        "connections": [
            {
                "id": "c-1",
                "source": {"nodeId": "n-1", "portId": "on_message"},
                "target": {"nodeId": "n-2", "portId": "execute"},
            },
            {
                "id": "c-2",
                "source": {"nodeId": "n-2", "portId": "true"},
                "target": {"nodeId": "n-3", "portId": "execute"},
            },
            {
                "id": "c-3",
                "source": {"nodeId": "n-3", "portId": "done"},
                "target": {"nodeId": "n-4", "portId": "execute"},
            },
        ],
        "comments": [
            {
                "id": "comment-1",
                "text": "This bot listens for messages starting with '!ping' and responds with 'Pong!'",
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


valitaor = GraphValidator(reg)


print(valitaor.validate_connection(data))


[
    {
        "id": "n-1",
        "definitionId": "discord:message_create",
        "position": {"x": 100, "y": 100},
        "values": {"prefix": "!"},
    },
    {"id": "n-2", "definitionId": "logic:branch", "position": {"x": 400, "y": 100}},
    {
        "id": "n-3",
        "definitionId": "discord:send_message",
        "position": {"x": 700, "y": 50},
        "values": {"content": "Pong! 🏓"},
    },
    {
        "id": "n-4",
        "definitionId": "logic:set_variable",
        "position": {"x": 700, "y": 250},
        "values": {"variableName": "pongCount", "operation": "increment", "amount": 1},
    },
]
[
    {
        "id": "c-1",
        "source": {"nodeId": "n-1", "portId": "on_message"},
        "target": {"nodeId": "n-2", "portId": "execute"},
    },
    {
        "id": "c-2",
        "source": {"nodeId": "n-2", "portId": "true"},
        "target": {"nodeId": "n-3", "portId": "execute"},
    },
    {
        "id": "c-3",
        "source": {"nodeId": "n-3", "portId": "done"},
        "target": {"nodeId": "n-4", "portId": "execute"},
    },
]



# # OUTPUT WRONG PROJ
# {
#     "metadata.name": {
#         "type": "missing_field",
#         "message": "Missing required field",
#         "expected_type": "str",
#     },
#     "metadata.description": {
#         "type": "missing_field",
#         "message": "Missing required field",
#         "expected_type": "str",
#     },
#     "metadata.author.name": {
#         "type": "missing_field",
#         "message": "Missing required field",
#         "expected_type": "str",
#     },
#     "variables": {
#         "type": "type_error",
#         "message": "Expected list, got dict",
#         "expected": "list",
#         "received": "dict",
#     },
#     "settings.grid.snap": {
#         "type": "missing_field",
#         "message": "Missing required field",
#         "expected_type": "str",
#     },
#     "settings.theme": {
#         "type": "missing_field",
#         "message": "Missing required field",
#         "expected_type": "str",
#     },
#     "graph.nodes": {
#         "type": "type_error",
#         "message": "Expected list, got dict",
#         "expected": "list",
#         "received": "dict",
#     },
#     "graph.viewport.y": {
#         "type": "missing_field",
#         "message": "Missing required field",
#         "expected_type": "str",
#     },
#     "graph.metadata.entryPoints": {
#         "type": "missing_field",
#         "message": "Missing required field",
#         "expected_type": "str",
#     },
#     "graph.comments": {
#         "type": "type_error",
#         "message": "Expected list, got dict",
#         "expected": "list",
#         "received": "dict",
#     },
# }


# OUTPUT OF WRONG NODE_ID'S
# {
#     "graph.nodes[0].definitionId": {
#         "type": "unknown_node_definition",
#         "message": "Unknown node definition",
#         "definition_id": "discord:message_create",
#     },
#     "graph.nodes[1].definitionId": {
#         "type": "unknown_node_definition",
#         "message": "Unknown node definition",
#         "definition_id": "logic:branch",
#     },
#     "graph.nodes[2].definitionId": {
#         "type": "unknown_node_definition",
#         "message": "Unknown node definition",
#         "definition_id": "discord:send_message",
#     },
#     "graph.nodes[3].definitionId": {
#         "type": "unknown_node_definition",
#         "message": "Unknown node definition",
#         "definition_id": "logic:set_variable",
#     },
# }
