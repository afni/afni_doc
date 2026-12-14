.. _stats_isc:

Intersubject correlation (ISC)
==============================

When two people hear the same story, do their BOLD responses rise and fall
together at the same points in the narrative? At a single voxel, correlate
their two time series across matched stimulus times. That gives one
**intersubject correlation** (ISC). Repeat for all listener pairs to ask
how much of the response is shared across a population.

Start with ``3dISC`` for most group analyses. Each listener
contributes to several correlations. The mixed-effects model represents that
dependence and lets you estimate population ISC, compare groups, or model a
quantitative predictor. The first walkthrough fits this model to a whole
story. The second adds ``3dInSync`` to ask *when* listeners track one another
most closely. It prepares the time windows and pair maps so you can fit the
same ``3dISC`` model to each part of the story. `Chen et al. (2017)`_

.. contents::
   :local:
   :depth: 2

How do two time series become one observation?
-----------------------------------------------

Choose the same anatomical location in each listener and line up the
stimulus clocks. Pair the signal in A at each time point with the signal
in B at that same time point, then compute Pearson's *r* across those
paired samples. The correlation is positive when above-average activity
in A tends to coincide with above-average activity in B. A near-zero *r* can occur
even when both people respond strongly, for example if their responses
occur at different times. Check stimulus onset, run order, anatomical
alignment, motion and common data coverage before interpreting an ISC.
When censoring, preserve the original time indices so that the retained
samples still correspond to the same moments. `Nastase et al. (2019)`_

.. figure:: media/isc/isc_pairs.png
   :width: 100%
   :alt: Four stacked listener traces from seconds 60 to 139 of run 1, beside six whole-story pair correlations. The three cells in row A all reuse A's time series.

   Four listeners at one left temporal voxel in the Paranoia dataset.
   The traces show an 80-second excerpt, scaled in each listener's
   whole-story standard deviation units. The matrix uses all 1,310 samples.
   A–B gives *r* = 0.08 and A–C gives *r* = 0.19. Those two cells
   reuse exactly the same A trace. The six cells contain the entire set
   of distinct pairs for these four people.

Why start with a mixed-effects model?
-------------------------------------

If listener A tracks the story especially closely, several cells in row A
may be high together. An ordinary one-sample *t*-test over all pair maps
would count those cells as independent observations. In a 22-person
sample this would treat 231 measurements as independent, even though
each person appears in 21 pairs.

At each voxel, ``3dISC`` fits the pair correlations on the **Fisher-z**
scale. For the simplest model, think of the response for listeners *i*
and *j* as

   atanh(r\ :sub:`ij`) = β\ :sub:`0` + u\ :sub:`i` + u\ :sub:`j` + ε\ :sub:`ij`.

The intercept summarizes synchrony in the population. The two listener
terms allow a person to contribute consistently higher or lower values
across their pairs. The residual describes variation left over for the
pair. Give AFNI each unordered pair once. ``3dISC`` handles the two possible
listener orders internally. Adding a fixed effect for pair type changes
the question to whether expected synchrony depends on who is paired with
whom. `3dISC program help`_

.. list-table:: Common choices in a 3dISC command
   :header-rows: 1
   :widths: 23 33 44

   * - Decision
     - Option
     - What to check
   * - Which pairs enter?
     - ``-dataTable @pairs.tsv``
     - Include ``Subj1``, ``Subj2``, predictors, and a final
       ``InputFile`` column. Include between-group pairs for the joint
       group model. Put the data-table option last.
   * - What scale are the inputs?
     - ``-r2z`` for raw Pearson *r*
     - Transform each pair map once. A ``3dTcorrelate -Fisher`` map and
       a ``3dInSync`` pair export already hold Fisher z.
   * - What should the model estimate?
     - ``-model`` and ``-gltCode``
     - Retain both listener random effects. Give each requested contrast
       a label and weights matching the fixed-effect design columns.
   * - Is a predictor quantitative?
     - ``-qVars``
     - Identify the numeric column and decide what its units and zero
       mean. Construct a pair predictor that keeps its meaning when
       listener order is reversed.
   * - Where should AFNI fit and save the model?
     - ``-mask``, ``-jobs``, ``-prefix``
     - Supply a common analysis mask, choose the number of worker
       processes, and name the output containing the estimates and *t*
       statistics.

