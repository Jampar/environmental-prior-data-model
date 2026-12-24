# MEPC | Marine Environmental Prior Compiler

<p>
  <img src="assets/logo.png" alt="MEPC Logo" width="200" align="right">
</p>

<p>
Within marine operations, vast amounts of heterogeneous data are collected from disparate sources, resulting in a fragmented data foundation that limits the environmental information available to autonomous missions.
</p>

<p>
This project aims to develop a compiler that integrates diverse oceanic data into a unified environmental representation with a defined interface. Initially designed around the NetCDF format and Climate and Forecast (CF) conventions <a href="#ref1">[1]</a>, it will construct a statistical prior map of maritime infrastructure and environmental conditions to support autonomous operations.
</p>

## Requirements

MEPC supports Windows and Linux and uses [Pixi](https://pixi.prefix.dev/latest/installation/) for environment and dependency management.

- **Operating systems:** Windows (x64) or Linux (x64)
- **Environment:** Pixi package manager
- **Python:** 3.13 (managed by Pixi)

## References

<a id="ref1"></a>
[1] B. Eaton *et al.*, *NetCDF Climate and Forecast (CF) Metadata Conventions*, Version 1.12, Dec. 2024. [Online]. Available: https://cfconventions.org/cf-conventions/release/v1.12.0/cf-conventions.html