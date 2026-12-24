# MEPC | Marine Environmental Prior Compiler

<p>
  <img src="assets/logo.png" alt="MEPC Logo" width="200" align="right">
</p>

<p>
Within marine operations, vast amounts of heterogeneous data are collected from disparate sources, resulting in a fragmented data foundation that limits the environmental information available to autonomous missions.
</p>

<p>
This project aims to develop a compiler that integrates diverse oceanic data into a unified environmental representation with a defined interface. Initially designed around the IHO S-100 standard <a href="#ref1">[1]</a>, it will construct a statistical prior map of maritime infrastructure and environmental conditions to support autonomous operations.
</p>

## Requirements

MEPC supports Windows and Linux and uses [Pixi](https://pixi.prefix.dev/latest/installation/) for environment and dependency management.

- **Operating systems:** Windows (x64) or Linux (x64)
- **Environment:** Pixi package manager
- **Python:** 3.13 (managed by Pixi)

## References

<a id="ref1"></a>
[1] International Hydrographic Organization, *S-100: Universal Hydrographic Data Model*, Ed. 5.2.1, Dec. 2025. [Online]. Available: https://iho.int/uploads/user/pubs/standards/s-100/S-100%20Ed%205.2.1_FINAL.pdf