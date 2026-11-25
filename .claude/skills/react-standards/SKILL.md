---
name: react-standards
description: Coding standards for React + TypeScript + Material UI frontend in web/. Use whenever creating, editing or reviewing React components, hooks or UI code for the chatbot.
---

# React Standards

## Stack
- React + TypeScript (strict mode), Vite, Material UI (@mui/material)

## Structure (inside web/src)
- components/ -> presentational components, one per file, PascalCase.tsx
- hooks/ -> custom hooks, useXxx.ts
- services/ -> API calls to the FastAPI backend (no fetch inside the components)
- types/ -> shared TypeScript types

## Rules
- Function components only; no class components.
- No `any`. Define interfaces for props and API responses.
- Use MUI components and the `sx` prop; no inline CSS files or raw HTML styling.
- Components stay under ~150 lines; extract hooks or subcomponents beyond that.
- Handle loading, error, and empty states for every async UI.
- Accessibility: labels on inputs, aria-labels on icon buttons.
- Verify an import exists in node_modules before using it (MUI icon names change between major versions)
- On MUI v9, style props go in `sx`, not as Typography props
- Types in types/ must mirror .claude/skills/rag-architecture/api-contract.md
- Dev environment runs under WSL; Vite needs usePolling in vite.config.ts for hot reload
- Render LLM output with react-markdown; never use dangerouslySetInnerHTML or rehype-raw (answers derive from arbitrary documents).
- API errors: FastAPI `detail` is a string for our errors but a list of { msg } for 422 validation errors; handle both, and show a friendly message when the API is unreachable.
- Config comes from VITE_* env vars (VITE_API_URL, VITE_USE_MOCK), documented in web/.env.example. Never hard-code the API URL.

## Done checklist
- `npm run lint` passes
- `npm run build` passes with no type errors
- No unused imports or variables