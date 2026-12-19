.. _stats_rsa:

Representational similarity analysis (RSA)
==========================================

Do face and cat images evoke similar patterns of activity? Do two people
who hear the same story respond more similarly when their behavioral scores
are close? Representational similarity analysis (RSA) turns each of these
questions into a prediction about **pairs**. A model specifies which pairs
should look alike. ``3dRSA`` measures the relationships in the imaging data
and tests how well they follow that prediction. `Kriegeskorte et al. (2008)`_

.. contents::
   :local:
   :depth: 2

What goes on the axes?
----------------------

In **classic RSA**, both axes list the experimental conditions. Read the
top row of the figure from left to right. Take the face and cat patterns
across the same four voxels and measure the distance between them. Write
that number into the face–cat cell of the representational dissimilarity
matrix (RDM). The model assigns that pair a small distance because both
conditions depict animate things. Large neural distances mean the two
patterns differ. Each participant has their own neural RDM.

In **intersubject RSA** (IS-RSA), both axes list people. Follow listeners A
and B along the bottom row. At the same brain location, correlate their
responses across the story. Write that correlation into cell A–B. A
behavioral model supplies a prediction for the same cell. Here a larger
number means greater similarity. All listeners contribute to one neural
matrix per location.

.. figure:: media/rsa/rsa_pairs.png
   :width: 100%
   :alt: Synthetic condition patterns and listener time courses lead to two different matrices. Orange markings trace face and cat, or listeners A and B, into the corresponding neural and model cells.

   Two ways to build a matrix, illustrated with synthetic data. Above,
   face and cat have a Euclidean distance of 0.2 across four voxels and a
   predicted within-group distance of zero. Below, A and B have similar
   time courses and adjacent behavioral ranks. Only the distinct pairs are
   shown. The other triangle repeats them, and the diagonal compares each
   item with itself.

How does a matrix become a model fit?
-------------------------------------

Four items give six unique pairs. Read those six cells from each matrix
in the same order and compare the two lists. A positive fit means that
pairs the model places farther apart tend to lie farther apart in the
neural RDM, or, for a similarity model, that pairs predicted to be alike
have more similar responses.

There are two correlations in the story example. **Pearson correlation
across time** supplies one entry for each listener pair. **Spearman
correlation across pairs** supplies one model fit for the parcel. The
latter has 231 entries for 22 listeners, but each listener occurs in 21
entries. An ordinary correlation test treating those entries as independent
would overstate the evidence. For the story, we shuffle listener identities,
moving the corresponding rows and columns together. For the visual task, we
obtain one fit per person and test the average across people by sign flips.

Choosing common ``3dRSA`` options
---------------------------------

.. list-table::
   :header-rows: 1
   :widths: 22 40 38

   * - Decision
     - Options
     - What one result represents
   * - Who or what forms a pair?
     - ``-mode IS-RSA -featuretype mean`` with ``-dataTableFile``
     - A listener's mean ROI time course compared with another listener's.
       Use ``-run_column`` when each listener has multiple story files.
   * - How are repeated conditions measured?
     - ``-mode RSA -xmatTable`` and ``-noise_norm shrinkage``
     - A distance between two conditions estimated across independent runs.
       ``-runwiseTable`` accepts explicit run-specific pattern selections.
   * - What does the model predict?
     - ``-model`` builds a matrix from a table column. ``-model_mat``
       reads a supplied matrix. ``-model_groups`` builds one from named groups.
     - Check the item order and whether large values denote distance or
       similarity. In ROI mode, ``-save_rdm PREFIX`` writes the generated
       model matrices for inspection.
   * - How is model agreement measured?
     - ``-metric spearman`` or ``-metric rhoa``
     - Both compare ranks across pairs. ``rhoa`` averages over possible
       orderings within ties, useful for models predicting only a few
       distinct distances.
   * - What is a location?
     - ``-mask`` alone for labeled parcels, or ``-mask`` with
       ``-searchlight 'SPHERE(6)'``
     - One fit per parcel, or a fit at each center using the voxels within
       a 6-mm radius. A binary ROI mask yields one fit.
   * - What is the null distribution?
     - ``-null labels`` for IS-RSA, ``-classic_null subjects`` for the
       classic group test, ``-nperm`` and ``-seed``
     - The same draw is used at every location, preserving spatial
       dependence for map-wide inference.

