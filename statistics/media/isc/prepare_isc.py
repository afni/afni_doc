"""Prepare the cropped Paranoia time series and unique Fisher-z pairs for 3dISC."""

import argparse
import csv
from itertools import combinations
from pathlib import Path
from statistics import median
import subprocess


def run(*args, **kwargs):
    return subprocess.run([str(a) for a in args], check=True, **kwargs)


def info(*args):
    return run("3dinfo", *args, capture_output=True, text=True).stdout.split()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path, help="Paranoia dataset directory containing participants.tsv")
    parser.add_argument("output", type=Path, help="A new working directory")
    args = parser.parse_args()

    # The GIN DataLad clone stores the runs under fmriprep/. The earlier
    # Hugging Face mirror stores the same runs under derivatives/fmriprep/.
    fmriprep = args.data / "fmriprep"
    if not fmriprep.is_dir():
        fmriprep = args.data / "derivatives" / "fmriprep"
    if not fmriprep.is_dir():
        parser.error(f"Expected fmriprep/ or derivatives/fmriprep/ in {args.data}")

    # Keep listeners in ID order so pair filenames and table rows are
    # reproducible. The median score (18.5 here) gives 11 listeners per group.
    with (args.data / "participants.tsv").open() as stream:
        people = sorted(csv.DictReader(stream, delimiter="\t"), key=lambda p: p["participant_id"])
    scores = [float(p["gptsa_score"]) for p in people]
    cutoff = median(scores)
    if len(set(p["participant_id"] for p in people)) != 22 or len(people) != 22:
        raise ValueError("This example expects the 22 distinct Paranoia participants.")
    if cutoff in scores:
        raise ValueError("The published sample has no ties at the median.")

    output = args.output
    output.mkdir(parents=True, exist_ok=False)
    for subdir in ["time", "pairs"]:
        (output / subdir).mkdir()

    def source(subject, run_id):
        return (fmriprep / subject / "func" /
                f"{subject}_denoise_smooth6mm_task-story_run-{run_id}_"
                "space-MNI152NLin2009cAsym_desc-preproc_bold.nii.gz")

    # Use the first listener's run 1 as the reference grid. The anatomical
    # target is a 4-mm-radius sphere in left temporal cortex. With -orient LPI,
    # the input coordinates in mm increase toward right, anterior and superior.
    master = source(people[0]["participant_id"], 1)
    coords = output / "center.1D"
    coords.write_text("-52 -20 8\n")
    run("3dUndump", "-master", master, "-xyz", "-orient", "LPI", "-srad", 4,
        "-prefix", output / "sphere.nii.gz", coords)
    # Trim the empty space around the sphere to keep the demo small. The
    # cropped mask defines both the box for the time series and the voxels
    # that 3dISC will fit inside that box.
    mask = output / "mask.nii.gz"
    run("3dAutobox", "-noclust", "-prefix", mask, output / "sphere.nii.gz")

    rows = []
    for p, score in zip(people, scores):
        subject = p["participant_id"]
        pieces = []
        for i, length in enumerate([526, 452, 332], start=1):
            src = source(subject, i)
            # ISC pairs the same voxel and story time across listeners.
            # 3dinfo reports one grid-match flag per input. The run lengths
            # and 1-second TR are specific to these prepared Paranoia runs.
            if info("-same_grid", master, src) != ["1", "1"]:
                raise ValueError(f"Unexpected grid for {src}")
            if int(info("-nt", src)[0]) != length or float(info("-tr", src)[0]) != 1.0:
                raise ValueError(f"Unexpected run length or TR for {src}")
            # Crop spatially to the mask's box, keeping every time point.
            piece = output / "time" / f"{subject}_r{i}.nii.gz"
            run("3dZeropad", "-master", mask, "-prefix", piece, src)
            pieces.append(piece)
        # Join runs 1, 2 and 3 in story order. The whole-story correlation
        # pools all 1,310 time points, so a longer run contributes more samples.
        path = Path("time") / f"{subject}.nii.gz"
        run("3dTcat", "-prefix", output / path, *pieces)
        rows.append((subject, "high" if score > cutoff else "low", path))

    # 3dInSync reads one time series per listener. Both tables use paths
    # relative to the output directory, where the walkthrough runs the models.
    with (output / "subjects.tsv").open("w") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(["Subj", "Group", "InputFile"])
        writer.writerows(rows)

    with (output / "pairs.tsv").open("w") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(["Subj1", "Subj2", "PairType", "InputFile"])
        # Each unordered pair contributes one map (22 choose 2 = 231).
        # Keep both listener IDs so 3dISC can model the dependence between
        # pairs that share a listener.
        for (a, ga, fa), (b, gb, fb) in combinations(rows, 2):
            # Sorting gives every mixed pair the same high__low model level.
            pair_type = "__".join(sorted([ga, gb]))
            target = Path("pairs") / f"{a}_{b}.nii"
            # Correlate the two listeners' time series at each voxel.
            # -polort -1 skips further detrending of the denoised runs.
            # -Fisher stores atanh(r), the effect estimate passed to 3dISC.
            run("3dTcorrelate", "-pearson", "-polort", -1, "-Fisher",
                "-prefix", output / target, output / fa, output / fb)
            writer.writerow([a, b, pair_type, target])
    print(f"Prepared {len(rows)} listeners, 231 pair maps, score median {cutoff:g}.")


if __name__ == "__main__":
    main()