.. _isc_paranoia:

Paranoia walkthrough · Fit the whole story with 3dISC
-----------------------------------------------------

Twenty-two listeners heard the same ambiguous social narrative in three
runs. We will estimate overall synchrony and then ask whether two listeners
with high Green Paranoid Thoughts Scale scores track each other more
closely than two listeners with low scores. To make the voxelwise fits fast
and easy to inspect, this example uses a 4-mm-radius sphere in left temporal
cortex centered at MNI (−52, −20, 8) mm in RAS coordinates. We chose the
location anatomically. The voxelwise examples report the center of the
sphere. The BOLD and ISC comparisons use the mean signal across its 33
voxels as one region of interest (ROI). `Finn et al. (2018)`_

.. _isc_paranoia_download:

Download the Paranoia data
~~~~~~~~~~~~~~~~~~~~~~~~~~

The ISC and RSA walkthroughs use the same preprocessed Paranoia dataset.
DataLad lets you list its files first and then fetch just the story runs
and participant scores. If ``datalad --version`` prints a version number,
skip ahead to `Download the story runs`_.

**macOS with Homebrew**

.. code-block:: bash

   brew install datalad

**Ubuntu or Debian with APT**

.. code-block:: bash

   sudo apt update
   sudo apt install datalad

For other systems, see the `DataLad installation guide`_.

.. _Download the story runs:

.. rubric:: Download the story runs

From your working directory, clone the `Paranoia DataLad dataset`_ on GIN.
The clone records the filenames and leaves the scan contents on the server.

.. code-block:: bash

   datalad clone https://gin.g-node.org/ljchang/Paranoia paranoia_data

Fetch the denoised, 6-mm-smoothed story runs and the 452-byte
``participants.tsv`` containing the listeners' scores. The pattern selects
66 NIfTI files (22 listeners × 3 runs), totaling **26.55 GB (24.72 GiB)**
compressed. The parentheses return you to your working directory afterward.

