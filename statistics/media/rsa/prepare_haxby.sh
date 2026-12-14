#!/usr/bin/env bash
# Build and run the first-level model for one Haxby participant.
# From the directory containing haxby_data, run: bash prepare_haxby.sh sub-1
set -euo pipefail
sub=${1:?Supply a subject ID such as sub-1}
timing_dir=derived/timing/$sub
mkdir -p "$timing_dir" derived/preproc
if [[ -e derived/preproc/$sub.results ]]; then
    echo "Found existing results for $sub. Use a fresh working directory for a new fit." >&2
    exit 1
fi

conditions=(face cat bottle chair house scissors shoe scrambledpix)
events=(haxby_data/"$sub"/func/"${sub}"_task-objectviewing_run-??_events.tsv)
bold=(haxby_data/"$sub"/func/"${sub}"_task-objectviewing_run-??_bold.nii.gz)
for i in "${!events[@]}"; do
    # Sorted, zero-padded run IDs must match between each timing row and EPI.
    if [[ ! -f ${events[i]} || ! -f ${bold[i]:-} || ${events[i]%_events.tsv} != "${bold[i]%_bold.nii.gz}" ]]; then
        echo "Missing or mismatched BOLD run for ${events[i]} in $sub." >&2
        exit 1
    fi
done
if [[ ${#events[@]} != "${#bold[@]}" ]]; then
    echo "Different numbers of BOLD runs and event files for $sub." >&2
    exit 1
fi

timing_tool.py -multi_timing_ncol_tsv "${events[@]}" \
    -write_multi_timing "$timing_dir/$sub." -force_write_type simple
timing_files=()
for condition in "${conditions[@]}"; do
    block_file=$timing_dir/$sub.blocks.$condition.1D
    # In ds000105 each category has one block of 12 presentations per run.
    awk 'NF != 12 {exit 1} {print $1}' \
        "$timing_dir/$sub.times.$condition.txt" > "$block_file"
    timing_files+=("$block_file")
done

afni_proc.py -subj_id "$sub" \
    -script "derived/preproc/proc.$sub" -out_dir "derived/preproc/$sub.results" \
    -blocks despike tshift align tlrc volreg mask scale regress \
    -radial_correlate_blocks NONE \
    -copy_anat "haxby_data/$sub/anat/${sub}_T1w.nii.gz" -dsets "${bold[@]}" \
    -tcat_remove_first_trs 0 \
    -align_opts_aea -cost lpc+ZZ -giant_move -check_flip \
    -tlrc_base MNI152_2009_template_SSW.nii.gz -tlrc_NL_warp \
    -volreg_align_to MIN_OUTLIER -volreg_align_e2a -volreg_tlrc_warp \
    -mask_epi_anat yes \
    -regress_stim_times "${timing_files[@]}" -regress_stim_labels "${conditions[@]}" \
    -regress_stim_types IM -regress_local_times -regress_basis 'BLOCK(24,1)' \
    -regress_motion_per_run -regress_apply_mot_types demean deriv \
    -regress_opts_3dD -jobs 2 -regress_fout no -regress_3dD_stop \
    -regress_reml_exec -regress_run_clustsim no

tcsh -xef "derived/preproc/proc.$sub" 2>&1 | tee "derived/preproc/output.proc.$sub"
