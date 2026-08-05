from pathlib import Path
import json

class GraphLoader:
    def __init__(self):
        self.graph = None

    def load(self, project_path):
        with open(project_path, "r") as project_file:
            data = json.load(project_file)

            self.graph = data
            return data

graph = GraphLoader()

print(graph.load(Path(Path.cwd() / "examples" / "ping-bot.lgc")))