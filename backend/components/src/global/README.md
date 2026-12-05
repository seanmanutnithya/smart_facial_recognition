# Global Resources

This directory mirrors `components/src/global/` from the project architecture flowchart.

> **Python note:** `global` is a reserved keyword in Python (`global x`), so Python modules cannot import directly from `components.src.global`. Keep shared runtime configuration in `config/`, fixed constants in `constant/`, middleware/error handlers in `middleware/`, and reusable tools in `helper/` or `utils/`.
