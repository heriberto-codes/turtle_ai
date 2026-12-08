---
name: turtle-repo-map
description: Use this when creating or updating repo_map.md to provide a high-level navigation map of the repository, including key directories, modules, entry points, and protected paths. Typically used when onboarding, analyzing a new codebase, or when repository structure has changed. Do not use for planning, implementation, debugging, or testing.
---

## When to use
Use when creating or refreshing a high-level navigation map of the repository.

## Inputs required
- repository directory structure
- major folders and modules
- protected paths
- important entry points
- documentation locations

## Required context

Load `architecture.md` and `repo_map.md` under [foundation context reuse](../../../docs/system/rules.md#foundation-context-reuse) on every invocation: check repository/file fingerprints, reuse only matching available context, otherwise read fresh. This qualifies later foundation-read instructions too; preserve the missing-file rules below and all other input/gate freshness requirements.

- `AGENTS.md` (or legacy `agents.md` only when `AGENTS.md` is absent)
- `architecture.md`

`AGENTS.md` and `architecture.md` are required. If either is missing, stop and route to `turtle-agents` or `turtle-architecture` before creating the repository map.

## Output expected
- `repo_map.md`
- top-level repo navigation
- key module locations
- protected paths
- important file/folder references

## Before writing
- check if repo_map.md exists in the project root
- if it exists, obtain its contents under the foundation context rule above and preserve its structure while extending it incrementally
- prefer editing existing sections over creating new ones; avoid duplication
- if it does not exist, create it

## Rules
- base the map on the actual repository structure
- do NOT invent folders, modules, or files that do not exist
- prioritize clarity and high-level navigation over detail
- keep descriptions concise and scannable
- if documentation conflicts with code, treat code as source of truth

## Concise generation and refresh

- Focus on actual paths, module responsibilities, entry points, generated-artifact locations, and protected paths. Distinguish existing source from conditional workflow outputs or planned components.
- Use the section list below only where relevant; do not invent client/server/data folders or list generic protected paths as existing project directories.
- Link to authoritative procedures and the architecture blueprint instead of repeating workflow steps or architectural explanations. Keep necessary navigation and protection constraints local when no authoritative reference exists.
- On refresh, preserve valid project-specific facts, useful structure, and inbound anchors; consolidate duplicate descriptions and update only affected navigation.
- Read linked detail only when relevant to the task. Links add no blanket reading requirement; preserve the required-context contract and bootstrap behavior above.
- Keep the map concise for the project's needs; Turtle's source-repository character target is not a universal adopting-project cap.

## Repository Navigation Map

## Top-Level
- list relevant directories and key files

## Client
- list relevant directories and key files

## Server (API)
- list relevant directories and key files

## Data
- list relevant directories and key files

## Build Output
- list relevant directories and key files

## Documentation
- list relevant directories and key files

## Protected Paths (Do Not Modify)
- node_modules/
- build/
- dist/
- migrations/ (unless explicitly requested)
- .env files

## Notes
- highlight important entry points (e.g., main server file, app entry, config)
- call out any unusual or non-standard structure if present
