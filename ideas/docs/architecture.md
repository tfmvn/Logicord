# Architecture

## Overview

Logicord is a visual programming runtime for Discord bots. Users create graphs visually, saved as `.lgc` JSON files. The Python runtime loads and executes those graphs directly — no Python source code is generated.

## Components

```text
┌──────────┐     ┌──────────┐     ┌────────────┐
│  Editor  │────▶│  .lgc    │────▶│  Runtime   │
│  (design)│     │ (JSON)   │     │ (Python)   │
└──────────┘     └──────────┘     └────────────┘
                    │                 │
                    ▼                 ▼
               ┌──────────┐     ┌────────────┐
               │ Registry │     │  Discord   │
               │ (nodes)  │     │  API       │
               └──────────┘     └────────────┘

┌──────────┐
│ Plugins  │────▶ contributes to Registry
└──────────┘
```

## Node Definition Lifecycle

1. **Defined** — A plugin or core defines a NodeDefinition (id, version, ports, properties, metadata)
2. **Registered** — The registry indexes the definition
3. **Selected** — User adds a NodeInstance from the palette to the graph
4. **Configured** — User sets property values on the instance
5. **Connected** — User connects ports to form execution/data flow
6. **Executed** — Runtime resolves the definition by ID and calls the executor

## Node Definitions: Pure Data

NodeDefinitions are **never** executed directly. They are pure data describing:

- Structure: ports, properties
- Metadata: title, category, icon, description (for UI)
- Validation: what connections are allowed

The runtime maintains an internal map from node ID → Python executor. Definitions and executors are separate concerns.

## Registry

The registry aggregates node definitions from:

- Core library (`spec/node-definition.schema.json`)
- All installed plugins (`plugin.json` manifests)

The registry provides:

- Node discovery for the editor palette
- Documentation generation metadata
- Type system information

## File Relationships

```text
.lgc (Project)
├── graph
│   ├── nodes[]         — NodeInstances
│   ├── connections[]   — Edges between ports
│   ├── comments[]      — Canvas annotations
│   └── groups[]        — Collapsed node frames
│
├── variables[]         — Initial variable values
├── settings            — Project-specific overrides
│
├── metadata            — Project identity
│
└── runtime
    ├── plugins[]       — Paths to plugin manifests
    └── env             — Environment variables

Plugin Manifest (.plugin.json)
├── nodes[]             — NodeDefinitions (inline or file refs)
├── types[]             — Custom type definitions
├── categories[]        — Palette categories
├── dependencies[]      — Other plugin dependencies
└── icons               — Icon set mapping
```

## Schema Consumers

Every field in every schema has a named consumer:

| Consumer             | Role                                  |
|----------------------|---------------------------------------|
| Editor               | Renders UI from schema data           |
| Runtime              | Executes graph, persists state        |
| Registry             | Aggregates and indexes definitions    |
| Plugin Loader        | Loads and validates plugin manifests  |
| Documentation Gen.   | Generates API docs from definitions   |

## Offline-First

All data formats are local JSON. No cloud services, no network dependency for core functionality. The only network is the Discord gateway connection (using the bot token).

## Design Principles

- **Simplicity** — No unnecessary abstractions
- **Consistency** — All schemas use the same structure and conventions
- **Maintainability** — Clear ownership of every field
- **Extensibility** — Plugins add definitions without core changes
- **Shared usage** — Same schemas used everywhere
