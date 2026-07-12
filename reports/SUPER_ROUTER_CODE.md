# Super Router Code Report

The code tier accepted 400/400 validation tasks with 100% accepted precision and no false
accepts across code output, code debugging, and code generation.

- Code output uses a bounded AST interpreter allowing only constants, simple names,
  arithmetic assignments, and `print`; imports, attributes, loops, functions, reflection,
  filesystem, network, subprocess, and private names are rejected.
- Debugging accepts only the proved even-remainder comparison repair.
- Generation accepts only a signature-adapted square-function template with an explicit
  semantic postcondition.

This is not the requested 100–300-family template library. Keyword-only matching is not
used, and unsupported code tasks abstain rather than returning plausible templates.
