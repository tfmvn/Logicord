# Data Model

Logicord uses JSON Schema files (`.json`) for all data formats. Every file follows consistent patterns:

- `$schema` is always `https://json-schema.org/draft/2020-12/schema`
- Each schema file has a unique `$id` under `https://logicord.tfm4n.me/schemas/`
- Every object has a `title` and `description`
- All fields have descriptions
- UI concerns are isolated in `metadata` objects
- No schema contains runtime implementation references

## File Inventory

```text
spec/
├── project.schema.json          — Project file (.lgc) format
├── graph.schema.json            — Graph (nodes, connections, viewport)
├── node-definition.schema.json  — Immutable node template (pure data)
├── node-instance.schema.json    — Concrete node on canvas
├── connection.schema.json       — Edge between ports
├── port.schema.json             — Port definitions (execution/data)
├── property.schema.json         — Field/property schema (14 types)
├── type-system.json             — Built-in + custom types
├── runtime-context.json         — Reference doc for runtime context
├── runtime.schema.json          — Runtime state persistence
├── plugin.schema.json           — Plugin manifest format
├── registry.schema.json         — Node discovery index
├── theme.schema.json            — Editor theme format
├── settings.schema.json         — User preferences
└── template.schema.json         — Starter project format
```

## Key Relationships

### Project → Graph → Nodes

A `.lgc` project contains a `graph` with `nodes` (instances) and `connections`. Each node instance references a `definitionId` that resolves to a `NodeDefinition` via the registry.

### Plugin → NodeDefinition

Plugins contribute node definitions via `plugin.json`. Definitions are **pure data** — no Python references, no handler paths. The runtime maps `definitionId` → Python executor internally.

### Schema Consumers

| Schema | Consumers |
|--------|-----------|
| project | Editor, Runtime |
| graph | Editor, Runtime |
| node-definition | Editor, Registry, Docs |
| node-instance | Editor, Runtime |
| connection | Editor, Runtime |
| port | Editor, Runtime, Docs |
| property | Editor, Runtime, Docs |
| type-system | Runtime, Registry, Docs |
| runtime-context | Runtime, Docs |
| runtime | Runtime only |
| plugin | Plugin Loader, Registry |
| registry | Editor, Runtime, Docs |
| theme | Editor |
| settings | Editor |
| template | Editor |

## Design Rules Enforced

1. **Node Definitions are PURE DATA** — no `handler`, `main`, or runtime references
2. **All UI info in metadata** — `title`, `category`, `icon`, `color`, `tags` live in `metadata`
3. **Runtime knows nothing about UI** — `runtime.json` only persists execution state, no UI fields
4. **Every field has an owner** — if no consumer exists, it should not exist
