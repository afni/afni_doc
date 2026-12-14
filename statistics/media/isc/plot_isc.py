"""Recreate the ISC chapter figures from the AFNI outputs in isc_demo."""

import argparse
import csv
from itertools import combinations
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
import nibabel as nib
import numpy as np


TEAL = "#00746e"
RUST = "#ac4725"
INK = "#293b4b"
GRAY = "#61717c"
LIGHT = "#dbe2e6"
CENTER = (-52, -20, 8)  # MNI, RAS millimeters


def table(path):
    with path.open() as stream:
        return list(csv.DictReader((x for x in stream if not x.startswith("#")), delimiter="\t"))


def voxel(path):
    img = nib.load(path)
    index = nib.affines.apply_affine(np.linalg.inv(img.affine), CENTER)
    if not np.allclose(index, np.rint(index)):
        raise ValueError(f"Expected the figure coordinate on the grid of {path}")
    return np.asarray(img.dataobj)[tuple(np.rint(index).astype(int))].squeeze()


def save(fig, output, name):
    fig.savefig(output / name, dpi=165, bbox_inches="tight", pad_inches=0.16)
    plt.close(fig)


def traces(data, output, people):
    selected = people[:4]
    samples = np.array([voxel(data / p["InputFile"]) for p in selected])
    corr = np.corrcoef(samples)
    scaled = (samples - samples.mean(axis=1)[:, None]) / samples.std(axis=1)[:, None]
    fig = plt.figure(figsize=(10, 4.5), layout="constrained")
    left, right = fig.subfigures(1, 2, width_ratios=[1.6, 1], wspace=0.04)
    left.suptitle("Four listeners hear the same excerpt", fontweight="bold")
    axs = left.subplots(4, 1, sharex=True)
    letters = "ABCD"
    for i, ax in enumerate(axs):
        ax.axhline(0, color=LIGHT, lw=0.8)
        ax.plot(np.arange(60, 140), scaled[i, 60:140], color=TEAL if i == 0 else INK, lw=1.5)
        ax.set_ylabel(letters[i], rotation=0, va="center", labelpad=12,
                      color=TEAL if i == 0 else INK, fontweight="bold")
        ax.set(xlim=(60, 139), ylim=(-3.6, 3.6), yticks=[-2, 2])
        ax.tick_params(labelsize=8)
        ax.spines["left"].set_visible(False)
    axs[-1].set_xlabel("Time in run 1 (s)")
    right.suptitle("Six whole-story correlations", fontweight="bold")
    ax = right.subplots()
    for i, j in combinations(range(4), 2):
        color = TEAL if i == 0 else GRAY
        ax.add_patch(Rectangle((j-0.5, i-0.5), 1, 1, fc="#e2f2ef" if i == 0 else "#edf0f2",
                               ec="white", lw=2))
        ax.text(j, i, f"{corr[i, j]:.2f}", ha="center", va="center", color=color,
                fontweight="bold")
    ax.set(xlim=(0.5, 3.5), ylim=(2.6, -0.5), xticks=[1, 2, 3], xticklabels=list("BCD"),
           yticks=[0, 1, 2], yticklabels=list("ABC"), aspect="equal")
    ax.xaxis.tick_top()
    ax.tick_params(length=0, pad=6)
    ax.get_yticklabels()[0].set_color(TEAL)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.set_xlabel("Teal cells share listener A", color=TEAL, labelpad=12)
    save(fig, output, "isc_pairs.png")


