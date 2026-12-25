# MEPC | Marine Environmental Prior Compiler

<p>
  <a href="./">
  <img src="assets/logo.png" alt="MEPC Logo" width="220" align="right">
  </a>
</p>

<p>
Within marine operations, vast amounts of heterogeneous data are collected from disparate sources, resulting in a fragmented data foundation that limits the environmental information available to autonomous missions.
</p>

<p>
This project aims to develop a compiler that integrates mission-relevant oceanic data into a compact statistical prior map of the maritime environment. Using learned relationships between environmental variables, it will infer missing information while accounting for uncertainty, providing a defined interface to support autonomous operations.
</p>

## Requirements

MEPC supports Windows and Linux and uses [Pixi](https://pixi.prefix.dev/latest/installation/) for environment and dependency management.

- **Operating systems:** Windows (x64) or Linux (x64)
- **Environment:** Pixi package manager
- **Python:** 3.13 (managed by Pixi)