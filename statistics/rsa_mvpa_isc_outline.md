# Statistics 9.15–9.17 · Proposed page outlines

The [Statistics toctree](main_toc.rst) places ISC, RSA, and MVPA after `nonparametric`. Sphinx assigns the page numbers from that order. The subsection numbers below identify pieces we can rearrange during review.

| Page | Question that opens the page | Example the reader will finish |
| --- | --- | --- |
| 9.15 · Intersubject correlation (ISC) | How closely do listeners track the same story, and does synchrony differ between groups? | Fit the whole-story population and group models with `3dISC`, then use `3dInSync` to extend the same group model to moving windows. |
| 9.16 · Representational similarity analysis (RSA) | Which relationships among listeners or visual categories are predicted by a model? | Fit two hypotheses about listener similarity, then estimate category distances across independent runs. |
| 9.17 · Multivoxel pattern analysis (MVPA) | Can a pattern of voxel responses identify the category a person saw in a held-out run? | Predict face versus house from block estimates, then inspect the errors when all eight categories are possible. |

## 9.15 · Intersubject correlation

### 9.15.1 · How do two time series become one observation?

- Align people on the stimulus clock, correlate two traces across time at the same voxel, and give the model one map per unique pair.
- **Figure.** Show an 80-second excerpt for four Paranoia listeners and the six whole-story correlations at their common left temporal voxel. Highlight the three cells that reuse listener A.

### 9.15.2 · Why start with a mixed-effects model?