The commands below use Bash, with paths relative to a common working directory.
They were run with AFNI 26.3.16 on the prepared imaging data. Use ``3dRSA
-help`` to check the options in your installation.

.. _rsa_paranoia:

Paranoia walkthrough · Which listeners respond similarly?
---------------------------------------------------------

Twenty-two participants listened to the same ambiguous social narrative
in three segments. Each has a Green Paranoid Thoughts Scale score
(``gptsa_score``). Consider two pairs of listeners with adjacent ranks, one
near the bottom of the scale and one near the top. The **nearest-neighbor
model (NN)** predicts high similarity for both pairs. The **Anna Karenina
model (AnnaK)** predicts greater similarity for the higher-ranked pair
because its prediction increases with the pair's mean rank. We can test
both hypotheses using all 22 scores. `Finn et al. (2018)`_

Prepare the runs and participant table
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Use the full-volume story runs and ``participants.tsv`` from the
:ref:`Paranoia data download in the ISC walkthrough <isc_paranoia_download>`.
The DataLad clone has a top-level ``fmriprep/`` directory. The commands
also accept an earlier download with ``derivatives/fmriprep/``.
Start in the directory containing ``paranoia_data/``. For this parcel
analysis, also download the Volume file from the `Shen 268-parcel atlas`_
page and place ``shen_2mm_268_parcellation.nii.gz`` alongside ``paranoia_data/``.

.. code-block:: bash

   mkdir -p derived results
   fmriprep=paranoia_data/fmriprep
   if [ ! -d "$fmriprep" ]; then
       fmriprep=paranoia_data/derivatives/fmriprep
   fi
   awk -F '\t' -v root="$fmriprep" '
       NR == 1 {
           for (i = 1; i <= NF; i++) col[$i] = i
           if (!col["participant_id"] || !col["gptsa_score"]) exit 1
           print "Subj Run gptsa_score InputFile"
           next
       }
       {
           id = $(col["participant_id"])
           score = $(col["gptsa_score"])
           for (run = 1; run <= 3; run++) {
               dir = root "/" id "/func/"
               file = id "_denoise_smooth6mm_task-story_run-" run \
                      "_space-MNI152NLin2009cAsym_desc-preproc_bold.nii.gz"
               print id, run, score, dir file
           }
       }' paranoia_data/participants.tsv > derived/paranoia_runs.txt

Each row identifies a listener and a segment. For instance, the three
rows for ``sub-tb2994`` have runs 1, 2, and 3 and the same score, 22.
Check for 66 data rows and for 526, 452, and 332 TRs in the corresponding
segments of every listener. The atlas and BOLD data must share a voxel
grid and be anatomically aligned. For a quick first-file check, the two
values printed by ``-same_grid`` should both be 1.

.. code-block:: bash

   wc -l derived/paranoia_runs.txt          # 67, including the header
   first_run=$(awk 'NR == 2 {print $4}' derived/paranoia_runs.txt)
   3dinfo -same_grid shen_2mm_268_parcellation.nii.gz "$first_run"

Fit the two behavioral models
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: bash

   3dRSA -mode IS-RSA -featuretype mean \
         -mask shen_2mm_268_parcellation.nii.gz \
         -dataTableFile derived/paranoia_runs.txt \
         -run_column Run -run_analysis concatenate -run_normalize none \
         -model NN gptsa_score:nn -model AnnaK gptsa_score:annak \
         -metric spearman -null labels -nperm 5000 -seed 20260830 \
         -save_rdm results/story -prefix results/paranoia_story_runs

