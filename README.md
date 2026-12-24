# MEPC | Marine Environmental Prior Compiler

<img src="assets/logo.png" alt="MEPC Logo" height="250" align="right">

Within marine operations, vast amounts of heterogeneous data are collected from disparate sources, often resulting in a fragmented data foundation. When only a single source or type of data is used as a prior for intelligent ocean missions, the resulting prior is inherently limited in its ability to represent the available environmental information. To this end, this project aims to develop a compiler that ingests diverse oceanic data to produce a unified environmental prior with a defined interface. Designed initially around the IHO S-100 standard, the compiler will ingest a variety of S-100 data products to construct a unified probabilistic prior map representing maritime infrastructure and environmental conditions for autonomous missions.

## Requirements

MEPC supports Windows and Linux and uses [Pixi](https://pixi.prefix.dev/latest/installation/) for environment and dependency management.

- **Operating systems:** Windows (x64) or Linux (x64)
- **Environment:** Pixi package manager
- **Python:** 3.13 (managed by Pixi)

