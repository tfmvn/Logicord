# Logicord Specification

Complete data specification for the Logicord visual programming runtime for Discord bots.

## Overview

This directory contains the JSON Schema definitions and documentation for the Logicord project format. Every file defines a schema used by the editor, runtime, plugin system, and documentation generator.

## Schema Files

| File | Description |
|------|-------------|
| `project.schema.json` | Top-level `.lgc` project file schema |
| `graph.schema.json` | Visual graph definition (nodes, connections, UI state) |
| `node-definition.schema.json` | Immutable node template schema |
| `node-instance.schema.json` | Runtime instance of a node within a graph |
| `connection.schema.json` | Edge between two ports |
| `port.schema.json` | Execution and data port definitions |
| `property.schema.json` | Field/property schema with all supported input types |
| `type-system.json` | Internal type system definition |
| `runtime-context.json` | Execution context available during runtime |
| `runtime.schema.json` | Runtime state persistence (`runtime.json`) |
| `plugin.schema.json` | Plugin manifest schema |
| `registry.schema.json` | Node definition discovery registry |
| `theme.schema.json` | Editor theme schema |
| `settings.schema.json` | User/editor settings |
| `template.schema.json` | Project template schema |

## Design Principles

- Offline-first: All schemas work without network access
- Extensible: Support custom types, plugins, and node definitions
- Shared: Same definitions used by editor, runtime, docs, and plugins
- Simple: Avoid unnecessary abstractions
- Documented: Every field has a description and examples

## JSON Schema Standard

All schemas use JSON Schema Draft 2020-12.