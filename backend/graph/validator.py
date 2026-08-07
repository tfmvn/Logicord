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

    def validate_project(self, template, project, path=""):
        for field in template:
            current_path = f"{path}.{field}" if path else field

            if field in project:
                if type(template[field]) == type(project[field]):
                    if isinstance(template[field], dict) and isinstance(
                        project[field], dict
                    ):
                        self.validate_project(
                            template[field], project[field], current_path
                        )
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

    def validate_connections(self, project):
        nodes = project["graph"]["nodes"]
        node_ids = [node["id"] for node in nodes]

        for i, conn in enumerate(project["graph"]["connections"]):
            source_valid = conn["source"]["nodeId"] in node_ids
            target_valid = conn["target"]["nodeId"] in node_ids

            source_node_id = conn["source"]["nodeId"]
            source_port_id = conn["source"]["portId"]

            target_node_id = conn["target"]["nodeId"]
            target_port_id = conn["target"]["portId"]

            def validate_port(_node_id, _port_id, endpoint):
                for node in nodes:
                    if node["id"] == _node_id:
                        node_definition = self.registry.get(node["definitionId"])
                        if node_definition is not None:
                            ports = node_definition["ports"]
                            port_ids = [port["id"] for port in ports]
                            if _port_id not in port_ids:
                                error = {
                                    "type": "unknown_port",
                                    "message": f"Connection references a {endpoint} port that does not exist.",
                                    "expected": "Existing port ID",
                                    "received": _port_id,
                                }
                                self.errors[
                                    f"graph.connections[{i}].{endpoint}.portId"
                                ] = error
                        break

            if not source_valid:
                error = {
                    "type": "unknown_node",
                    "message": f"Connection references a source node that does not exist.",
                    "expected": "Existing node Id.",
                    "received": conn["source"]["nodeId"],
                }
                self.errors[f"graph.connections[{i}].source.nodeId"] = error
            else:
                validate_port(source_node_id, source_port_id, "source")

            if not target_valid:
                error = {
                    "type": "unknown_node",
                    "message": f"Connection references a target node that does not exist.",
                    "expected": "Existing node Id.",
                    "received": conn["target"]["nodeId"],
                }
                self.errors[f"graph.connections[{i}].target.nodeId"] = error
            else:
                validate_port(target_node_id, target_port_id, "target")

    def validate_entry_points(self, project):
        graph_metadata = project.get("graph", {}).get("metadata", {})
        entry_points = graph_metadata.get("entryPoints", [])
        nodes = project.get("graph", {}).get("nodes", [])

        if not entry_points:
            self.errors["graph.metadata.entryPoints"] = {
                "type": "empty_entry_points",
                "message": "Graph must contain at least one entry point to start execution.",
            }
            return

        seen = set()
        for i, ep in enumerate(entry_points):
            if ep in seen:
                self.errors[f"graph.metadata.entryPoints[{i}]"] = {
                    "type": "duplicate_entry_point",
                    "message": f"Duplicate entry point found: {ep}",
                    "received": ep,
                }
            seen.add(ep)

        node_map = {node["id"]: node for node in nodes}

        for i, ep_id in enumerate(entry_points):
            if ep_id not in node_map:
                self.errors[f"graph.metadata.entryPoints[{i}]"] = {
                    "type": "unknown_node",
                    "message": "Entry point references a node that does not exist.",
                    "expected": "Existing node Id.",
                    "received": ep_id,
                }
                continue

            node = node_map[ep_id]
            definition_id = node.get("definitionId")
            definition = self.registry.get(definition_id)

            if not definition:
                continue

            has_exec_in = any(
                port.get("kind") == "execution" and port.get("direction") == "input"
                for port in definition.get("ports", [])
            )

            if has_exec_in:
                self.errors[f"graph.metadata.entryPoints[{i}]"] = {
                    "type": "invalid_entry_point",
                    "message": f"Node '{ep_id}' ({definition_id}) cannot be an entry point because it requires an execution input.",
                    "expected": "Node without execution input",
                    "received": "Node with execution input",
                }

    def validate_duplicate_ids(self, project):
        graph = project.get("graph", {})

        def check_duplicates(items, entity_name, path_prefix):
            seen = set()
            for i, item in enumerate(items):
                item_id = item.get("id")

                if item_id is None:
                    continue

                if item_id in seen:
                    self.errors[f"{path_prefix}[{i}].id"] = {
                        "type": "duplicate_id",
                        "message": f"Duplicate {entity_name} ID.",
                        "expected": f"Unique {entity_name} ID",
                        "received": item_id,
                    }
                else:
                    seen.add(item_id)

        check_duplicates(graph.get("nodes", []), "node", "graph.nodes")
        check_duplicates(
            graph.get("connections", []), "connection", "graph.connections"
        )
        check_duplicates(graph.get("comments", []), "comment", "graph.comments")
        check_duplicates(graph.get("groups", []), "group", "graph.groups")

    def validate(self, project):
        self.errors = {}

        self.validate_project(self.project_template, project, "")

        if self.errors:
            return self.errors

        self.validate_node_definitions(project)

        if self.errors:
            return self.errors

        self.validate_connections(project)

        if self.errors:
            return self.errors

        self.validate_entry_points(project)

        if self.errors:
            return self.errors

        self.validate_duplicate_ids(project)
        
        if self.errors:
            return self.errors

        return project


