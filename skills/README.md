# Skills Library

This folder contains skill documents (`*.skill.md`) that describe how an LLM should solve common tasks and when to invoke MCP tools.

## Usage

- Load relevant skill documents into the system prompt or retrieval layer.
- Follow the sections in each skill to decide which tool to call and how to format output.

## Structure

- `core/` contains general-purpose skills (file IO, parsing, RAG, code execution, structured output, safety).
- `bioscience/` contains domain-specific skills.
