# MEPC | Marine Environmental Prior Compiler

<table border="0" cellspacing="0" cellpadding="0">
<tr>
<td width="70%" valign="middle">

Within marine operations, vast amounts of heterogeneous data are collected from disparate sources, resulting in a fragmented data foundation that limits the environmental information available to autonomous missions.

This project aims to develop a compiler that integrates diverse oceanic data into a unified environmental prior with a defined interface. Designed initially around the IHO S-100 standard, the compiler will ingest a variety of S-100 data products to construct a probabilistic prior map representing maritime infrastructure and environmental conditions.

</td>
<td width="30%" align="center" valign="middle">

<img src="assets/logo.png" alt="MEPC Logo" width="200">

</td>
</tr>
</table>


## Requirements

MEPC supports Windows and Linux and uses [Pixi](https://pixi.prefix.dev/latest/installation/) for environment and dependency management.

- **Operating systems:** Windows (x64) or Linux (x64)
- **Environment:** Pixi package manager
- **Python:** 3.13 (managed by Pixi)

