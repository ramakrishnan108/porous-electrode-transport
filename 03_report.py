"""Step 3. Write report.md and report.html from the saved steps."""

from socmodels import report, results


def main():
    pore = results.load("pore_scale")[0]
    cmap = results.load("closure_map")[0]

    summary = (
        "**Summary.** Two pore-scale diffusion solvers (finite volume and D3Q7 lattice-Boltzmann) are "
        "verified and used to get the tortuosity of a 3-D structure. That tortuosity is then used in a "
        "1 mm anode to compare the Fick law with the dusty-gas model. The structure has a tortuosity "
        "factor of %.1f where the Bruggeman rule gives %.1f. For its pore radius of %.2f µm the Fick "
        "law differs from the dusty-gas model by %+.1f mV at 80 %% of the limiting current."
        % (pore["tau"], pore["tau_bruggeman"], pore["r_pore"] * 1e6, cmap["rows"][1][4])
    )
    lines = [
        "# Transport closures for porous electrodes, tested at pore scale",
        "",
        report.byline("porous-electrode-transport"),
        "",
        summary,
        "",
    ]
    lines += report.section(
        "1. Pore scale",
        "pore_scale",
        "fig3_pore",
        "Structure: %s. Connected porosity %.3f, tortuosity factor %.2f, Bruggeman value %.2f, mean "
        "pore radius %.2f µm. The lattice-Boltzmann run took %d steps. Both solvers use the same "
        "7-point stencil at steady state, so their agreement checks the coding more than the physics."
        % (
            pore["source"],
            pore["eps"],
            pore["tau"],
            pore["tau_bruggeman"],
            pore["r_pore"] * 1e6,
            pore["lbm_iterations"],
        ),
    )
    lines += report.section(
        "2. Closure error map",
        "closure_map",
        "fig_closure_map",
        "Hydrogen with %.0f %% steam in the channel, 1073 K, 1 mm anode. The dusty-gas model carries a "
        "pressure rise of %.0f Pa at the reaction zone at 80 %% of its limiting current; the Fick law "
        "has none." % (100 * (1 - cmap["xch"]), cmap["dp_Pa_at_80pct"]),
    )
    lines += [
        "## What is simplified",
        "",
        "- The structure is synthetic. Put a tomography volume in `data/structure.npy` to replace it.",
        "- Only the Fick law and the binary dusty-gas model are compared. The binary-friction models "
        "and MBFM-uf are added through `CLOSURES` when the MBFM-uf paper is submitted.",
        "- The gas is binary H2/H2O. No experimental data are used.",
        "",
    ]
    report.write(lines)


if __name__ == "__main__":
    main()
