"""Draw the RSA tutorial figures. Pass the directory containing derived/ and results/."""

import argparse
from itertools import combinations
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib.patches import Rectangle
import nibabel as nib
import numpy as np
from scipy.spatial.distance import pdist, squareform
from sklearn.covariance import LedoitWolf


INK = "#183443"
ACCENT = "#be4d18"
SEQUENTIAL = LinearSegmentedColormap.from_list("sea", ["#eff7f4", "#72bbaf", "#124e63"])
DIVERGING = LinearSegmentedColormap.from_list("signed", ["#21678a", "#f8f6ef", "#ab3c1b"])
CONDITIONS = ("face", "cat", "bottle", "chair", "house", "scissors", "shoe", "scrambledpix")
plt.rcParams.update({"font.size": 10, "axes.titlesize": 11, "axes.titleweight": "bold",
                     "axes.labelcolor": INK, "text.color": INK, "axes.edgecolor": "#adbcc0",
                     "xtick.color": INK, "ytick.color": INK, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.facecolor": "white"})


def save(fig, out, name):
    fig.savefig(out / name, dpi=180, bbox_inches="tight", pad_inches=0.12)
    plt.close(fig)


def triangle(ax, values, labels, title, cmap, limits, highlight=False):
    upper = np.ma.masked_where(np.tri(len(labels), dtype=bool), values)
    tiles = ax.imshow(upper, cmap=cmap, vmin=limits[0], vmax=limits[1], interpolation="nearest")
    ax.set_xticks(range(len(labels)), labels, rotation=40, ha="right", rotation_mode="anchor")
    ax.set_yticks(range(len(labels)), labels)
    ax.tick_params(length=0, labelsize=9)
    ax.set_title(title)
    ax.set_frame_on(False)
    if highlight:
        ax.add_patch(Rectangle((0.5, -0.5), 1, 1, edgecolor=ACCENT, lw=2.2, fill=False))
        ax.text(1, 0, f"{values[0, 1]:.2g}", ha="center", va="center",
                color="white" if values[0, 1] > np.mean(limits) else INK, weight="bold")
    return tiles


def concepts(out):
    patterns = np.array([[1, .8, .2, .1], [.9, .7, .1, .2],
                         [.2, .1, .8, .9], [.1, .2, .9, 1]])
    cats = ["Face", "Cat", "Chair", "House"]
    distances = squareform(pdist(patterns))
    category_model = np.not_equal.outer([0, 0, 1, 1], [0, 0, 1, 1]).astype(float)
    t = np.linspace(0, 2 * np.pi, 40)
    shared = np.sin(t) + .4 * np.sin(3 * t)
    rng = np.random.default_rng(419)
    series = np.array([shared, shared, np.cos(t), -shared]) + rng.normal(0, .24, (4, len(t)))
    people = ["A", "B", "C", "D"]
    ranks = np.arange(1, 5)
    neighbor = 1 - np.abs(np.subtract.outer(ranks, ranks)) / np.ptp(ranks)

    fig, axes = plt.subplots(2, 3, figsize=(8.8, 5.5), layout="constrained")
    ax = axes[0, 0]
    ax.imshow(patterns, cmap=SEQUENTIAL, vmin=0, vmax=1)
    ax.set_xticks(range(4), ["1", "2", "3", "4"])
    ax.set_xlabel("Voxel")
    ax.set_yticks(range(4), cats)
    ax.tick_params(length=0)
    ax.set_title("Condition patterns")
    ax.add_patch(Rectangle((-.49, -.49), 3.98, 1.98, fill=False, ec=ACCENT, lw=2.2))
    triangle(axes[0, 1], distances, cats, "Pattern distance", SEQUENTIAL, (0, distances.max()), True)
    triangle(axes[0, 2], category_model, cats, "Category model", SEQUENTIAL, (0, 1), True)

    ax = axes[1, 0]
    for i, values in enumerate(series):
        ax.plot(np.arange(len(t)), values * .27 + 3 - i, color=ACCENT if i < 2 else INK, lw=1.5)
    ax.set_yticks(range(4), people[::-1])
    ax.set_xticks([0, 39], ["1", "40"])
    ax.set_xlabel("Time point")
    ax.set_title("Listener time courses")
    ax.set_box_aspect(1)
    triangle(axes[1, 1], np.corrcoef(series), people, "Time-course correlation",
             DIVERGING, (-1, 1), True)
    triangle(axes[1, 2], neighbor, people, "Score-proximity model", SEQUENTIAL, (0, 1), True)
    save(fig, out, "rsa_pairs.png")


def rsa_table(path):
    with path.open() as lines:
        for line in lines:
            if line.startswith("#ROI"):
                labels = line.lstrip("#").split()
                return np.genfromtxt(lines, names=labels, dtype=None, encoding="utf-8", ndmin=1)
    raise ValueError(f"Missing ROI column header in {path}")


def story(work, out):
    table = rsa_table(work / "results/paranoia_story_runs.rsa.1D")
    subjects = np.genfromtxt(work / "derived/paranoia_runs.txt", names=True, dtype=None,
                             encoding="utf-8")
    # The tutorial table is sorted by participant ID, with three rows per listener.
    _, first = np.unique(subjects["Subj"], return_index=True)
    scores = subjects["gptsa_score"][first]
    order = np.argsort(scores, kind="stable")
    fig, axes = plt.subplots(1, 3, figsize=(9.1, 3.25), width_ratios=[1, 1, 1.32],
                             layout="constrained")
    for ax, name, title in zip(axes, ["NN", "AnnaK"], ["Nearest neighbor", "Anna Karenina"]):
        matrix = np.loadtxt(work / f"results/story_model_{name}.1D")[np.ix_(order, order)]
        np.fill_diagonal(matrix, np.nan)
        tiles = ax.imshow(matrix, cmap=SEQUENTIAL, vmin=0, vmax=1, interpolation="nearest")
        ax.set_title(title)
        ax.set_xticks([0, 21], ["Low", "High"])
        ax.set_yticks([0, 21], ["Low", "High"])
        ax.tick_params(length=0)
    fig.colorbar(tiles, ax=list(axes[:2]), location="bottom", shrink=.8, aspect=35,
                 ticks=[0, .5, 1], label="Predicted similarity  ·  listeners sorted by score")
    ax = axes[2]
    ax.axvline(0, lw=.8, color="#aab8b8")
    ax.axhline(0, lw=.8, color="#aab8b8")
    ax.scatter(table["NN_r"], table["AnnaK_r"], s=16, color="#257c83", alpha=.62, linewidth=0)
    for label, offset in [(187, (-41, -3)), (48, (-10, 12))]:
        row = table[table["ROI"] == label][0]
        point = (row["NN_r"], row["AnnaK_r"])
        ax.scatter(*point, color=ACCENT, s=27)
        ax.annotate(str(label), point, offset, textcoords="offset points", weight="bold")
    ax.set(xlabel="NN fit (r)", ylabel="AnnaK fit (r)", title=f"{len(table)} parcels")
    save(fig, out, "rsa_paranoia.png")


def thresholds(work, out):
    atlas = nib.as_closest_canonical(nib.load(work / "shen_2mm_268_parcellation.nii.gz"))
    original = nib.load(work / "results/paranoia_story_runs+tlrc.HEAD")
    labels = original.header.get_volume_labels()
    data = nib.as_closest_canonical(original).get_fdata()
    parcels = atlas.get_fdata()
    k = (parcels == 187).sum(axis=(0, 1)).argmax()
    z_mm = nib.affines.apply_affine(atlas.affine, [0, 0, k])[2]
    slice_labels = parcels[:, :, k].T
    effect = data[:, :, k, labels.index("AnnaK_r")].T
    roi = slice_labels == 187
    local = data[:, :, k, labels.index("AnnaK_Z")].T
    spatial = data[:, :, k, labels.index("AnnaK_ZFWE")].T
    ys, xs = np.where(slice_labels)
    fig, axes = plt.subplots(1, 3, figsize=(8.6, 2.9), layout="constrained")
    for ax, title, show in zip(axes, ["All effects", "Local  |Z| ≥ 1.96", "Spatial  |ZFWE| ≥ 1.96"],
                               [slice_labels > 0, np.abs(local) >= 1.96, np.abs(spatial) >= 1.96]):
        ax.imshow(slice_labels > 0, cmap="Greys", vmin=-.01, vmax=5, origin="lower")
        tile = np.ma.masked_where(~show, effect)
        artist = ax.imshow(tile, origin="lower", cmap=DIVERGING, vmin=-.45, vmax=.45,
                           interpolation="nearest")
        ax.set_title(title)
        ax.set(xlim=(xs.min() - 5, xs.max() + 5), ylim=(ys.min() - 5, ys.max() + 5))
        ax.set_axis_off()
    y, x = np.argwhere(roi).mean(axis=0)
    axes[0].annotate("187", xy=(x, y), xytext=(xs.min(), ys.min()), weight="bold",
                     arrowprops=dict(arrowstyle="->", color=INK))
    fig.colorbar(artist, ax=axes, location="bottom", shrink=.52, aspect=40,
                 label=f"AnnaK fit (r)   ·   axial z = {z_mm:g} mm", ticks=[-.45, 0, .45])
    save(fig, out, "rsa_thresholds.png")


def subject_distances(work, subject):
    """Reconstruct a subject's crossnobis matrix for the tutorial's uncensored block design."""
    mask = np.squeeze(nib.load(work / "derived/haxby_occipital.nii.gz").get_fdata()) > 0
    box = tuple(slice(i.min(), i.max() + 1) for i in np.where(mask))
    directory = work / f"derived/preproc/{subject}.results"

    def data_and_labels(kind):
        image = nib.load(directory / f"{kind}.{subject}_REML+tlrc.HEAD")
        return np.asarray(image.dataobj[box + (slice(None),)])[mask[box]].T, image.header

    betas, header = data_and_labels("stats")
    residuals, _ = data_and_labels("errts")
    with (directory / "X.xmat.1D").open() as design:
        starts = next(line for line in design if line.startswith("#  RunStart"))
    starts = np.fromstring(starts.split('"')[1], sep=",", dtype=int)
    runs = np.split(residuals.astype(float), starts[1:])
    centered = np.concatenate([r - r.mean(axis=0) for r in runs])
    precision = LedoitWolf(assume_centered=True).fit(centered).precision_
    labels = header.get_volume_labels()
    patterns = np.array([[betas[labels.index(f"{c}#{r}_Coef")] for c in CONDITIONS]
                         for r in range(len(runs))])
    matrix = np.zeros((len(CONDITIONS), len(CONDITIONS)))
    for i, j in combinations(range(len(CONDITIONS)), 2):
        delta = patterns[:, i] - patterns[:, j]
        products = delta @ precision @ delta.T
        distinct = products[~np.eye(len(runs), dtype=bool)]
        matrix[i, j] = matrix[j, i] = distinct.mean() / delta.shape[1]
    return matrix


def haxby_geometry(work, out):
    model = np.loadtxt(work / "results/haxby_models_model_CategoryGroup.1D")
    matrix = subject_distances(work, "sub-1")
    labels = [*CONDITIONS[:-1], "scrambled"]
    fig, axes = plt.subplots(1, 2, figsize=(7.9, 3.8), layout="constrained")
    for ax, values, title, cmap, limits, units in [
        (axes[0], model, "CategoryGroup prediction", SEQUENTIAL, (0, 1), "Predicted distance"),
        (axes[1], matrix, "Measured distances  ·  sub-1", DIVERGING,
         (-abs(matrix).max(), abs(matrix).max()), "Crossnobis distance")]:
        tiles = triangle(ax, values, labels, title, cmap, limits)
        bar = fig.colorbar(tiles, ax=ax, location="bottom", shrink=.86, aspect=33, label=units)
        if ax is axes[0]:
            bar.set_ticks([0, 1], labels=["0  within", "1  between"])
    save(fig, out, "rsa_haxby_rdm.png")


def haxby_map(work, out):
    dataset = nib.load(work / "results/haxby_crossnobis_searchlight+tlrc.HEAD")
    labels = dataset.header.get_volume_labels()
    effect = np.asarray(dataset.dataobj[..., labels.index("CategoryGroup_r")])
    brain = np.squeeze(nib.load(work / "derived/haxby_group_mask+tlrc.HEAD").get_fdata()) > 0
    table = rsa_table(work / "results/haxby_crossnobis_searchlight.rsa.1D")
    # Searchlight ROI IDs are AFNI voxel indices (i fastest).
    passed = np.zeros(effect.size, dtype=bool)
    passed[table["ROI"][table["CategoryGroup_pfwe"] <= .05]] = True
    passed = passed.reshape(effect.shape, order="F")
    anatomy = nib.load(work / "derived/preproc/sub-1.results/anat_final.sub-1+tlrc.HEAD")
    from nibabel.processing import resample_from_to
    underlay = resample_from_to(nib.funcs.squeeze_image(anatomy),
                                (effect.shape, dataset.affine), order=1).get_fdata()
    hi = np.percentile(underlay[brain], 98)
    scale = np.ceil(10 * np.abs(effect[brain]).max()) / 10
    norm = Normalize(-scale, scale)
    fig, axes = plt.subplots(2, 3, figsize=(8.4, 4.9), layout="constrained")
    for col, k in enumerate([17, 21, 25]):
        z = nib.affines.apply_affine(dataset.affine, [0, 0, k])[2]
        axes[0, col].set_title(f"z = {z:g} mm")
        for row, keep in enumerate([brain, brain & passed]):
            ax = axes[row, col]
            ax.imshow(underlay[:, :, k].T, origin="lower", cmap="gray", vmin=0, vmax=hi)
            tile = np.ma.masked_where(~keep[:, :, k], effect[:, :, k])
            artist = ax.imshow(tile.T, origin="lower", cmap=DIVERGING, norm=norm,
                               interpolation="nearest", alpha=.9)
            ax.set(xlim=(3, 51), ylim=(7, 59), xticks=[], yticks=[])
            if col == 0:
                ax.set_ylabel(["All centers", "FWE p ≤ 0.05"][row], weight="bold")
    fig.colorbar(artist, ax=axes, location="bottom", shrink=.62, aspect=43,
                 label="CategoryGroup fit (r)")
    save(fig, out, "rsa_haxby_map.png")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    parser.add_argument("--output", type=Path, default=Path.cwd())
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    concepts(args.output)
    story(args.work, args.output)
    thresholds(args.work, args.output)
    haxby_geometry(args.work, args.output)
    haxby_map(args.work, args.output)


if __name__ == "__main__":
    main()