def pair_groups(data, output, people):
    people = sorted(people, key=lambda p: (p["Group"], p["Subj"]))
    index = {p["Subj"]: i for i, p in enumerate(people)}
    n_high = sum(p["Group"] == "high" for p in people)
    n = len(people)
    matrix = np.full((n, n), np.nan)
    categories = ["high__high", "high__low", "low__low"]
    values = {key: [] for key in categories}
    for row in table(data / "pairs.tsv"):
        i, j = sorted([index[row["Subj1"]], index[row["Subj2"]]])
        r = np.tanh(voxel(data / row["InputFile"]))
        matrix[i, j] = r
        values[row["PairType"]].append(r)
    fig, (mat, points) = plt.subplots(1, 2, figsize=(10, 4.6), layout="constrained")
    image = mat.imshow(matrix, cmap="viridis", norm=Normalize(-0.10, 0.35), interpolation="none")
    mat.axvline(n_high - 0.5, color=GRAY, lw=0.9)
    mat.axhline(n_high - 0.5, color=GRAY, lw=0.9)
    centers = [(n_high - 1)/2, (n_high + n - 1)/2]
    mat.set(xticks=centers, xticklabels=["High", "Low"], yticks=centers,
            yticklabels=["High", "Low"], xlabel="Listeners by score group", ylabel="Listeners by score group")
    mat.set_title("One entry per listener pair")
    bar = fig.colorbar(image, ax=mat, location="bottom", shrink=0.76, pad=0.05, aspect=28)
    bar.set_label("Whole-story Pearson r")
    fits = voxel(data / "groups.nii")
    jitter = np.random.default_rng(51)
    for i, key in enumerate(categories):
        ys = values[key]
        points.scatter(i + jitter.uniform(-0.21, 0.21, len(ys)), ys, s=14, color="#788e9d",
                       alpha=0.58, edgecolor="none")
        points.scatter(i, np.tanh(fits[2*i]), marker="D", s=64, color=RUST,
                       edgecolor="white", linewidth=0.9, zorder=3)
    points.axhline(0, color=GRAY, lw=0.8)
    points.set(xlim=(-0.55, 2.55), xticks=range(3), xticklabels=["High–high\n55 pairs",
               "High–low\n121 pairs", "Low–low\n55 pairs"], ylabel="Whole-story Pearson r")
    points.set_title("From pairs to fitted group means")
    points.legend(handles=[Line2D([], [], ls="", marker="o", color="#788e9d", label="Observed pair"),
                           Line2D([], [], ls="", marker="D", color=RUST, label="3dISC mean on r scale")],
                  loc="upper right", fontsize=9, frameon=False)
    points.margins(y=0.2)
    save(fig, output, "isc_groups.png")


def windows(data, output):
    schedule = {r["SelectionID"]: r for r in table(data / "windows.selections.tsv")}
    bundle = data / "window_models.isc"
    jobs = table(bundle / "jobs.tsv")
    bricks = {(r["SelectionID"], r["Label"]): (data / r["File"], int(r["Brick"]))
              for r in table(data / "windows.bricks.tsv")}
    by_run = [[], [], []]
    for job in jobs:
        sel = job["SelectionID"]
        row = schedule[sel]
        if row["Role"] != "window":
            continue
        start, end = int(row["StartTR"]), int(row["StopTR"])
        estimates = []
        for label in ["ISC_high", "ISC_low"]:
            path, idx = bricks[sel, label]
            estimates.append(voxel(path)[idx])
        delta = voxel(bundle / job["FitPrefix"])[0]
        by_run[int(row["Run"])-1].append((start, end, *estimates, delta))
    lengths = [526, 452, 332]
    fig, axes = plt.subplots(3, 3, figsize=(10, 5.8), sharex="col", sharey="row",
                             gridspec_kw={"width_ratios": lengths, "height_ratios": [0.7, 1.6, 1.6]},
                             layout="constrained")
    whole = voxel(data / "groups.nii")[6]
    for i, (n, rows) in enumerate(zip(lengths, by_run)):
        schedule_ax, median_ax, fit_ax = axes[:, i]
        starts, stops, high, low, delta = np.array(sorted(rows)).T
        mid = (starts + stops)/2
        schedule_ax.set_title(f"Run {i + 1}  ·  {len(rows)} windows")
        for j, (start, stop) in enumerate(zip(starts, stops)):
            schedule_ax.barh(j % 2, stop - start + 1, left=start, height=0.78,
                             color=("#537987", "#90b6bf")[j % 2], edgecolor="white", lw=1)
        schedule_ax.set(yticks=[], ylim=(1.6, -0.6))
        schedule_ax.spines["left"].set_visible(False)
        for ax in (median_ax, fit_ax):
            ax.axhline(0, color=GRAY, lw=0.8)
        median_ax.plot(mid, high, "o-", color=TEAL, ms=5)
        median_ax.plot(mid, low, "s--", color=RUST, ms=4.5)
        fit_ax.axhline(whole, color="#846c94", linestyle=":", lw=1.8)
        fit_ax.plot(mid, delta, "o-", color=INK, ms=5)
        fit_ax.set(xlim=(0, n), xticks=np.arange(0, n, 120))
        for ax in axes[:, i]:
            ax.axvspan(stops[-1] + 1, n, color="#eceff0", zorder=-2)
        if i:
            for ax in (median_ax, fit_ax):
                ax.spines["left"].set_visible(False)
                ax.tick_params(left=False)
    axes[0, 0].set_ylabel("Selected\n120 s", rotation=0, ha="right", va="center")
    axes[1, 0].set_ylabel("Median pair r")
    axes[2, 0].set_ylabel("High–high minus low–low\n(fitted Fisher z difference)")
    axes[1, 0].legend(labels=["High", "Low"], handles=axes[1, 0].lines[-2:], frameon=False,
                      fontsize=9, ncol=2, loc="best")
    axes[2, 0].legend(handles=[axes[2, 0].lines[1]], labels=["Whole story"], frameon=False,
                      loc="best", fontsize=9)
    fig.supxlabel("Time in run (s)   ·   Points mark window centers", fontsize=11)
    save(fig, output, "isc_windows.png")