- Explain how both listener identities contribute to each Fisher-z response and why the 231 pairs from 22 listeners share information. Introduce the population intercept, group effects, symmetric quantitative pair predictors, and the companion t statistic. [Chen et al., 2017](https://pubmed.ncbi.nlm.nih.gov/27751943/)
- Locate the pair table, input scale, mask, random effects, and contrast weights in a typical `3dISC` command. Readers with pair maps can enter here.

### 9.15.3 · Paranoia walkthrough — Fit the whole story with 3dISC

1. Prepare all 66 denoised runs in stimulus order and make Fisher-z maps for all unique pairs with `3dTcorrelate`. Fit each voxel separately in the small anatomical mask.
2. Estimate the pooled intercept with crossed listener effects. Read the back-transformed ISC and its t statistic.
3. Fit three pair-type means and contrast high–high with low–low. Read the effect on the Fisher-z scale alongside the test of that contrast. Connect the illustrative score split to options for continuous predictors.
4. **Figure.** Arrange the observed correlations by listener and group, then plot the same observations beside the fitted means at one voxel.

### 9.15.4 · Windowed walkthrough — Follow the story with 3dInSync

1. Show the one-row-per-listener table and preview 120-TR windows with 60-TR steps inside each of the three runs. Explain run offsets, overlap, and incomplete tails.
2. Compute descriptive medians and export every pair for every window. Follow a selection ID to its table, mask, and generated `3dISC` command. Execute the fits.
3. **Figure.** Align the sampled intervals, within-group medians, and fitted high–high minus low–low contrasts on the run clock. Use the additional whole-input fit to check the direct analysis.
4. Explain what per-window tests support and what needs a joint test across windows or locations. Introduce leave-one-out ISC, parcel summaries, and resampling as supplementary options.

## 9.16 · Representational similarity analysis

### 9.16.1 · What goes on the axes?

- Open with four visual conditions. A condition evokes a pattern across voxels. A representational dissimilarity matrix (RDM) records a distance for each pair of patterns. Mark the same labeled pair in the response patterns, neural RDM, and model RDM. Four conditions give six distinct comparisons.
- Show how the question changes for intersubject RSA (IS-RSA). Each axis now lists listeners, each listener contributes a time course, and each neural matrix entry is a correlation. The behavioral model predicts which pairs of listeners will have the most similar responses to the story. State which direction means “more alike” on each color scale.
- **Opening figure.** Generate a two-row schematic from small synthetic arrays. Top row follows a pair of categories from voxel patterns to distances. Bottom row follows a pair of listeners from time courses to similarities. Highlight one upper-triangle cell and its matching model cell in each row. The reader should be able to name the observations behind any colored square. [Kriegeskorte et al., 2008](https://www.frontiersin.org/journals/systems-neuroscience/articles/10.3389/neuro.06.004.2008/full)

### 9.16.2 · How does a matrix become a model fit?

- Extract the corresponding strict upper triangles in identical label order. Explain the two measurements separately. Pearson correlation between two listeners makes **one cell**. Spearman correlation across the corresponding neural and model cells gives **one model fit** in a parcel.
- Work through two pairs with equally close behavioral ranks, one at the low end and one at the high end. Nearest neighbor (NN) predicts high similarity for both. Anna Karenina (AnnaK) predicts greater similarity for the higher-ranked pair. Have the reader predict the bright regions of both model matrices before revealing them.
- Each listener occurs in many cells. For the IS-RSA label null, move a listener's row and column together. For the classic RSA group example, each person contributes one fit and the group test flips subject signs. Explain what population each test addresses.

### 9.16.3 · Setting up `3dRSA`

| Decision | Options to introduce | Check before running |
| --- | --- | --- |
| What is repeated? | `-mode IS-RSA -featuretype mean`, `-dataTableFile`, `-run_column`, `-run_analysis`, `-run_normalize` | Match the stimulus segment and its length across listeners. Explain when concatenation or an equal-run mean answers the question. |
| Where do the patterns come from? | `-mode RSA`, `-xmatTable`, and `-noise_norm shrinkage`. Show `-runwiseTable` for explicitly selected run inputs. | Map each coefficient to a named condition and independent run. Use full-timeline residuals for noise whitening. |
| Which relationships are predicted? | For listeners, `-model` with `gptsa_score:nn` or `gptsa_score:annak`. For categories, `-model_mat` or `-xmat_stims_group` with `-model_groups`. Choose the comparison with `-metric`. | Inspect matrix order, ties, and distance/similarity direction. Show `-save_rdm` on a small ROI run. |
| Where is the fit evaluated? | Labeled `-mask` for parcels, or a coverage mask with `-searchlight 'SPHERE(6)'` for neighborhoods of 6-mm radius. Set `-nperm`, `-seed`, and `-prefix` for the run. | Name the spatial unit and the family of tests covered by each model's correction. |

### 9.16.4 · Demo A — Do listeners with similar paranoia scores respond similarly?

1. Introduce the DartBrains derivatives of the Finn story experiment and the Shen 268-parcel atlas. Join `gptsa_score` to imaging by participant ID. Show a few rows of `Subj Run gptsa_score InputFile`. Check 22 listeners × 3 runs = 66 rows, common spatial coverage, and matched segment lengths of 526, 452, and 332 TRs. [Story derivatives](https://huggingface.co/datasets/dartbrains/paranoia) · [Finn et al., 2018](https://www.nature.com/articles/s41467-018-04387-2)
2. Follow a single parcel through the computation. Average its voxels at each TR, concatenate the three vectors in story order, then correlate listeners. The resulting 22 × 22 matrix contains 231 unique pairs. Use explicit `-run_analysis concatenate -run_normalize none` to match the draft's unstandardized time series. Explain what within-run z-scoring would change.
3. Fit NN and AnnaK separately with `-metric spearman -null labels`, 5,000 permutations, and a recorded seed. Read one row of `PREFIX.rsa.1D` from left to right. For instance, the saved analysis gives parcel 187 an AnnaK fit of 0.452, uncorrected p = 0.0072, q = 0.683, and spatial FWE p = 0.0536. Explain why those last three numbers answer different questions. A direct comparison of the two models requires a model contrast.
4. **Result figure.** Plot the two behavior-model matrices in the same score order, then plot the two fit estimates for all 268 parcels on common axes. Mark parcel 187 as the worked table row. Caption the observed outcome that neither model cleared the 0.05 spatial correction in the saved analysis.

### 9.16.5 · Demo B — Do visual-category patterns recur across runs?

1. Introduce Haxby ds000105. Convert the event onsets to one 24-second block per category per run. Outline the category-specific IM design in `afni_proc.py` and the `3dREMLfit` outputs. Show one row of `Subj Xmat InputFile ResidFile` and trace a face coefficient back to its run. The design matrix supplies the stimulus order. [Haxby dataset](https://github.com/OpenNeuroDatasets/ds000105) · [Haxby et al., 2001](https://pubmed.ncbi.nlm.nih.gov/11577229/)
2. Work through one cross-validated Mahalanobis (crossnobis) distance for face versus house. Form the face–house pattern difference independently in two runs, estimate noise covariance from the residuals, and take the cross-run product of the whitened differences. A distance near zero is expected without a reproducible difference. Negative estimates carry information about sampling variation and stay in the RDM. [Walther et al., 2016](https://pubmed.ncbi.nlm.nih.gov/26707889/)
3. Build one 8 × 8 distance matrix per person. The draft's CategoryGroup model predicts smaller distances within animate and within intact inanimate categories, with scrambled images in their own group. Explain the 28 unique pairs and `-metric rhoa` for tied model predictions. Show the draft's optional ToolsVsPlaces contrast as a **partial** hypothesis with six included pairs. Mark omitted pairs explicitly.
4. Start with a labeled ROI to inspect the matrices. Then take a 6-mm searchlight through the subjects' common coverage mask. Review alignment, the dataset's orientation history, and the failed anatomy/template alignment for `sub-6` in this workflow. The five included people contribute 59 runs and only 32 distinct group sign patterns. Show the effect map with its spatially corrected inference alongside it.
5. **Result figure.** Draw the CategoryGroup RDM next to a neural RDM from a prespecified ROI, in the same stimulus order. Pair these with a newly rendered searchlight effect map. End by asking whether the category of an unseen block can be predicted. Section 9.17 uses the same experiment to test that question.

### 9.16.6 · Reading corrected maps and choosing the spatial scale

- In the Paranoia walkthrough, display the same AnnaK effect with local `_Z` and spatial `_ZFWE` thresholds. Read the two probabilities and signed Z values for parcel 187.
- Close the Haxby walkthrough with the effect of preprocessing blur and overlapping searchlights. Explain the distinct null maps and cluster-forming choices that a cluster-extent analysis with `3dClustSim` would require.

## 9.17 · Multivoxel pattern analysis

### 9.17.1 · What can a pattern predict?

- Start with face and house blocks that produce equal mean activity in a toy ROI but different responses across its voxels. Define one sample (a block estimate), one feature (a voxel), one target (the category), and one unit held out for testing (a run).
- Introduce the three `3dMVPA` modes using predictor → outcome arrows. Classification predicts a category from brain patterns, continuous decoding predicts a numerical target such as a rating, and encoding predicts brain responses from stimulus features. Identify the outcome and an appropriate score for each.
- **Opening figure.** Generate a two-voxel scatterplot with two categories and run identifiers. In an adjoining fold diagram, hold out an entire run, draw the decision boundary learned from the remaining runs, and disclose the held-out labels after prediction. Carry the same sample symbols through both panels.

### 9.17.2 · Choosing a training set, test set, and spatial unit

- Show one leave-one-run-out fold. Training data supply voxel means and scales, model parameters, and any tuning or feature selection. Repeat until every run has held-out predictions. Explain when a held-out subject would be the appropriate unit for a claim about new people.
- Show how a binary mask produces one score for the joint voxel pattern, a labeled mask gives one per ROI, and a searchlight puts a neighborhood score at its center. A uniform map painted over a single ROI supports a statement about the joint pattern. Voxel weights and localization require different interpretations.

### 9.17.3 · Setting up `3dMVPA`

| Decision | Options to introduce | What the reader should inspect |
| --- | --- | --- |
| Identify the observation | `-trial_manifest`, or `-dataTableFile` with a selected beta per sample. Use `-target_column Condition` for the category label. | Follow a row from run and condition to its zero-based beta volume. |
| Define the prediction | `-mode classify`, `-cv_column Run`, `-scale feature_zscore`, `-method ridge -lambda 1`, `-metric balanced_accuracy` | Use `-validate_only` to inspect sample counts, class coverage, and test membership. Introduce centroid and linear SVM as optional comparisons with the same folds. |
| Inspect the errors | `-save_predictions`, `-save_fold_scores`, `-save_confusion`, `-save_summary_scores` | Match an individual prediction to its cell in the confusion matrix. Distinguish pooled accuracy, mean per-class recall, and scores by run. |
| Change the target or domain | `-mode decode -target_column` for a numerical target, `-mode encode -design_columns` for numerical predictors, and `-mask` with optional `-searchlight` for spatial extent | Give a small example table for each mode and identify the held-out prediction and score, such as correlation or RMSE. Keep classification as the full worked analysis. |

### 9.17.4 · Demo — Decode Haxby categories in an unseen run

1. Use `sub-1` and all 12 available runs. Collapse the 12 presentations of each category into one block. Save the category and onset before sorting the eight blocks chronologically within each run. This LSS design puts all blocks into one IM stimulus class, so the event-to-category mapping matters.
2. Build one multi-run design with `afni_proc.py` in subject space. Review registration, flip-check images, mask coverage, and motion/censoring. Use `1dXmatTool` on the censored and uncensored designs to validate the least-squares-separate (LSS) models and split the matrices by run. Give `3dLSS` each run's full-length scaled EPI and matching local matrix.
3. Export the trial manifest with `1dXmatTool -export_manifest`. Trace one block through `Condition`, `Run`, `Volume`, `InputFile`, and its original `XColumn`. Check 96 rows for eight categories, 24 for face/house, and 12 folds in both. Explain why the RSA page uses run-specific REML coefficients while this recipe uses per-run LSS estimates.
4. Run a fixed ridge classifier on face/house in the binary EPI/anatomy intersection mask. Read `BACC`, `NFEAT`, and `NFOLD` in the ROI table. Repeat with all eight categories and inspect which pairs are confused. The nominal chance levels are 1/2 and 1/8. Keep the same folds and mask if comparing estimators.
5. **Result figure.** Generate a true-by-predicted eight-class confusion matrix from the held-out counts, label both axes, and show recall per class. Beside it, plot face/house performance by held-out run, labeling the two test blocks per run so the coarse score increments are intelligible. Identify the mask and estimator in the caption.

### 9.17.5 · What would count as evidence above chance?

- Rerun the binary example with `-nperm 5000 -permute_within Run` and a seed. Holding out a run defines generalization. Shuffling labels within a run defines the null while preserving its class composition. Report the actual number of distinct arrangements used.
- Read the effect (`BACC` or `ABOVE_CHANCE`) beside `PVAL`, `QVAL`, and `PFWE`. One binary ROI gives one spatial test. Searchlights create a spatial family. Write the conclusion at the level supported by a single person's held-out runs.
- Include a short AFNI viewer example. The current source encodes permutation p as nonnegative `ZSCR` or `ZFWE` via `Z = Φ⁻¹(1 − p/2)`. Use the two-sided threshold display to recover p (0.05 corresponds to about 1.96), while the classification permutation test itself uses the upper tail. This updates the older post's positive-only display instruction.

## Drafting and figure production

- Generate the opening figures from the worked data or from documented synthetic values. Generate the empirical figures from the chosen AFNI output tables and datasets. Save each plotting script with its figure, label simulated and measured panels, supply alt text, and use the same condition or listener order wherever matrices are compared.
- Share data acquisition and event/participant descriptions by cross-reference. Keep the analysis-specific steps on the page where they matter, particularly the two Haxby first-level designs and the two uses of the Paranoia pair matrix.
- Use `MessageBoard_3dRSA.reviewed.md`, `MessageBoard_3dMVPA.md`, and `MessageBoard_3dInSync.md` in `3dRSA_Validation/` as the demo outlines. The October RSA validation and December MVPA checks provide saved comparisons on existing inputs. For the runnable pages, record the AFNI build and reproduce the preprocessing and mask used for each figure. The ISC page uses the completed whole-story and windowed `3dISC` fits on the Paranoia data.
