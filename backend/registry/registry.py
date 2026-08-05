from pathlib import Path
import json


class Registry:
    def __init__(self):
        self.definitions = {}

    def load(self):
        definition_path = Path(f"{Path.cwd()}/backend/nodes")
        definition_files = definition_path.rglob("definition.json")
        for definition_file in definition_files:
            with open(definition_file, "r") as file:
                data = json.load(file)
                self.definitions[data["id"]] = data

    def get(self, node_id):
        if node_id in self.definitions:
            return self.definitions[node_id]
        else:
            return None


reg = Registry()

Registry.load(reg)

# print(reg.definitions)

print(reg.get("discord:send_message"))