For one parcel, average the voxels at each TR. Join the three segments in
story order to give each listener a 1,310-point vector. Correlate the 22
vectors pairwise, then compare the upper triangle with each behavioral
model. ``-run_normalize none`` preserves the input levels and scales across
the segment boundaries. The native multi-run default, ``zscore``, standardizes
each run first. With concatenation, longer segments supply more observations.
Use ``-run_analysis separate`` to inspect segment-specific model fits and
their equal-weight mean.

.. figure:: media/rsa/rsa_paranoia.png
   :width: 100%
   :alt: Behavior-model matrices sorted by score show a diagonal band for nearest neighbor and high similarity in the high-score corner for Anna Karenina. Each point in the scatterplot is one parcel's two measured fits.

   The same 22 listeners appear in both matrices. Darker cells predict
   greater similarity. Sorting by score reveals where the hypotheses
   differ. At right, parcel 48 has the largest NN fit and parcel 187 the
   largest AnnaK fit. The scatterplot displays effect sizes.

Open ``results/paranoia_story_runs.rsa.1D``. At parcel 187 the AnnaK fit
is 0.452. Its local permutation p is 0.0072, its Benjamini–Hochberg
FDR-adjusted q is 0.683, and its spatial family-wise p is 0.0536. Across
the 268 parcels, 13 NN fits and 17 AnnaK fits have local p < 0.05. Neither
model has a parcel passing FDR or spatial FWE at 0.05. Each model has its
own spatial correction. Comparing NN and AnnaK directly requires a paired
comparison of model fits, available via ``-model_contrast``.

.. code-block:: bash

   awk '/^#ROI/ || $1 == 187' results/paranoia_story_runs.rsa.1D
   3dinfo -label results/paranoia_story_runs+tlrc

.. _rsa_thresholds:

Reading the overlay · local Z and spatial ZFWE
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

In AFNI, open ``results/paranoia_story_runs+tlrc`` as the overlay dataset
and choose **OLay = AnnaK_r**. This keeps color in units of model fit.
Select a **two-sided** threshold (both signs, absolute Z), with magnitude
1.96, corresponding to p about 0.05. Change only the **Thr** selector.

.. list-table::
   :header-rows: 1
   :widths: 19 43 38

   * - Thr
     - Which null answers the question?
     - What happens in parcel 187?
   * - ``AnnaK_Z``
     - Compare this parcel's fit with the permuted fits at this parcel.
       The signed Z encodes the local ``AnnaK_p``.
     - Z = 2.69. The parcel appears at the uncorrected threshold.
   * - ``AnnaK_ZFWE``
     - On each permutation, retain the largest absolute statistic over
       **all 268 parcels**. Compare this parcel's statistic with those
       maxima. The signed Z encodes ``AnnaK_pfwe``.
     - ZFWE = 1.93. The parcel falls below the same threshold.

The numerical Z cutoff is the same in both views. The probability encoded
by the threshold sub-brick changes. For these two-sided tests the sign
tracks the direction of the fit and the magnitude is the standard-normal
equivalent of the permutation p. These Z values measure evidence. The
effect stays at 0.452 in both views. To apply FDR, read the model's
``_q`` column in the table.

.. figure:: media/rsa/rsa_thresholds.png
   :width: 100%
   :alt: A single axial slice of AnnaK effect sizes. Parcel 187 is colored on the unthresholded and locally thresholded maps. Only the gray atlas footprint remains with spatial FWE correction.

   The color scale and slice stay fixed. Gray is the footprint of the atlas
   on this slice. Parcel 187 survives the local threshold in the middle panel.
   Across the whole atlas, 17 parcels pass the local threshold and zero pass
   the spatial FWE threshold on the right.

.. _rsa_haxby:

Haxby walkthrough · Do category patterns recur across runs?
------------------------------------------------------------

