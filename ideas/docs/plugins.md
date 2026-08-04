# Plugins

## Overview

Plugins extend Logicord by providing node definitions, custom types, categories, and icon sets. Plugins are self-contained JSON manifests. The runtime maps node IDs to executors internally — plugins do NOT register executors.

## Plugin Manifest (`plugin.json`)

Every plugin has a `plugin.json` manifest file:

```json
{
  "id": "com.example.moderation",
  "name": "Moderation Tools",
  "version": "1.2.0",
  "author": {
    "name": "Alice",
    "email": "alice@example.com"
  },
  "minimumLogicordVersion": "1.0.0",
  "dependencies": [
    { "id": "discord", "version": ">=1.0.0" }
  ],
  "nodes": [...],
  "types": [...],
  "categories": [...]
}
```

### Key Fields

| Field                    | Required | Description                                      |
|--------------------------|----------|--------------------------------------------------|
| `id`                     | Yes      | Globally unique identifier                       |
| `name`                   | Yes      | Human-readable name                              |
| `version`                | Yes      | Semantic version                                 |
| `author`                 | Yes      | Author object with name                          |
| `minimumLogicordVersion` | No       | Minimum Logicord version required                |
| `dependencies`           | No       | Other plugins this depends on                    |
| `nodes`                  | Yes      | Node definitions (inline or file references)     |
| `types`                  | No       | Custom type definitions                          |
| `categories`             | No       | Palette category definitions                     |
| `icons`                  | No       | Optional icon set                                |

## Node Contributions

Nodes can be defined inline in the manifest or referenced from separate JSON files. Each node is a pure-data `NodeDefinition` following the `node-definition.schema.json` schema.

### Example Inline Node

```json
{
  "nodes": [
    {
      "id": "moderation:warn_user",
      "version": "1.0.0",
      "metadata": {
        "title": "Warn User",
        "category": "Moderation",
        "description": "Warns a user via Discord DM."
      },
      "ports": [...],
      "properties": [...]
    }
  ]
}
```

### Example File Reference

```json
{
  "nodes": [
    { "file": "nodes/warn_user.json" },
    { "file": "nodes/kick_user.json" }
  ]
}
```

## Custom Types

Plugins can define custom internal types that extend built-in types:

```json
{
  "types": [
    {
      "name": "ModerationConfig",
      "description": "Configuration for moderation behavior",
      "extends": "Object"
    }
  ]
}
```

## Category Contributions

Plugins can add new categories to the node palette:

```json
{
  "categories": [
    {
      "id": "moderation",
      "name": "Moderation",
      "icon": "shield"
    }
  ]
}
```

## Registry Discovery

The registry (`registry.json`) is generated/updated when plugins are installed or enabled:

- All node definitions from all enabled plugins are aggregated
- Custom types are indexed
- Categories are cataloged

Plugins do not need to modify core code to contribute nodes — they simply install their manifest and the registry discovers it automatically.

## Runtime Mapping

The runtime maintains an internal executor map:

```text
Node Definition ID       → Python Executor
discord:send_message     → send_message_executor
discord:ban_member       → ban_member_executor
core:delay               → delay_executor
```

Plugins provide **definitions only**. The runtime ships with built-in executors for all known node IDs. If a plugin introduces a new node ID without a corresponding runtime executor, the runtime will skip it (or raise an error at load time).

## Installation

1. Place the plugin directory in `plugins/`
2. Restart the editor or runtime
3. The plugin's nodes appear in the node palette and registry

## Offline-First

All plugin metadata is self-contained. No network requests are required to use plugins or execute graphs.
