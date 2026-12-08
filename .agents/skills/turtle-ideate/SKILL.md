---
name: turtle-ideate
description: Use this when generating grounded feature ideas and improvements based on the current repository. Typically used at the start of the discovery phase or when identifying gaps in UX, architecture, testing, or developer experience. Do not use for planning, implementation, debugging, or backlog structuring.
---

## Required context

Load `architecture.md` and `repo_map.md` under [foundation context reuse](../../../docs/system/rules.md#foundation-context-reuse) on every invocation: check repository/file fingerprints, reuse only matching available context, otherwise read fresh. This qualifies later foundation-read instructions too; preserve the missing-file rules below and all other input/gate freshness requirements.

- `AGENTS.md` (or legacy `agents.md` only when `AGENTS.md` is absent)
- architecture.md
- repo_map.md

## When to use
Use when you want grounded feature ideas or improvements based on the current repository.

## Inputs required
- repository structure
- architecture.md
- current product behavior
- obvious gaps in UX, architecture, tests, or DX

## Output expected
- concise idea list
- grouped into:
  - Features
  - Architecture Improvements
  - Client Improvements

## Before writing
- read repository structure and key modules
- if an existing ideation document exists, preserve its structure while extending it incrementally
- prefer refining or merging ideas over creating duplicates

## Rules
- this phase is for ideation only; do NOT plan implementation details
- do NOT invent features that are not supported by the current system
- avoid duplication; merge with similar existing ideas
- keep ideas concise, practical, and scoped to the current repo
- prefer small, high-leverage improvements over large rewrites
- treat code as source of truth over assumptions

Based on the repository architecture, existing code patterns, and observable product behavior, suggest grounded improvements or missing features.

## Prioritization
Prioritize:
- small, high-leverage features
- architecture improvements that reduce risk or complexity
- UX improvements grounded in existing product behavior
- missing tests, validation, or developer experience improvements

## Avoid
Avoid:
- speculative ideas not supported by the repo
- large rewrites
- new frameworks
- features that do not fit the current system

## Output

### Features
- [concise idea]

### Architecture Improvements
- [concise idea]

### Client Improvements
- [concise idea]

## Notes
- prioritize highest-impact ideas first within each section
- call out assumptions explicitly if repository context is incomplete
- ensure all ideas are traceable to observed gaps or patterns in the codebase
