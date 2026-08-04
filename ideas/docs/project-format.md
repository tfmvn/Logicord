# Project Format (.lgc)

## File Extension

Logicord projects are saved as `.lgc` files. Internally, they are JSON documents following the `project.schema.json` schema.

## Structure

```text
project.lgc
├── $schema          — Schema reference URL
├── metadata         — Project info (name, version, author, etc.)
├── graph            — Visual graph (nodes, connections, comments, groups, viewport)
├── variables        — Global/session variables with initial values
├── settings         — Project-specific editor settings
├── runtime          — Plugin references and environment
```

## Metadata

```json
{
  "metadata": {
    "name": "PingBot",
    "version": "1.0.0",
    "description": "Responds with pong when mentioned",
    "author": { "name": "Alice Example" },
    "license": "MIT",
    "tags": ["utility", "beginner"],
    "created": "2024-01-15T10:00:00Z",
    "updated": "2024-01-20T14:30:00Z"
  }
}
```

### Required Fields

| Field         | Type   | Description                          |
|---------------|--------|--------------------------------------|
| `name`        | String | Project name                         |
| `version`     | String | Semantic version                     |
| `description` | String | Short description                    |
| `author`      | Object | Author with `name` (required)        |
| `created`     | Date   | ISO 8601 creation timestamp          |
| `updated`     | Date   | ISO 8601 last-modified timestamp     |

### Optional Fields

| Field    | Type   | Description                          |
|----------|--------|--------------------------------------|
| `license`| String | SPDX license identifier              |
| `tags`   | Array  | Keywords for search/categorization   |

## Graph

The `graph` object contains:

| Field         | Type         | Description                        |
|---------------|--------------|------------------------------------|
| `nodes`       | Array        | Node instances on the canvas       |
| `connections` | Array        | Edges between node ports           |
| `comments`    | Array        | Free-floating comment boxes        |
| `groups`      | Array        | Node grouping/framing              |
| `viewport`    | Object       | Camera position and zoom           |
| `metadata`    | Object       | Entry points and description       |

## Variables

Defines project-level variables:

```json
{
  "variables": [
    {
      "name": "prefix",
      "type": "String",
      "value": "!",
      "scope": "global"
    }
  ]
}
```

Supported types: `String`, `Integer`, `Float`, `Boolean`, `Array`, `Object`, and custom plugin types.

## Settings Override

Projects can override user settings:

```json
{
  "settings": {
    "autosave": true,
    "grid": { "enabled": true, "snap": true },
    "theme": "dark"
  }
}
```

## Runtime References

```json
{
  "runtime": {
    "plugins": ["plugins/moderation.plugin.json"],
    "env": { "LOG_LEVEL": "debug" }
  }
}
```

## Examples

See `/examples/` directory for sample projects:

| File              | Description                        |
|-------------------|------------------------------------|
| `ping-bot.lgc`    | Minimal ping/pong bot              |
| `moderation.lgc`  | Moderation suite with commands     |
| `welcome.lgc`     | Welcome bot with embeds and roles  |

## Validation

Projects are validated against `project.schema.json` (JSON Schema Draft 2020-12). Invalid projects are rejected on open/save.
