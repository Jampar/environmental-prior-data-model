# Environmental Prior Data Model

A Python framework for generating local environmental priors for autonomous underwater vehicles (AUVs).

The framework integrates heterogeneous marine geospatial datasets, including IHO S-100 products, to extract environmental information within a defined radius of a planned mission trajectory. The resulting local prior preserves bathymetry, environmental features, uncertainty and source provenance for downstream environmental reasoning.

## Setup

Install the environment using [Pixi](https://pixi.prefix.dev/latest/installation/):

```text
pixi install
```

Download the required datasets defined in `data-dependencies.json`:

```text
pixi run download-data
```

Downloaded datasets are stored locally in `data/` and excluded from version control.