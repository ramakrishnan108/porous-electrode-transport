"""Step 2. Closure error map: where does the Fick law differ from the dusty-gas model?

- The concentration overpotential of a 1 mm anode is computed with both closures, for
  hydrogen with 50 % steam in the channel at 1073 K.
- Porosity and tortuosity come from the pore-scale structure of step 1; the pore radius
  is varied.
- Current is given as a fraction of the dusty-gas limiting current, so that every pore
  size is compared at the same loading.
- To add another closure (for example MBFM-uf), register it in socmodels.transport.CLOSURES
  and add its name to EXTRA below.
"""

import time

import numpy as np
from scipy.optimize import brentq

from socmodels import inputs, results
from socmodels.constants import F, P0, R, T0
from socmodels.plotting import plt
from socmodels.transport import CLOSURES, tpb_dgm

STEP = "closure_map"
EXTRA = []  # further closures registered in CLOSURES, e.g. ["mbfm_uf"]
X_CHANNEL = 0.5


def eta_conc(i, xch, T, g, closure):
    """Concentration overpotential of the anode [V]; NaN beyond the limiting current."""
    x, _ = CLOSURES[closure](i, xch, T, g)
    x = np.where(x > 1e-3, x, np.nan)
    return R * T / (2 * F) * np.log((xch / (1 - xch)) / (x / (1 - x)))


def limiting_current(xch, T, g, closure):
    """Current density [A/m2] at which hydrogen at the reaction zone falls to 0.1 %."""
    return brentq(lambda i: CLOSURES[closure](i, xch, T, g)[0] - 1e-3, 1.0, 1e7)


def fick_minus_dgm_mV(i, g):
    return 1e3 * (eta_conc(i, X_CHANNEL, T0, g, "fick") - eta_conc(i, X_CHANNEL, T0, g, "dgm"))


def compute():
    t0 = time.time()
    pore, brug = inputs.pore_geometry(), inputs.bruggeman_geometry()

    # map over pore radius and loading
    radii = np.logspace(np.log10(0.05e-6), np.log10(3e-6), 36)
    loading = np.linspace(0.05, 0.95, 37)
    diff = np.zeros((len(loading), len(radii)))
    i_lim = {c: np.zeros(len(radii)) for c in ["fick", "dgm"] + EXTRA}
    for k, r in enumerate(radii):
        g = dict(pore, r=r)
        for closure in i_lim:
            i_lim[closure][k] = limiting_current(X_CHANNEL, T0, g, closure)
        diff[:, k] = fick_minus_dgm_mV(loading * i_lim["dgm"][k], g)

    # concentration overpotential of the structure of step 1
    ii = np.linspace(100, 0.98 * limiting_current(X_CHANNEL, T0, pore, "dgm"), 80)
    curves = {
        "dusty-gas, pore-scale tortuosity": eta_conc(ii, X_CHANNEL, T0, pore, "dgm"),
        "Fick law, pore-scale tortuosity": eta_conc(ii, X_CHANNEL, T0, pore, "fick"),
        "dusty-gas, Bruggeman tortuosity": eta_conc(ii, X_CHANNEL, T0, brug, "dgm"),
    }

    # table: three pore radii at 50 % and 80 % of the dusty-gas limiting current
    rows = []
    for r in (0.1e-6, pore["r"], 1.0e-6):
        g = dict(pore, r=r)
        i_dgm, i_fick = limiting_current(X_CHANNEL, T0, g, "dgm"), limiting_current(X_CHANNEL, T0, g, "fick")
        rows.append(
            [
                r * 1e6,
                i_dgm / 1e4,
                i_fick / 1e4,
                float(fick_minus_dgm_mV(0.5 * i_dgm, g)),
                float(fick_minus_dgm_mV(0.8 * i_dgm, g)),
            ]
        )

    _, p_tpb = tpb_dgm(0.8 * limiting_current(X_CHANNEL, T0, pore, "dgm"), X_CHANNEL, T0, pore)
    r = dict(
        rows=rows,
        xch=X_CHANNEL,
        dp_Pa_at_80pct=float(p_tpb - P0),
        curve_names=list(curves),
        seconds=time.time() - t0,
    )
    arrays = dict(rr=radii, ff=loading, D=diff, ii=ii, il_fick=i_lim["fick"], il_dgm=i_lim["dgm"])
    for k, values in enumerate(curves.values()):
        arrays["c%d" % k] = values
    results.save(STEP, r, arrays)
    return r, arrays


def plot(r, a):
    pore = inputs.pore_geometry()
    fig, ax = plt.subplots(1, 3, figsize=(13, 3.7))

    scale = np.nanmax(abs(a["D"]))
    cs = ax[0].contourf(a["rr"] * 1e6, a["ff"], a["D"], levels=14, cmap="RdBu_r", vmin=-scale, vmax=scale)
    plt.colorbar(cs, ax=ax[0], label="Fick minus dusty-gas [mV]")
    ax[0].set_xscale("log")
    ax[0].axvline(pore["r"] * 1e6, color="k", ls=":")
    ax[0].grid(False)
    ax[0].set_xlabel("pore radius [µm]")
    ax[0].set_ylabel("current / dusty-gas limiting current [-]")
    ax[0].set_title(
        "error of the Fick law in concentration overpotential\n(dotted: structure of step 1)", fontsize=9
    )

    ax[1].loglog(a["rr"] * 1e6, a["il_dgm"] / 1e4, "k", lw=2, label="dusty-gas")
    ax[1].loglog(a["rr"] * 1e6, a["il_fick"] / 1e4, "C0--", label="Fick law")
    ax[1].set_xlabel("pore radius [µm]")
    ax[1].set_ylabel("limiting current density [A cm$^{-2}$]")
    ax[1].set_title("limiting current of a 1 mm anode", fontsize=9)
    ax[1].legend(fontsize=8)

    for k, (name, style) in enumerate(zip(r["curve_names"], ["k-", "C0--", "C1--"])):
        ax[2].plot(a["ii"] / 1e4, a["c%d" % k] * 1e3, style, label=name)
    ax[2].set_ylim(0, 200)
    ax[2].set_xlabel("current density [A cm$^{-2}$]")
    ax[2].set_ylabel("concentration overpotential [mV]")
    ax[2].set_title("structure of step 1, 50 % H$_2$ in the channel", fontsize=9)
    ax[2].legend(fontsize=7)
    fig.tight_layout()
    results.save_figure(fig, STEP, "fig_closure_map")

    rows = [
        ["%.2f" % row[0], "%.2f" % row[1], "%.2f" % row[2], "%+.1f" % row[3], "%+.1f" % row[4]]
        for row in r["rows"]
    ]
    header = [
        "pore radius [µm]",
        "limiting current, dusty-gas [A/cm2]",
        "limiting current, Fick [A/cm2]",
        "Fick minus dusty-gas at 50 % [mV]",
        "at 80 % [mV]",
    ]
    results.save_table(STEP, results.markdown_table(rows, header))
    print(
        "\nPressure rise at the reaction zone, dusty-gas, 80 %% of limiting current: %.0f Pa"
        % r["dp_Pa_at_80pct"]
    )


if __name__ == "__main__":
    plot(*compute())