GROUP_STYLES = (("high", TEAL, "-"), ("low", RUST, "--"))
RUN_EDGES = (0, 526, 978, 1310)  # Concatenated TRs, one sample per second


def roi_figures(data, output, people):
    mask = nib.load(data / "mask.nii.gz").get_fdata() > 0
    bold = {}
    rng = np.random.default_rng(2024)
    for group, _, _ in GROUP_STYLES:
        signals = np.array([nib.load(data / p["InputFile"]).get_fdata()[mask].mean(axis=0)
                            for p in people if p["Group"] == group])
        # Each bootstrap draw resamples listeners, carrying their entire time series.
        n = len(signals)
        counts = rng.multinomial(n, np.full(n, 1 / n), size=1000)
        lo, hi = np.percentile(counts @ signals / n, [2.5, 97.5], axis=0)
        bold[group] = signals.mean(axis=0), lo, hi

    ends = {r["SelectionID"]: int(r["OriginalStopTR"])
            for r in table(data / "roi_sliding.selections.tsv") if r["Subject"] == people[0]["Subj"]}
    # Keep the first 29 time points of every run missing. Plot at the final TR.
    isc = {f"{prefix}_{group}": np.full(RUN_EDGES[-1], np.nan)
           for group, _, _ in GROUP_STYLES for prefix in ("ISC", "BootLo_All", "BootHi_All")}
    for name in ("roi_sliding.roi.tsv", "roi_sliding.inference_roi.tsv"):
        for row in table(data / name):
            label = row["Label"]
            if row["ROI"] == "1" and label in isc:
                isc[label][ends[row["SelectionID"]]] = float(row["Value"])

    plot_roi_time_courses(output, bold, isc)
    plot_roi_window_fits(data, output, bold, people[0]["Subj"])


def plot_roi_time_courses(output, bold, isc):
    fig, (bold_ax, isc_ax) = plt.subplots(2, 1, sharex=True, figsize=(11, 5.4),
                                         layout="constrained")
    for ax in (bold_ax, isc_ax):
        ax.axhline(0, color="#a3b0ba", lw=0.8, zorder=-1)
    for run, (start, end) in enumerate(zip(RUN_EDGES, RUN_EDGES[1:]), start=1):
        seconds = np.arange(start, end)
        if start:
            for ax in (bold_ax, isc_ax):
                ax.axvline(start - 0.5, color=GRAY, lw=0.8, ls=":")
        bold_ax.text((start + end - 1) / 2, 0.98, f"Run {run}",
                     ha="center", va="top", transform=bold_ax.get_xaxis_transform(),
                     color=GRAY, fontsize=9)
        for group, color, style in GROUP_STYLES:
            mean, lo, hi = bold[group]
            bold_ax.fill_between(seconds, lo[seconds], hi[seconds], color=color, alpha=0.12, lw=0)
            bold_ax.plot(seconds, mean[seconds], color=color, ls=style,
                         lw=0.95, label=group.capitalize() if start == 0 else None)
            isc_ax.fill_between(seconds, isc[f"BootLo_All_{group}"][seconds],
                                isc[f"BootHi_All_{group}"][seconds], color=color, alpha=0.13, lw=0)
            isc_ax.plot(seconds, isc[f"ISC_{group}"][seconds], color=color, ls=style,
                        lw=1.25, label=group.capitalize() if start == 0 else None)
    bold_ax.set_title("Mean BOLD by score group", loc="left")
    bold_ax.set_ylabel("Mean BOLD (a.u.)")
    isc_ax.set_title("Within-group ISC over the preceding 30 seconds", loc="left")
    isc_ax.set(ylabel="Mean pairwise r", xlim=(0, RUN_EDGES[-1] - 1),
               xticks=np.arange(0, RUN_EDGES[-1], 150), xlabel="Time in story (s)")
    for ax in (bold_ax, isc_ax):
        ax.legend(loc="lower right", bbox_to_anchor=(1, 1), frameon=False, ncol=2, fontsize=9)
    save(fig, output, "isc_roi_story.png")


