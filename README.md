# Transport closures for porous electrodes, tested at pore scale

Thrust 1 of the research plan. Working code, not a paper.

**Summary.** Two pore-scale diffusion solvers (finite volume and D3Q7 lattice-Boltzmann) are verified and used to get the tortuosity of a 3-D structure. That tortuosity is then used in a 1 mm anode to compare the Fick law with the dusty-gas model. The structure has a tortuosity factor of 4.2 where the Bruggeman rule gives 1.9. For its pore radius of 0.29 µm the Fick law differs from the dusty-gas model by -29.7 mV at 80 % of the limiting current.

📄 **Report:** [`report.md`](report.md) · [`report.pdf`](report.pdf) · `report.html` (figures inside the file)

![main figure](results/closure_map/fig_closure_map.png)

| pore radius [µm] | limiting current, dusty-gas [A/cm2] | limiting current, Fick [A/cm2] | Fick minus dusty-gas at 50 % [mV] | at 80 % [mV] |
|------------------|-------------------------------------|--------------------------------|-----------------------------------|--------------|
| 0.10             | 1.22                                | 1.32                           | -20.2                             | -33.0        |
| 0.29             | 2.45                                | 2.72                           | -15.8                             | -29.7        |
| 1.00             | 4.19                                | 4.53                           | -8.4                              | -18.5        |

## Quick start

```bash
pip install -r requirements.txt
python run_all.py            # every step in order, then the report
```

Each step is a plain script and can also be run on its own, in order:

| Script | What it does | Time on a laptop CPU |
|---|---|---|
| `01_pore_scale.py` | solvers verified on an open box; tortuosity of synthetic structures against the Bruggeman rule | about 1 min |
| `02_closure_map.py` | Fick law against the dusty-gas model over pore radius and current | seconds |
| `03_report.py` | report.md and report.html | seconds |

`python run_all.py --from N` starts at step N and keeps the earlier results; `--only N` runs one step.
Results are written to `results/<step>/` (`results.json`, `arrays.npz`, figures, `table.md`).

## Repository

```
NN_*.py          the steps, run in order
run_all.py       runs the steps
socmodels/       model code used by the steps (constants, transport, porescale, inputs, results, report)
results/         numbers, arrays, figures and tables of each step
report.md/.pdf   short report built from the results
data/            optional input files (see report.md, last section)
```

The `socmodels` folder is shared with the other repositories of this plan; each repository carries the modules it needs.

## Limits

See "What is simplified" at the end of `report.md`. In short: the kinetic mechanism is Cantera's example file, the 3-D structure is synthetic, and no experimental data are used. The numbers show that the methods run and what they can rank. They are not statements about a real cell. The predictive-control results can differ by a few seconds or millivolts between computers, because the optimiser amplifies round-off.

## Next steps

- Repeat the map on more structures.
- Add the binary-friction models and MBFM-uf through `CLOSURES` when the MBFM-uf paper is submitted.
- Replace the synthetic structure with a published Ni–YSZ reconstruction (`data/structure.npy`).

## Related repositories

- [soc-chain](https://github.com/ramakrishnan108/soc-chain)
- [beyond-butler-volmer](https://github.com/ramakrishnan108/beyond-butler-volmer)
- [stack-soft-sensor](https://github.com/ramakrishnan108/stack-soft-sensor)
- [sofc-rnn-mpc](https://github.com/ramakrishnan108/sofc-rnn-mpc)

## Author

P Ramakrishnan — PhD (Chemical Engineering), NIT Rourkela. The implementation was developed with AI-assisted coding.

MIT License.