# data = {
#     "$schema": "https://logicord.tfm4n.me/schemas/project.json",
#     "metadata": {
#         "name": "PingBot",
#         "version": "1.0.0",
#         "description": "A simple bot that responds with 'Pong!' when a user sends 'ping'.",
#         "author": {"name": "Logicord Team"},
#         "license": "MIT",
#         "tags": ["utility", "beginner"],
#         "created": "2024-01-15T10:00:00Z",
#         "updated": "2024-01-20T14:30:00Z",
#     },
#     "variables": [
#         {
#             "name": "pongCount",
#             "type": "Integer",
#             "value": 0,
#             "description": "Total number of pong responses sent.",
#             "scope": "global",
#         }
#     ],
#     "settings": {
#         "autosave": True,
#         "grid": {"enabled": True, "snap": True},
#         "theme": "dark",
#     },
#     "runtime": {
#         "plugins": ["plugins/discord.plugin.json"],
#         "registry": "registry.json",
#     },
#     "graph": {
#         "nodes": [
#             {
#                 "id": "n-1",
#                 "definitionId": "discord:message_create",
#                 "position": {"x": 100, "y": 100},
#                 "values": {"prefix": "!"},
#             },
#             {
#                 "id": "n-2",
#                 "definitionId": "logic:branch",
#                 "position": {"x": 400, "y": 100},
#             },
#             {
#                 "id": "n-3",
#                 "definitionId": "discord:send_message",
#                 "position": {"x": 700, "y": 50},
#                 "values": {"content": "Pong! 🏓"},
#             },
#             {
#                 "id": "n-4",
#                 "definitionId": "logic:set_variable",
#                 "position": {"x": 700, "y": 250},
#                 "values": {
#                     "variableName": "pongCount",
#                     "operation": "increment",
#                     "amount": 1,
#                 },
#             },
#         ],
#         "connections": [
#             {
#                 "id": "c-1",
#                 "source": {"nodeId": "n-12", "portId": "on_message"},
#                 "target": {"nodeId": "n-2", "portId": "execute"},
#             },
#             {
#                 "id": "c-2",
#                 "source": {"nodeId": "n-2", "portId": "true"},
#                 "target": {"nodeId": "n-3", "portId": "execute"},
#             },
#             {
#                 "id": "c-3",
#                 "source": {"nodeId": "n-3", "portId": "done"},
#                 "target": {"nodeId": "n-99", "portId": "execute"},
#             },
#         ],
#         "comments": [
#             {
#                 "id": "comment-1",
#                 "text": "This bot listens for messages starting with '!ping' and responds with 'Pong!'",
#                 "position": {"x": 100, "y": 300},
#                 "width": 300,
#                 "height": 60,
#             }
#         ],
#         "groups": [
#             {
#                 "id": "group-1",
#                 "title": "Ping Handler",
#                 "nodeIds": ["n-2", "n-3", "n-4"],
#                 "position": {"x": 400, "y": 50},
#                 "width": 500,
#                 "height": 300,
#                 "color": "#4a90d9",
#             }
#         ],
#         "viewport": {"x": 250, "y": 200, "zoom": 1.2},
#         "metadata": {
#             "description": "Simple ping/pong Discord bot example.",
#             "entryPoints": ["n-1"],
#         },
#     },
# }

# reg = Registry()
# reg.load()
# valitaor = GraphValidator(reg)
# valitaor.validate_connections(data)
# print(valitaor.errors)