def plot_roi_window_fits(data, output, bold, subject):
    bundle = data / "roi_models.isc"
    jobs = {j["SelectionID"]: j for j in table(bundle / "jobs.tsv")}
    run1 = sorted((r for r in table(bundle / "schedule.selections.tsv")
                   if r["Subject"] == subject and r["Role"] == "window" and r["Run"] == "1"),
                  key=lambda r: int(r["StartTR"]))
    # The ROI fit is repeated at every voxel in the sphere. HH and LL are bricks 0 and 2.
    fits = np.array([voxel(bundle / jobs[r["SelectionID"]]["FitPrefix"]) for r in run1])
    centers = [(int(r["StartTR"]) + int(r["StopTR"])) / 2 for r in run1]
    start, stop = int(run1[1]["StartTR"]), int(run1[1]["StopTR"])
    midpoint = centers[1]

    fig, (bold_ax, isc_ax) = plt.subplots(2, 1, sharex=True, figsize=(10, 5.2),
                                         layout="constrained")
    bold_ax.axvspan(start - 0.5, stop + 0.5, facecolor="#f6e9d5", zorder=-2)
    bold_ax.text(midpoint, 0.97, f"{start}–{stop} s", ha="center", va="top",
                 transform=bold_ax.get_xaxis_transform(), color="#75521f", fontsize=10)
    isc_ax.axvline(midpoint, color="#b79c77", lw=1, ls=":", zorder=-2)
    for ax in (bold_ax, isc_ax):
        ax.axhline(0, color=LIGHT, lw=0.8, zorder=-1)

    for i, ((group, color, style), marker) in enumerate(zip(GROUP_STYLES, ("o", "s"))):
        bold_ax.plot(bold[group][0][:RUN_EDGES[1]], color=color, ls=style, lw=1.45,
                     label=group.capitalize())
        r = np.tanh(fits[:, 2*i])
        isc_ax.plot(centers, r, color=color, ls=style, marker=marker, ms=6, lw=1.7,
                    label=f"{group.capitalize()}–{group}")
        isc_ax.plot(midpoint, r[1], marker=marker, ms=10, ls="none",
                    markerfacecolor="none", markeredgecolor=color)
    bold_ax.set_title("Mean BOLD by score group", loc="left")
    bold_ax.set_ylabel("Mean BOLD (a.u.)")
    isc_ax.set_title("3dISC fit in each 120-second window", loc="left")
    isc_ax.set(xlim=(0, RUN_EDGES[1]), xticks=range(0, RUN_EDGES[1], 60),
               xlabel="Time in run 1 (s)", ylabel="Within-group ISC (r)")
    for ax in (bold_ax, isc_ax):
        ax.legend(loc="upper right", ncol=2, frameon=False, fontsize=9)
    save(fig, output, "isc_roi_windows.png")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path, help="Prepared isc_demo directory with completed model fits")
    parser.add_argument("output", type=Path, help="Figure directory")
    parser.add_argument("--roi", action="store_true", help="Also plot the 30-second ROI curves and the run 1 two-minute model fits")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.size": 11, "axes.titlesize": 13, "axes.titleweight": "bold",
                         "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": GRAY,
                         "axes.labelcolor": INK, "text.color": INK, "xtick.color": INK, "ytick.color": INK,
                         "figure.titlesize": 13, "figure.facecolor": "white"})
    people = table(args.data / "subjects.tsv")
    traces(args.data, args.output, people)
    pair_groups(args.data, args.output, people)
    windows(args.data, args.output)
    if args.roi:
        roi_figures(args.data, args.output, people)


if __name__ == "__main__":
    main()
