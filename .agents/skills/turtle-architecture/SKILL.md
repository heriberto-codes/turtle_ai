---
name: turtle-architecture
description: Use this when creating or updating architecture.md to define the system blueprint, including components, data flow, and architectural constraints. Typically used during initial project setup or when the system structure has changed significantly. Do not use for feature planning, implementation, debugging, or testing.
---

## When to use
Use when creating or refreshing the system blueprint for the repository.

## Inputs required
- current repository structure
- existing `architecture.md` if present
- major app components
- frameworks and services detected in repo
- known integrations and constraints

## Required context

Load `architecture.md` and `repo_map.md` under [foundation context reuse](../../../docs/system/rules.md#foundation-context-reuse) on every invocation: check repository/file fingerprints, reuse only matching available context, otherwise read fresh. This qualifies later foundation-read instructions too; preserve the missing-file rules below and all other input/gate freshness requirements.

- `AGENTS.md` (or legacy `agents.md` only when `AGENTS.md` is absent)
- `repo_map.md` when present

`AGENTS.md` is required. A missing `repo_map.md` does not block initial architecture creation; inspect the repository directly and record uncertain navigation details for `turtle-repo-map` to resolve later.

## Output expected
- `architecture.md`
- concise system blueprint
- project structure
- runtime components
- request/data flow
- architecture principles
- risks, extension points, and open questions

Create or maintain the system architecture blueprint.

This is a living document designed to give agents and engineers a fast, accurate understanding of the codebase so they can safely navigate and modify it.

Before writing:
- check if architecture.md exists in the project root
- if it exists, obtain its contents under the foundation context rule above and preserve its structure while extending it incrementally
- prefer editing existing sections over creating new ones; avoid duplication
- if it does not exist, create it

Rules
- do NOT overwrite existing valid content
- do NOT duplicate sections
- keep content concise and structured
- align with actual repository structure and patterns
- prefer repository facts over guesses
- if something is unclear, state it as an assumption or open question
- only document components that actually exist in the repo
- do NOT invent architecture, services, or components that do not exist
- do NOT assume future or planned features are implemented
- prioritize actual code and repository structure over documentation
- if architecture.md conflicts with code, treat code as source of truth

## Concise generation and refresh

- Focus on components, interactions, data/request flow, ownership, constraints, and dependencies that exist in this project.
- Use the section list below as prompts, not a requirement to emit empty or irrelevant sections. State important absences briefly; do not invent components to fill a template.
- Link to authoritative skills, runbooks, or system contracts for procedures instead of copying them. Keep a compact local statement of essential constraints/ownership; if no authoritative detail exists, preserve the necessary facts here.
- On refresh, preserve valid project facts, useful structure, and inbound anchors while consolidating duplicated explanations. Prefer targeted edits; do not replace established content with a generic blueprint.
- Keep navigation detail in `repo_map.md`. Read linked procedures only when relevant to the current task; links add no blanket reading requirement.
- Size the document to the project's needs. Turtle's source-repository character target is not a universal limit for adopting projects. Preserve the required-context contract and missing-file/bootstrap behavior above.

Save path:
architecture.md

## Overview
- What this system does
- Primary users
- Main business purpose

## Project Structure
- High-level directory layout
- Major folders and responsibilities
- Important entry points

## System Boundaries
- What is inside the system
- What is outside the system
- External services and APIs
- Third-party integrations

## High-Level System Diagram
- Simple text diagram of major components and interactions

## Architectural Principles
- Core engineering principles
- Patterns to prefer / avoid

## Constraints and Non-Goals

## Runtime Components

## Request Flow

## Data Flow

## Data Layer

## Database Schema (High Level)

## Client Architecture

## Server Architecture

## API Structure

## Authentication

## Authorization

## Security Model

## Background Tasks

## Performance Considerations

## Observability and Operations

## Build and Run

## Environment Configuration

## Deployment

## Key Dependencies

## Known Risks

## Extension Points

## Open Questions

## Glossary / Acronyms
