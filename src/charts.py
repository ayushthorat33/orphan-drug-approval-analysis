"""Step 4. Draw the four README charts."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from analyse import OUT, curve, prepare
from clean import ROOT

BLUE, ORANGE, AQUA, YELLOW = "#257de0", "#f47230", "#00b894", "#f2a600"
INK, MUTED, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "text.color": INK,
                     "axes.edgecolor": AXIS, "xtick.color": MUTED, "ytick.color": MUTED,
                     "axes.labelcolor": MUTED, "axes.spines.top": False, "axes.spines.right": False})
SOURCE = "Source: FDA orphan drug designation database, data to 23 Dec 2026"


def canvas(title, sub, grid="y"):
    fig, ax = plt.subplots(figsize=(9, 5.4), dpi=160)
    fig.subplots_adjust(left=.09, right=.80, top=.82, bottom=.15)
    fig.text(.03, .945, title, fontsize=14.5, weight="bold")
    fig.text(.03, .895, sub, fontsize=10.5, color=MUTED)
    fig.text(.03, .02, SOURCE, fontsize=8.5, color=MUTED)
    ax.grid(axis=grid, color=GRID, lw=.8); ax.set_axisbelow(True); ax.tick_params(length=0)
    return fig, ax


def lines(d, col, colors, title, sub, file, nudge={}):
    fig, ax = canvas(title, sub)
    for label, c in colors.items():
        g = d[d[col] == label]
        km = curve(g)
        # Stop where fewer than 50 designations have been followed that long.
        stop = min(20, g.follow_up.sort_values(ascending=False).iloc[49])
        y = (100 * (1 - km.survival_function_.iloc[:, 0])).loc[:stop]
        ci = (100 * (1 - km.confidence_interval_)).loc[:stop]
        ax.step(y.index, y, where="post", color=c, lw=2, label=label)
        ax.fill_between(ci.index, ci.iloc[:, 0], ci.iloc[:, 1], step="post", color=c, alpha=.12, lw=0)
        ax.text(y.index[-1] + .3, y.iloc[-1] + nudge.get(label, 0),
                f"{label}\n{y.iloc[-1]:.0f}% by year {stop:.0f}", va="center", fontsize=9.5)
    ax.set_xlim(0, 20); ax.set_ylim(0); ax.set_xticks(range(0, 21, 5))
    ax.set_xlabel("Years since orphan designation"); ax.yaxis.set_major_formatter("{x:.0f}%")
    ax.legend(frameon=False, loc="upper left", fontsize=9.5)
    fig.savefig(ROOT / "charts" / file); plt.close(fig)


def main():
    (ROOT / "charts").mkdir(exist_ok=True)
    d = prepare()
    band = "Share of designations approved for that use; shaded band = 95% confidence interval"
    lines(d, "disease_group", {"Cancer": BLUE, "Non-cancer": ORANGE},
          "Cancer drugs get there sooner, but others catch up by year 10", band, "1_cancer_vs_other.png",
          {"Cancer": -.6, "Non-cancer": .6})
    lines(d, "drug_type", {"Small molecule / other": BLUE, "Antibody or protein": ORANGE,
                           "Cell or gene therapy": AQUA, "RNA / oligonucleotide": YELLOW},
          "Antibodies and proteins lead; cell and gene therapies trail", band, "2_drug_type.png",
          {"Small molecule / other": -1.2, "RNA / oligonucleotide": 1.2})

    inc = pd.read_csv(OUT / "approval_chance.csv")
    a = inc[(inc.group == "area") & (inc.years == 10)].sort_values("pct")
    allp = inc[(inc.group == "All") & (inc.years == 10)].pct.iloc[0]
    fig, ax = canvas("Blood and metabolic diseases have the best 10-year odds",
                     "Share approved within 10 years of designation; line = 95% confidence interval", "x")
    fig.subplots_adjust(left=.31, right=.95)
    ax.hlines(a.label, a.low, a.high, color=BLUE, lw=2, alpha=.45)
    ax.plot(a.pct, a.label, "o", color=BLUE, ms=9)
    for _, r in a.iterrows():
        ax.text(r.high + .6, r.label, f"{r.pct:.0f}%", va="center", fontsize=10,
                bbox=dict(fc="white", ec="none", pad=1.5))
    ax.axvline(allp, color=MUTED, lw=1, ls=(0, (4, 3)))
    ax.text(allp + .3, len(a) - .45, f"All: {allp:.0f}%", fontsize=9, color=MUTED)
    ax.set_xlim(0, 36); ax.set_ylim(-.6, len(a) - .1); ax.xaxis.set_major_formatter("{x:.0f}%")
    fig.savefig(ROOT / "charts/3_disease_area.png"); plt.close(fig)

    c = pd.read_csv(OUT / "exclusivity_calendar.csv", parse_dates=["exclusivity_end"])
    n = c[c.exclusivity_end.dt.year >= 2027].exclusivity_end.dt.year.value_counts().sort_index()
    fig, ax = canvas("Orphan exclusivities ending each year",
                     "Count of FDA orphan exclusivity periods; one drug can hold several")
    fig.subplots_adjust(right=.96)
    ax.bar(n.index.astype(str), n, color=BLUE, width=.6)
    for i, v in enumerate(n):
        ax.text(i, v + 1.2, str(v), ha="center", fontsize=10)
    ax.set_ylim(0, n.max() * 1.15)
    fig.savefig(ROOT / "charts/4_exclusivity_expiry.png"); plt.close(fig)


if __name__ == "__main__":
    main()
