# Runtime

## Overview

The Logicord runtime is a Python process that loads `.lgc` project files and executes the visual graph directly. It does NOT generate Python source code. Instead, it resolves node definitions by their immutable ID and calls internal executors.

## Runtime Context

When a node executes, the runtime passes a context object containing:

| Field         | Type        | Description                        |
|---------------|-------------|------------------------------------|
| `guild`       | Guild       | The Discord guild (server)         |
| `member`      | Member      | The guild member who triggered     |
| `user`        | User        | The Discord user                   |
| `channel`     | Channel     | The channel where event occurred   |
| `interaction` | Interaction | Discord interaction data           |
| `client`      | Client      | The Discord bot client             |
| `bot`         | User        | The bot's own user info            |
| `variables`   | Dict        | Map of variable names to values    |
| `environment` | Dict        | Environment variables              |
| `cache`       | Cache       | Cache interface for node state     |

## Execution Flow

1. **Load project** — Read `.lgc` file, parse metadata and graph
2. **Resolve definitions** — Use registry to map each `definitionId` to a node definition
3. **Initialize variables** — Set global and session variables from initial values
4. **Find entry points** — Read `graph.metadata.entryPoints` from the graph
5. **Traverse** — Follow execution ports outward, executing each node's handler
6. **Data flow** — Pass typed values through data ports between connected nodes
7. **Persist** — Update `runtime.json` with final state

## Node Resolution

```text
NodeInstance.definitionId
    ↓
    "discord:send_message"
    ↓
Registry looks up definition
    ↓
Runtime resolves "discord:send_message" → Python executor
    ↓
Executor runs with (property_values, context)
```

The runtime maintains an internal **executor registry**:

```text
Node ID              → Executor Callable
core:delay           → delay_executor
discord:send_message → send_message_executor
discord:ban_member   → ban_member_executor
```

Plugins do not register executors directly. Instead, the runtime ships with built-in executors for all core node definitions. Plugin-provided node definitions are matched by ID — if an executor exists in the runtime for that ID, it will be used.

## Persistence

Persistence is managed via two files:

- **Project file (`.lgc`)** — Contains the graph, variables, settings, metadata
- **Runtime state (`runtime.json`)** — Contains mutable runtime state only

### Runtime State Fields

| Field                 | Description                                    |
|-----------------------|------------------------------------------------|
| `variables`           | Persistent global variables (scope = "global") |
| `delayedExecutions`   | One-time delayed tasks (fire-once)             |
| `scheduledExecutions` | Recurring tasks via cron expression            |
| `executionStack`      | In-progress execution stack for crash recovery |
| `nodeState`           | Per-node local caches and storage              |
| `history`             | Recent execution log (bounded)                 |

## Delayed Execution

Stored in `runtime.json` as entries in `delayedExecutions`:

- `scheduledAt` — ISO 8601 timestamp to fire
- `nodeId` — Which node instance to execute
- `input` — Data values to pass
- `context` — Captured Discord context to restore
- `status` — pending / running / completed / cancelled

On restart, the runtime reads all pending delayed executions and re-schedules them.

## Scheduled Execution

Recurring tasks stored in `scheduledExecutions`:

- `cron` — Standard 5-field cron expression
- `nextRun` — Next ISO 8601 timestamp to fire
- `lastRun` — Last execution timestamp
- `active` — Whether the task is enabled

## Crash Recovery

If the runtime crashes mid-execution:

1. `executionStack` captures the current execution path
2. On restart, runtime reads `executionStack`
3. Execution resumes from the last known node/connection
4. Delayed and scheduled tasks are re-registered from the preserved state

## Offline Operation

The runtime is fully offline:

- No network calls except the Discord gateway (bot token)
- All node definitions are local files
- All runtime state is local files
- No cloud services required