.. code-block:: bash

   (
       cd paranoia_data || exit 1
       runs=(fmriprep/sub-*/func/*_denoise_smooth6mm_task-story_run-[123]_space-MNI152NLin2009cAsym_desc-preproc_bold.nii.gz)
       echo "${#runs[@]} story runs"    # Expect 66
       datalad get participants.tsv "${runs[@]}"
   )

Keep ``paranoia_data/`` for the :ref:`Paranoia RSA walkthrough <rsa_paranoia>`,
which uses the same files.

Prepare aligned runs and pair maps
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Save :download:`prepare_isc.py <media/isc/prepare_isc.py>` alongside
``paranoia_data/``. These Bash examples use AFNI 26.3.16, an AFNI
installation with the R packages for ``3dISC``, and Python 3. The output
panels show selected lines from the :download:`terminal transcript for
the model runs <media/isc/isc_terminal.txt>`.

.. code-block:: bash

   python3 prepare_isc.py paranoia_data isc_demo
   cd isc_demo
   wc -l subjects.tsv pairs.tsv       # Counts include the header in each file.

.. rst-class:: program-output

.. literalinclude:: media/isc/isc_terminal.txt
   :language: text
   :caption: Program output · Input table sizes
   :lines: 2-4

The script checks the grid, TR (1 s), and run lengths (526, 452, and 332)
and concatenates the runs in stimulus order for each listener. It computes
one Pearson correlation across all 1,310 samples at each voxel. Thus each
time point contributes to the pooled estimate. If runs in your own data
have different baselines, address run effects during preprocessing before
computing a pooled correlation.

For example, this is the operation that creates the first map in
``pairs.tsv``. The script has already run it for each pair.

.. code-block:: bash

   3dTcorrelate -pearson -polort -1 -Fisher \
       -prefix pairs/sub-tb2994_sub-tb3132.nii \
       time/sub-tb2994.nii.gz time/sub-tb3132.nii.gz

Here ``-polort -1`` skips additional polynomial detrending of the prepared
signals. At the center voxel, the first output map holds 0.08318, the
Fisher transform of the A–B correlation in the opening figure. If you
already have whole-stimulus pair maps, begin here with your own table.

.. code-block:: text

   Subj1       Subj2       PairType     InputFile
   sub-tb2994  sub-tb3132  high__low    pairs/sub-tb2994_sub-tb3132.nii
   sub-tb2994  sub-tb3240  high__low    pairs/sub-tb2994_sub-tb3240.nii
   sub-tb2994  sub-tb3279  high__high   pairs/sub-tb2994_sub-tb3279.nii

Estimate population synchrony
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

First pool all listeners and fit an intercept with a random effect for
each member of the pair. Run the remaining commands inside ``isc_demo/``.

.. code-block:: bash

   3dISC -prefix pooled.nii -jobs 1 -mask mask.nii.gz \
       -model '1+(1|Subj1)+(1|Subj2)' -dataTable @pairs.tsv

   3dinfo -label pooled.nii
   3dmaskdump -mask mask.nii.gz pooled.nii | awk '$1==2 && $2==2 && $3==2'

.. rst-class:: program-output

.. literalinclude:: media/isc/isc_terminal.txt
   :language: text
   :caption: Program output · Pooled fit and center voxel
   :lines: 14,35,39,43,45-46,48,53

``ISC`` is the fitted intercept transformed back to Pearson *r*.
``ISC t`` tests a zero intercept. At voxel index (2, 2, 2) in this
cropped grid, population ISC is **0.106**, with **t(21) = 6.28**.
The degrees of freedom reflect the 22 listeners. In the AFNI viewer,
use ``ISC`` for the effect overlay and ``ISC t`` for the threshold.

Compare high–high and low–low pairs
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

For this illustration, the preparation script splits ``gptsa_score`` at
the sample median of 18.5. Eleven listeners fall on either side. The pair
table contains 55 high–high, 121 high–low, and 55 low–low pairs. The table
uses the same ``high__low`` label for both possible orders of a mixed pair.
The ``0+PairType`` model estimates a mean for each of the three pair types.
Check that the levels printed by ``3dISC`` are ``high__high high__low low__low``
in that order before assigning the contrast weights.

.. code-block:: bash

   3dISC -prefix groups.nii -jobs 1 -mask mask.nii.gz \
       -model '0+PairType+(1|Subj1)+(1|Subj2)' \
       -gltCode HH '1 0 0' -gltCode HL '0 1 0' -gltCode LL '0 0 1' \
       -gltCode HHminusLL '1 0 -1' -dataTable @pairs.tsv

   3dinfo -label groups.nii
   3dmaskdump -mask mask.nii.gz groups.nii | awk '$1==2 && $2==2 && $3==2'

.. rst-class:: program-output

.. literalinclude:: media/isc/isc_terminal.txt
   :language: text
   :caption: Program output · Pair-type fit and center voxel
   :lines: 65-66,98-100,102,107

The named contrasts in this fit are on the **Fisher-z scale**. The
high–high and low–low estimates are 0.11483 and 0.09586. Subtracting gives
``HHminusLL`` = **0.01897**, with ``HHminusLL t`` = **0.54** (19 df,
two-sided voxelwise *p* = 0.60). At this location the data support shared
tracking across listeners, with little evidence that the two within-group
means differ. Fisher z expresses the size of a transformed correlation.
Use the companion *t* sub-brick for inference. The probabilities here
are local to this voxel and contrast. For an example of AFNI outputs that
encode spatially corrected probabilities as ``ZFWE``, see the
:ref:`RSA thresholding example <rsa_thresholds>`.

.. figure:: media/isc/isc_groups.png
   :width: 100%
   :alt: An upper triangular 22-listener correlation matrix with three group blocks, beside the same correlations arranged by pair type. Fitted high–high and low–low means are close compared with the spread of the pairs.

   At left, score group determines the order on both axes. The upper-right
   rectangle contains all 121 mixed pairs. At right, each dot is one
   matrix cell and each diamond is a fitted group mean transformed with
   tanh for display on the *r* scale. The three means are 0.114, 0.108,
   and 0.096. The model uses the listener identities attached to every dot.

You can also retain the original quantitative scores. For example, a
pair's mean centered score asks whether synchrony increases with the
pair's overall score level. The absolute score difference asks whether
listeners farther apart in score have less similar responses. Create the
desired column in the pair table, include it in ``-model``, and declare it
with ``-qVars``. For a comparison of two behavioral model matrices on the
same listeners, see :ref:`Paranoia IS-RSA <rsa_paranoia>`.

.. _isc_roi_story:

How does synchrony vary while the story unfolds?
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Start with one left temporal ROI. Average its 33 voxels for each listener,
giving 22 time series. To see the **mean BOLD response**, average the 11
listeners in each score group at each second. To see **within-group ISC**,
take the most recent 30 samples from each listener, correlate each of the
55 pairs within a group, and average their correlations on the Fisher-z
scale. Transform the mean back to Pearson *r*. Slide the window forward
one sample (1 s) and repeat.

.. figure:: media/isc/isc_roi_story.png
   :width: 100%
   :alt: High- and low-score mean BOLD traces across all three runs, directly above two continuously varying 30-second within-group ISC traces on the same time axis. Each ISC trace starts 29 seconds into its run.

   Read straight down from any time in the story. Above is the group mean
   BOLD at that second. Below is the within-group ISC for the 30 seconds
   **ending** there. For example, the first ISC values, 0.525 (high) and
   0.458 (low), use seconds 0–29 and appear at second 29. Each run starts
   a new series of windows. Shading gives pointwise 95% bootstrap intervals
   from resampling listeners within each group.

Compare those fluctuations with the **whole-story** ``3dISC`` result for
the same ROI. Across 1,310 samples, the fitted within-group correlations
are 0.140 (high–high) and 0.133 (low–low), with a high–high minus low–low
contrast of 0.0066 in Fisher z, t(19) = 0.16. One fit summarizes synchrony
over the story. The sliding curves show when individuals in a group
track one another more or less closely.

Figure 6 of `Jangraw, Finn, et al. (2023)`_ pairs group-mean BOLD with
30-second ISC during a reading task. Here the Paranoia figure uses the same
window duration and end-time convention. We correlate listeners' ROI-mean
signals. The reading study summarized voxelwise correlations within each
region.

.. _isc_windows:

Windowed walkthrough · Follow the story with 3dInSync
------------------------------------------------------

The whole-story estimate pools quiet stretches with moments that evoke
closely aligned responses. To examine that variation, start with the
*listener time series* in ``subjects.tsv``. Have ``3dInSync`` select matching
time windows, calculate the correlations and group medians, and export
one set of pair maps per window. Then fit the high–high minus low–low
contrast with ``3dISC`` at every window.

Choose the windows on the stimulus clock
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Preview the selection before loading the time-series values. Here
``-run_starts`` gives zero-based offsets in the concatenated input.
``-window`` and ``-step`` are in TRs. With a one-second TR, each window
covers two minutes and adjacent windows share one minute.

.. code-block:: bash

   head -3 subjects.tsv
   3dInSync -mask mask.nii.gz -run_starts 0,526,978 -window 120 -step 60 \
       -check_table -prefix preview -dataTableFile subjects.tsv

.. rst-class:: program-output

.. literalinclude:: media/isc/isc_terminal.txt
   :language: text
   :caption: Program output · Window preview
   :lines: 116-121

The preview reports 17 complete windows, with 7, 6, and 4 in the three
runs. Run 1 starts with TRs 0–119, followed by 60–179. Its last window
ends at TR 479. The remaining 46 TRs are too short to complete another
window. The next window starts at the beginning of run 2 (TR 526). Shorter
windows can localize a change more closely in time, at the cost of estimating
*r* from fewer samples. Here every sample in a window receives equal weight.

Export the pairs and run the models
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: bash

   3dInSync -mask mask.nii.gz -run_starts 0,526,978 -window 120 -step 60 \
       -isc_method pairwise -summary median -whole_summary -prefix windows \
       -save_pairwise window_models -isc_model '0+GroupPair+(1|Subj1)+(1|Subj2)' \
       -isc_gltCode HHminusLL '1 0 -1' -isc_jobs 1 \
       -dataTableFile subjects.tsv

.. rst-class:: program-output

.. literalinclude:: media/isc/isc_terminal.txt
   :language: text
   :caption: Program output · Window export
   :lines: 396-397,449-450

``-summary median`` gives a descriptive *r* over the 55 within-group pairs
in each group. ``-save_pairwise`` preserves all 231 individual Fisher-z pair
maps for each model, including the mixed pairs. The generated table calls
its symmetric pair-type column ``GroupPair``. The first pair has
``InputFile`` ending in ``pairs.nii.gz[0]``, the first sub-brick of the
window's pair dataset. The export also writes a mask containing the valid
voxels for that fit. Inspect the first table, then run the generated
script to invoke ``3dISC`` once per selection.

.. code-block:: bash

   head -3 window_models.isc/sel000001.c001_c001.table.txt
   sh window_models.isc/run_all.sh

.. rst-class:: program-output

.. literalinclude:: media/isc/isc_terminal.txt
   :language: text
   :caption: Program output · Window model fits
   :lines: 503,549,1285

``-whole_summary`` adds the eighteenth selection spanning all 1,310 TRs,
including the run tails.

Read the window estimates
~~~~~~~~~~~~~~~~~~~~~~~~~

Use ``windows.selections.tsv`` to match each selection ID to its run and
inclusive TR bounds. ``windows.bricks.tsv`` lists the descriptive output
labels and ``window_models.isc/jobs.tsv`` identifies the corresponding
pair table, mask and fitted dataset. For the first window, inspect both
outputs at the same center voxel.

.. code-block:: bash

   3dinfo -label windows.sel000001.nii.gz
   3dmaskdump -mask mask.nii.gz \
       'windows.sel000001.nii.gz[ISC_high,ISC_low]' \
       window_models.isc/sel000001.c001_c001.fit.nii.gz \
       | awk '$1==2 && $2==2 && $3==2'

.. rst-class:: program-output

.. literalinclude:: media/isc/isc_terminal.txt
   :language: text
   :caption: Program output · First window at the center voxel
   :lines: 1292-1293

After the three voxel indices, **0.241** and **0.186** are the high and low
groups' median pair correlations. Their difference is 0.055 in *r*. The next two
values are the fitted ``HHminusLL`` difference of **0.061** in Fisher z
and its **t(19) = 0.74**. For a check on the analysis, read the last fit
(``sel000018``) in the same way. Its whole-story estimate and *t* agree
with the direct ``3dISC`` fit above to the displayed precision.

.. figure:: media/isc/isc_windows.png
   :width: 100%
   :alt: Three runs with staggered two-minute windows, the high and low median ISC for each window, and their fitted group contrast below. The run 1 contrast switches sign in adjacent windows.

   Each bar covers the samples used for one point in the two panels below.
   Gray shading marks the unused run tails. Within-group medians are high
   in the first window of each run. The fitted group contrast varies on
   either side of its whole-story value (dotted line). The horizontal
   position of each point is the window midpoint, so its estimate describes
   the surrounding two minutes.

Neighboring points reuse both listeners and 60 seconds of data. The window
fits give a separate estimate and *t* statistic for each selection. A claim
that groups differ *over time* needs a direct test of a time contrast. A
search for a difference *anywhere* in time or space needs an inference
procedure that covers the windows and spatial locations searched. Choosing
the largest point in the figure and quoting its voxelwise *p* would omit
that search.

BOLD and synchrony during the same two minutes
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Return to the left temporal ROI and follow run 1 on a single clock.
In the shaded window (seconds 60–179), BOLD averaged over listeners and
time is 0.037 in the high group and 0.043 in the low group, in the
denoised data's arbitrary units. How closely do individual listeners
within each group track the fluctuations during those same two minutes?

.. figure:: media/isc/isc_roi_windows.png
   :width: 100%
   :alt: Run 1 mean BOLD traces above seven two-minute 3dISC estimates for each group. The interval from 60 to 179 seconds supplies the outlined points at its midpoint, where low–low ISC exceeds high–high ISC.

   Each BOLD point above is the group mean for one TR. Each ISC point
   below is a fitted within-group correlation for a 120-TR window,
   plotted at its midpoint. The shaded BOLD samples supply the two
   outlined ISC points. High–high ISC is 0.042 and low–low ISC is 0.100
   in that window. In the preceding window the ordering was reversed.

The two groups have similar mean BOLD levels in the highlighted interval.
The low–low estimate is higher because the low-score listeners' fluctuations
align more closely. The fitted high–high minus low–low contrast is −0.058
in Fisher z, t(19) = −1.21. Establishing a change in the group effect across
windows would require a direct test of that change.

.. _isc_roi_recipe:

Reproduce the two ROI comparisons
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

From ``isc_demo/``, give ``3dInSync`` the binary sphere as a one-label
atlas. With ``-roi_only``, it averages the voxels within each person before
computing correlations. This command produces the 30-second curves in
the full-story figure. It uses a rectangular window and 1,000 listener-bootstrap draws.

.. code-block:: bash

   3dInSync -atlas mask.nii.gz -roi_only -run_starts 0,526,978 \
       -window 30 -step 1 -isc_method pairwise -summary fisher_mean \
       -nboot 1000 -seed 2024 -prefix roi_sliding -dataTableFile subjects.tsv

The three runs yield 497, 423, and 303 complete windows. Match the
``ISC_high`` and ``ISC_low`` rows of ``roi_sliding.roi.tsv`` to
``OriginalStopTR`` in ``roi_sliding.selections.tsv`` by selection ID.
The ISC ribbons come from ``roi_sliding.inference_roi.tsv``. For the upper
panel, the plotting script resamples listeners' complete time courses and
takes the 2.5th and 97.5th percentiles of the group mean at each TR.

For the run 1 figure, export the two-minute Fisher-z pair maps and fit
the crossed-listener model. The extra whole-story selection provides the
model estimate quoted alongside the 30-second curves.

.. code-block:: bash

   3dInSync -atlas mask.nii.gz -roi_only -run_starts 0,526,978 \
       -window 120 -step 60 -whole_summary -isc_method pairwise -summary median \
       -prefix roi_windows -save_pairwise roi_models \
       -isc_model '0+GroupPair+(1|Subj1)+(1|Subj2)' \
       -isc_gltCode HH '1 0 0' -isc_gltCode LL '0 0 1' \
       -isc_gltCode HHminusLL '1 0 -1' -isc_jobs 1 -dataTableFile subjects.tsv
   sh roi_models.isc/run_all.sh

Read the fitted ``HH`` and ``LL`` sub-bricks from selection ``sel000018``
for the whole story and ``sel000001`` through ``sel000007`` for the seven
run 1 windows. The highlighted window is ``sel000002``. Transform each
estimate with tanh to display it on the correlation scale.

Other summaries from 3dInSync
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

* With ``-isc_method loo``, each listener is correlated with the mean time
  series of the other listeners in their group. This measures agreement
  with a group reference. The ``3dISC`` pair model requires the individual
  pair maps from ``-isc_method pairwise``.
* With ``-atlas`` and ``-roi_only``, the program averages voxel signals
  within each parcel before correlating listeners. The earlier voxelwise walkthrough uses
  one correlation per voxel. Spatial smoothing of the inputs (6 mm here)
  also mixes neighboring signals and affects the spatial scale of the ISC.
* For a descriptive group summary, ``-nboot`` samples listeners to
  estimate an interval. A within-run time-shift null asks how much synchrony
  could arise after disrupting the common clock. A group-label permutation
  asks whether exchangeable listeners could yield a group difference this
  large. Choose the test to match the hypothesis. Run ``3dInSync -help``
  for the resampling and run-boundary options in your version.

To regenerate the figures, save :download:`plot_isc.py <media/isc/plot_isc.py>`
in the directory above ``isc_demo/``. From that directory, run
``python3 plot_isc.py isc_demo figures`` for the three voxelwise figures
(NumPy, NiBabel and Matplotlib). After generating the 30-second ROI outputs and two-minute model fits, run
``python3 plot_isc.py isc_demo figures --roi`` to draw all five figures.

.. _Jangraw, Finn, et al. (2023): https://pubmed.ncbi.nlm.nih.gov/37751811/

.. _Chen et al. (2017): https://pubmed.ncbi.nlm.nih.gov/27751943/
.. _Nastase et al. (2019): https://doi.org/10.1093/scan/nsz037
.. _3dISC program help: https://afni.nimh.nih.gov/pub/dist/doc/program_help/3dISC.html
.. _Finn et al. (2018): https://www.nature.com/articles/s41467-018-04387-2
.. _Paranoia DataLad dataset: https://gin.g-node.org/ljchang/Paranoia
.. _DataLad installation guide: https://handbook.datalad.org/en/latest/intro/installation.html
