# Agent Instructions (AGENTS.md)

Welcome, Agent! This file contains the foundational guidelines, commands, and rules for operating within this repository. You must adhere to these instructions to ensure consistency, code quality, and a safe execution environment.

## 1. Core Principles

- **No Destructive Operations**: Never run commands that irreversibly delete data, rewrite history on remote branches, or clear databases unless explicitly requested.
- **Understand Before Changing**: Always use file search (`glob`, `grep`) and read context before writing code.
- **Match Existing Style**: Your primary directive is to match the surrounding codebase's conventions, regardless of your default preferences.
- **Incremental Steps**: For complex tasks, write code, run linter, run tests, and commit in logical, granular increments.
- **Proactive Verification**: Always run tests and type-checks locally before considering a change complete.

---

## 2. Project Commands

*Note: Since the stack may vary, first determine the environment by checking configuration files (`package.json`, `Cargo.toml`, `requirements.txt`, etc.). Use these commands as generic templates.*

### Build and Compilation
- **Check for Build Scripts**: Inspect `package.json`, `Makefile`, or `build.sh` before running.
- **Typical Node Build**: `npm run build` or `yarn build`
- **Typical Python Build**: `python setup.py build` or `poetry build`
- **Type Checking**: Run `npx tsc --noEmit` for TypeScript repositories. Fix any newly introduced type errors.

### Linting & Formatting
- **Lint**: `npm run lint` (or `eslint .`)
- **Format**: `npm run format` (or `prettier --write .`)
- **Python**: `ruff check .` or `flake8`
- **Fix Automatically**: Pass the `--fix` flag when supported to automatically resolve style deviations.
- **Mandatory Step**: Always run the project's linter before declaring a task finished. If linter errors cannot be automatically fixed, resolve them manually.

### Testing
- **Run All Tests**: `npm test` or `yarn test`
- **Run a Single Test File (Crucial for iterating)**:
  - **Jest/Vitest**: `npx jest path/to/file.test.ts` or `npx vitest run path/to/file.test.ts`
  - **Python (Pytest)**: `pytest path/to/test_file.py`
  - **Go**: `go test ./path/to/package -run TestName`
  - **Rust**: `cargo test --test test_file_name`
- **Run a Specific Test Case**:
  - **Jest/Vitest**: `npx jest -t "exact test name"`
  - **Pytest**: `pytest path/to/test_file.py -k "test_name"`
- **Test Output**: If tests fail, analyze the output carefully, fix the implementation or the test, and re-run. Do not bypass failing tests or alter tests simply to make them pass without understanding why they failed.

---

## 3. Code Style Guidelines

### 3.1. Imports and Dependencies
- **Ordering**: Organize imports by group separated by a blank line:
  1. Built-in/Core modules (e.g., `fs`, `path`, `react`).
  2. Third-party dependencies.
  3. Internal absolute imports (e.g., `@/components/...`).
  4. Relative imports (e.g., `./utils`, `../types`).
- **Cleanliness**: Remove unused imports. Do not use wildcard imports (`import * as ...` or `from module import *`) unless it is the established pattern for a specific library.
- **Path Resolution**: Prefer absolute paths over deep relative paths (`../../..`) if the project is configured for it.

### 3.2. Formatting
- **Indentation**: Follow the existing indentation (typically 2 or 4 spaces). DO NOT mix tabs and spaces.
- **Line Length**: Adhere to the configured line length (usually 80-100 characters). If no configuration exists, wrap lines logically to maintain readability.
- **Semicolons & Quotes**: Follow the existing convention. If `.prettierrc` or `.eslintrc` exists, let the tools handle formatting. Do not engage in formatting wars.

### 3.3. Typing (TypeScript / Python / Static Languages)
- **Strict Typing**: Always provide precise types. Avoid inference for public API returns.
- **Avoid `any`**: Do not use `any` or `@ts-ignore` in TypeScript unless absolutely unavoidable and accompanied by an explanatory comment (`// @ts-ignore: Reason`).
- **Interfaces vs Types**: Prefer `interface` for object shapes and `type` for unions/intersections, or strictly match the codebase's dominant pattern.

### 3.4. Naming Conventions
- **Variables & Functions**: `camelCase` (JS/TS, Java) or `snake_case` (Python, Rust) depending on the language.
- **Classes & Components**: `PascalCase` (e.g., `UserProfile`, `Button`).
- **Constants**: `UPPER_SNAKE_CASE` (e.g., `MAX_RETRY_COUNT`).
- **Booleans**: Prefix with `is`, `has`, `should`, or `can` (e.g., `isLoading`, `hasError`).
- **Descriptive Names**: Prioritize clarity over brevity. `fetchUserProfile` is far better than `getUsrData` or `fud`.

### 3.5. Error Handling
- **Fail Fast**: Catch errors as early as possible.
- **Meaningful Messages**: Throw errors with clear, actionable messages. Include contextual data (e.g., `Failed to fetch user ${userId}: ${error.message}`).
- **Graceful Degradation**: In UI components, catch errors and render fallback states rather than crashing the entire application.
- **Logging**: Log errors using the project's established logger. Avoid `console.log` for errors in production code; prefer `console.error` or a dedicated structured logging library.

### 3.6. Documentation and Comments
- **Why, Not What**: Write comments to explain *why* complex logic exists, not *what* the code is doing. The code itself should explain the 'what' through good naming.
- **Docstrings**: Provide standard docstrings (JSDoc, PEP 257) for public APIs, utility functions, and complex classes. Include parameter descriptions and return types.

---

## 4. Architectural Patterns

- **Separation of Concerns**: Keep business logic separate from presentation/UI code.
- **Single Responsibility Principle**: Each function and class should have one, and only one, reason to change.
- **Immutability**: Prefer immutable data structures. Avoid mutating function parameters; return new objects or arrays instead.
- **Dependency Injection**: Where applicable, pass dependencies as arguments rather than hardcoding instantiations, making components easier to test.

---

## 5. Git and Commit Conventions

- **Commit Messages**: Use Conventional Commits (`feat:`, `fix:`, `chore:`, `refactor:`, `docs:`).
- **Scope**: Include scope where applicable (e.g., `feat(auth): implement jwt login`).
- **Message Body**: Provide a detailed body explaining the reasoning behind the change if it is not immediately obvious from the title.
- **Review**: Always review `git diff --staged` before creating a commit to ensure no unintended files or secrets are included.

---

## 6. Performance and Security

- **Performance Avoidances**: Avoid unneeded loops, deeply nested iterations (`O(n^2)` or worse), and large object allocations in hot paths.
- **Security Check**: Never hardcode credentials, secrets, or API keys. Always use environment variables (`process.env`, `os.environ`).
- **Sanitization**: Sanitize user inputs before rendering (to prevent XSS) or querying a database (to prevent SQL injection).

---

## 7. Supplementary AI Rules

Before starting any task, verify if the repository contains specific instruction files for other AI tools. If they exist, **you must proactively read and integrate them into your workflow**:

- **Cursor Rules**: 
  - Check for a `.cursorrules` file in the root directory.
  - Scan the `.cursor/rules/` directory for context-specific `.mdc` files that apply to the current files being modified.
- **GitHub Copilot**: 
  - Check for `.github/copilot-instructions.md`.

*Always defer to project-specific rules in those files over the generic guidelines listed here. They contain the true source of domain-specific constraints.*
