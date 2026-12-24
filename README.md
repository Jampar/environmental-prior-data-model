# MEPC | Marine Environmental Prior Compiler

<p>
  <img src="assets/logo.png" alt="MEPC Logo" width="250" align="right">
</p>

<p>
Within marine operations, vast amounts of heterogeneous data are collected from disparate sources, resulting in a fragmented data foundation that limits the environmental information available to autonomous missions.
</p>

<p>
This project aims to develop a compiler that integrates diverse oceanic data into a unified environmental prior with a defined interface. Designed initially around the IHO S-100 standard, the compiler will ingest a variety of S-100 data products to construct a probabilistic prior map representing maritime infrastructure and environmental conditions. The resulting representation will consolidate fragmented environmental information into a consistent, reusable prior that can support planning and adaptation across autonomous maritime missions.
</p>

<br clear="all">


## Requirements

MEPC supports Windows and Linux and uses [Pixi](https://pixi.prefix.dev/latest/installation/) for environment and dependency management.

- **Operating systems:** Windows (x64) or Linux (x64)
- **Environment:** Pixi package manager
- **Python:** 3.13 (managed by Pixi)