In the `Haxby object-viewing experiment`_, each run contains eight categories.
Each category appears in one 24-second block made up of 12 image presentations.
Our matrix now has eight **categories** on each axis and 28 unique distances.
The **runs** give us independent estimates of each category's spatial
pattern. `OpenNeuro ds000105, version 3.0.0`_

.. _rsa_haxby_download:

Download the Haxby data
~~~~~~~~~~~~~~~~~~~~~~~

Clone the OpenNeuro dataset with DataLad and select the version used for
both RSA and MVPA. If you already have this version in ``haxby_data/``,
continue with the file selection. For installation commands, see the
:ref:`DataLad setup in the ISC walkthrough <isc_paranoia_download>`.

.. code-block:: bash

   datalad clone https://github.com/OpenNeuroDatasets/ds000105.git haxby_data
   git -C haxby_data checkout 3.0.0

For the five-participant RSA analysis, fetch the anatomical images, BOLD
runs, and event files for subjects 1–5.

.. code-block:: bash

   (cd haxby_data && datalad get sub-[1-5]/anat/* sub-[1-5]/func/*)

Estimate one pattern per category per run
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Download :download:`prepare_haxby.sh <media/rsa/prepare_haxby.sh>` into the
working directory. It converts the BIDS events with ``timing_tool.py``,
retains the first onset of each category block, and passes eight timing
files to ``afni_proc.py``. Individual modulation (``IM``) with
``BLOCK(24,1)`` estimates one coefficient per block. For example,
``face#0_Coef`` and ``face#1_Coef`` estimate the face responses in runs
1 and 2. A face coefficient pooled over all runs would lose this partition.

The script aligns the data to a common template, fits motion regressors
per run, and uses ``3dREMLfit`` to produce the coefficient and residual
datasets. This recipe omits an explicit blur block and temporal censoring.
Inspect the APQC alignment, relative-flip check, EPI coverage, and motion
before including each participant. This legacy dataset has an `orientation
notice`_. The generic skull-strip/template alignment failed for ``sub-6``
in this workflow, so the demonstration uses subjects 1–5. The orientation
uncertainty limits hemispheric interpretation.

.. code-block:: bash

   (set -e
    for sub in sub-{1..5}; do bash prepare_haxby.sh "$sub"; done)

Once the five fits have finished and you have reviewed their QC, assemble
the subject table and intersect the coverage masks.

.. code-block:: bash

   mkdir -p results
   {
       echo "Subj Xmat InputFile ResidFile"
       for sub in sub-{1..5}; do
           dir=derived/preproc/$sub.results
           echo "$sub $dir/X.xmat.1D $dir/stats.${sub}_REML+tlrc $dir/errts.${sub}_REML+tlrc"
       done
   } > derived/haxby_xmat_table.txt

   3dmask_tool -input derived/preproc/sub-[1-5].results/mask_epi_anat.sub-[1-5]+tlrc.HEAD \
               -frac 1.0 -prefix derived/haxby_group_mask

The table has one row per subject. ``-xmatTable`` reads condition labels,
run boundaries, and censoring from the design matrix and finds the matching
``*_Coef`` sub-bricks. It uses whole statistics and full-timeline residual
datasets. Subjects 1–4 contribute 12 runs each, and subject 5 contributes
11, for 59 subject-runs. The group mask includes only voxels with coverage
in all five participants.

Build distances and inspect the models in one ROI
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

For face versus house, subtract the house pattern from the face pattern
within each run. The residuals tell us which voxels are noisy and which
fluctuate together. ``-noise_norm shrinkage`` estimates that covariance
and uses it to whiten the differences. Take the dot product of the whitened
differences from **different** runs, then average across run pairs and
scale by the voxel count. This cross-validated Mahalanobis distance
(**crossnobis**) has an expected value of zero when the true patterns
coincide. Individual estimates can be negative. Retain their signs.
`Walther et al. (2016)`_

Start with a small occipital sphere defined by coordinates so its
selection is independent of the model fits. The center is in MNI space
with positive coordinates toward right, anterior, and superior. The
6-mm sphere contains 11 voxels after intersection with common coverage.

.. code-block:: bash

   echo '-17.5 -84.5 -3' > derived/occipital_xyz.1D
   3dUndump -master derived/haxby_group_mask+tlrc -mask derived/haxby_group_mask+tlrc \
            -xyz -orient LPI -srad 6 -prefix derived/haxby_occipital.nii.gz \
            derived/occipital_xyz.1D

   haxby_options=(
       -mode RSA -xmatTable derived/haxby_xmat_table.txt
       -xmat_stims_group animate face,cat
       -xmat_stims_group inanimate bottle,chair,house,scissors,shoe
       -xmat_stims_group scrambled scrambledpix
       -xmat_stims_group tools scissors,shoe
       -xmat_stims_group places chair,house
       -model_groups CategoryGroup animate,inanimate,scrambled
       -contrast ToolsVsPlaces 'SYM: +tools -places'
       -noise_norm shrinkage -metric rhoa -classic_null subjects
       -nperm 10000 -seed 20261023
   )
   3dRSA "${haxby_options[@]}" -mask derived/haxby_occipital.nii.gz \
         -save_rdm results/haxby_models -prefix results/haxby_occipital

**CategoryGroup** predicts distance 0 for the 11 within-group pairs and
1 for the 17 between-group pairs. Scrambled images form their own group.
**ToolsVsPlaces** illustrates a narrower hypothesis using the two example
sets (scissors, shoe) and (chair, house). Two within-set and four
between-set pairs enter the fit. Inspect
``results/haxby_models_model_ToolsVsPlaces.1D``. A dot means that pair
is omitted. Here ``-contrast`` constructs a model from condition groups.
The ordering of both matrices follows ``StimLabels`` in the X-matrix.

.. figure:: media/rsa/rsa_haxby_rdm.png
   :width: 100%
   :alt: Upper triangles of the eight-category model and sub-1's measured crossnobis distances in the occipital sphere, with matching category order.

   A model predicts the ordering of distances, so its scale can differ
   from the neural scale. Left, the model assigns face–cat to the
   within-group class. Right, the measured distances are reconstructed
   from sub-1's 12 runs in this ROI. ``3dRSA`` compares the triangles
   separately for each subject before combining the five fits.

The face–cat distance for sub-1 is 0.071, although the model predicts
a relatively small distance for this pair. The full set of 28 pairs
determines the fit. Across subjects, this ROI's CategoryGroup fit is
−0.083 (permutation p = 0.4375). It provides little evidence for the
predicted ordering at this location.

Move the same analysis through the brain
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: bash

   3dRSA "${haxby_options[@]}" -mask derived/haxby_group_mask+tlrc \
         -searchlight 'SPHERE(6)' -prefix results/haxby_crossnobis_searchlight

At each of 26,473 centers, ``3dRSA`` builds one RDM per subject and
compares it with each model using ``rhoa``. The group ``_r`` is the
Fisher average of the five subject fits. This Fisher transformation
is an averaging step. The threshold sub-bricks described
:ref:`above <rsa_thresholds>` derive their Z values from permutation
probabilities. The null flips the signs of
the subject fits in Fisher-z units. Five people allow only 32 sign
patterns, so the program exhausts them even though 10,000 draws were
requested. Opposite sign patterns have the same absolute statistic.
The smallest attainable two-sided p is 2/32 = 0.0625 in this example.

.. figure:: media/rsa/rsa_haxby_map.png
   :width: 100%
   :alt: Three axial slices of the unthresholded CategoryGroup fit map above the same slices with spatial FWE p at most 0.05. Anatomy alone remains in the thresholded row.

   The same CategoryGroup effect displayed two ways over the aligned
   anatomy of sub-1. Across the full search mask, fits range from −0.276
   to 0.585. The smallest spatial FWE p is 0.3125. At a corrected threshold
   of 0.05 the lower row therefore shows only the anatomical underlay.

Spatial smoothing and cluster inference
---------------------------------------

**Choose the spatial scale before fitting.** The Paranoia derivatives
already have 6-mm smoothing. Smoothing mixes signal across parcel
boundaries before the mean time courses are formed. All voxels painted
with a parcel's result represent **one** test. A cluster count on this
painted volume would largely reflect parcel sizes and which labels touch.

In Haxby, smoothing the first-level patterns would change the distances
being modeled and could attenuate fine spatial structure. Even with no
explicit blur, resampling contributes spatial dependence, and neighboring
6-mm-radius searchlights share many of the same voxels. The radius specifies
which voxels make a pattern. The resulting spatial autocorrelation depends
on the data and the estimator. The built-in max-statistic test preserves
this overlap by applying the *same subject sign flips* across all centers
in each draw. For inference on individual centers, use the model's
``_ZFWE`` map at the desired family p-value. Smoothing a statistical map
afterward changes its calibration.

**Could I use 3dClustSim?** Cluster-extent inference asks how large
a connected cluster could arise anywhere under the null after applying
a prespecified local threshold. The supplied ``3dRSA`` outputs support
inference on parcels or searchlight centers directly. Cluster extent
requires a separate null distribution.

* **Parcels.** Use the spatial correction over parcel labels. Painting a
  single parcel result into hundreds of voxels gives no additional evidence.
* **Searchlights.** A cluster analysis needs null maps with the spatial
  dependence of the *RSA statistic*. An input blur width, a searchlight
  radius, or an autocorrelation estimate from first-level GLM residuals
  alone cannot establish that. ``3dClustSim -acf`` simulates a specified
  spatial noise model. Its adequacy for the searchlight statistic would
  need independent validation.
* **If cluster extent is the planned target**, one route is to generate
  full null searchlight maps by repeating the RSA analysis with synchronized
  valid relabelings. For each draw, apply the same analysis mask, local
  cluster-forming cutoff, sidedness, and neighbor definition as for the
  observed map. Retain the largest null cluster to calibrate the observed
  extents. ``3dClustSim -inset`` can take externally generated null volumes
  when they are on the Z scale expected by its p thresholds. The ordinary
  RSA output bucket contains only observed summary and inference maps.
  The 32 sign patterns here also limit the two-sided test before any
  cluster step. Apply a cluster-extent procedure to the locally thresholded
  statistic. The ``_ZFWE`` map already controls spatial family-wise error.
  `3dClustSim help`_ · `3dFWHMx help`_

To reproduce the figures, download :download:`plot_rsa.py <media/rsa/plot_rsa.py>`
and run ``python plot_rsa.py .`` from the working directory after both
walkthroughs. Plotting uses NumPy, SciPy, Matplotlib, NiBabel, and
scikit-learn. The Haxby figure script uses the uncensored design prepared
above. If your question asks how well a category can be predicted in a
held-out run, see :ref:`stats_mvpa`.

.. _Kriegeskorte et al. (2008): https://www.frontiersin.org/journals/systems-neuroscience/articles/10.3389/neuro.06.004.2008/full
.. _Finn et al. (2018): https://www.nature.com/articles/s41467-018-04387-2
.. _Shen 268-parcel atlas: https://neurovault.org/images/395091/
.. _Haxby object-viewing experiment: https://pubmed.ncbi.nlm.nih.gov/11577229/
.. _OpenNeuro ds000105, version 3.0.0: https://github.com/OpenNeuroDatasets/ds000105/tree/3.0.0
.. _orientation notice: https://legacy.openfmri.org/dataset-orientation-issues/
.. _Walther et al. (2016): https://pubmed.ncbi.nlm.nih.gov/26707889/
.. _3dClustSim help: https://afni.nimh.nih.gov/pub/dist/doc/program_help/3dClustSim.html
.. _3dFWHMx help: https://afni.nimh.nih.gov/pub/dist/doc/program_help/3dFWHMx.html
