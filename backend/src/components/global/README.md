# Global Resources

This directory mirrors `src/components/global/` in the project architecture.

> **Python note:** `global` is a reserved keyword in Python (`global x`), so Python modules cannot import directly from `src.components.global`. Keep shared runtime configuration in `config/`, fixed constants in `constant/`, middleware/error handlers in `middleware/`, and reusable tools in `helper/` or `utils/`.
