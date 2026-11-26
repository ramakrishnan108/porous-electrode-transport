# Transport closures for porous electrodes, tested at pore scale

P Ramakrishnan · working report, 2026-11-26 · repository `porous-electrode-transport`

**Summary.** Two pore-scale diffusion solvers (finite volume and D3Q7 lattice-Boltzmann) are verified and used to get the tortuosity of a 3-D structure. That tortuosity is then used in a 1 mm anode to compare the Fick law with the dusty-gas model. The structure has a tortuosity factor of 4.2 where the Bruggeman rule gives 1.9. For its pore radius of 0.29 µm the Fick law differs from the dusty-gas model by -29.7 mV at 80 % of the limiting current.

## 1. Pore scale

![fig3_pore](results/pore_scale/fig3_pore.png)

| case                              | D_eff/D0 | expected         |
|-----------------------------------|----------|------------------|
| open box, finite volume           | 1.0000   | 1 (exact)        |
| open box, lattice-Boltzmann       | 1.0000   | 1 (exact)        |
| 32^3 structure, finite volume     | 0.1056   | cross-check      |
| 32^3 structure, lattice-Boltzmann | 0.1056   | difference 0.0 % |

Structure: synthetic, 64^3 voxels of 50 nm. Connected porosity 0.292, tortuosity factor 4.24, Bruggeman value 1.85, mean pore radius 0.29 µm. The lattice-Boltzmann run took 19750 steps. Both solvers use the same 7-point stencil at steady state, so their agreement checks the coding more than the physics.

## 2. Closure error map

![fig_closure_map](results/closure_map/fig_closure_map.png)

| pore radius [µm] | limiting current, dusty-gas [A/cm2] | limiting current, Fick [A/cm2] | Fick minus dusty-gas at 50 % [mV] | at 80 % [mV] |
|------------------|-------------------------------------|--------------------------------|-----------------------------------|--------------|
| 0.10             | 1.22                                | 1.32                           | -20.2                             | -33.0        |
| 0.29             | 2.45                                | 2.72                           | -15.8                             | -29.7        |
| 1.00             | 4.19                                | 4.53                           | -8.4                              | -18.5        |

Hydrogen with 50 % steam in the channel, 1073 K, 1 mm anode. The dusty-gas model carries a pressure rise of 35912 Pa at the reaction zone at 80 % of its limiting current; the Fick law has none.

## What is simplified

- The structure is synthetic. Put a tomography volume in `data/structure.npy` to replace it.
- Only the Fick law and the binary dusty-gas model are compared. The binary-friction models and MBFM-uf are added through `CLOSURES` when the MBFM-uf paper is submitted.
- The gas is binary H2/H2O. No experimental data are used.
