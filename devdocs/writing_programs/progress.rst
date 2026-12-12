.. _wp_progress:

Progress bars for AFNI command-line programs
============================================

A searchlight analysis may spend minutes in one loop. Give the user a count
they can interpret, such as the number of searchlights processed out of the
number requested. AFNI's ``thd_progress`` routines write that count to
``stderr``, leaving ``stdout`` available for results. The default mode
(``auto``) redraws a bar in a terminal and writes milestone lines when
``stderr`` goes to a file.

.. figure:: media/progress-modes.gif
   :alt: Animated comparison of terminal progress displays, including a filling bar, milestone lines and compact character sequences.

   The same sequence of completed work can drive several displays.
   Any program using ``thd_progress`` can offer a ``-progress MODE`` option
   so users can choose an indicator for each run.

Add progress to a loop
----------------------

Include ``thd_progress.h`` and link ``thd_progress.c`` into your AFNI
target. The example below takes the application's existing ROI-processing
function as an argument. Each time that function returns, one more ROI
is complete.

.. code-block:: c

   #include "thd_progress.h"

   void process_rois(int nroi, void (*process_roi)(int), int mode, int quiet)
   {
      THD_progress progress;
      THD_progress_config(&progress, "roi_demo", mode, quiet);
      THD_progress_begin(&progress, 1, 1, "Processing ROIs", "ROIs",
                         nroi, THD_PROGRESS_SHOW_DEFAULT);

      for (int roi = 0; roi < nroi; ++roi) {
         process_roi(roi);
         THD_progress_advance(&progress);
      }
      THD_progress_finish(&progress);
   }

Pass ``THD_PROGRESS_AUTO`` for the default display. The two stage arguments
produce the label ``[1/1]``. The default flags request
percentage, processing rate, elapsed time and estimated time remaining.
The library controls refresh timing, so the loop can report every completion.

If work arrives in batches, pass the batch size to ``THD_progress_add``.
If a callback already knows the cumulative count, pass it to
``THD_progress_set``. For a stream whose length is unknown, start with
``THD_progress_begin_unknown`` to report counts without a percentage or ETA.
If a fit converges early, ``THD_progress_finish_status(&progress, "converged")``
closes the phase at its actual count.

Let the user choose an indicator
--------------------------------

Add ``-progress MODE`` to your program's option parser. Initialize the mode
before parsing, then use ``THD_progress_parse_mode`` to validate the user's
choice. Here is the relevant part of a C program's ``main`` (using
``<string.h>`` and ``<stdio.h>``).

.. code-block:: c

   int mode = THD_PROGRESS_AUTO;
   for (int i = 1; i < argc; ++i) {
      if (strcmp(argv[i], "-progress") == 0) {
         if (i + 1 == argc || !THD_progress_parse_mode(argv[++i], &mode)) {
            fprintf(stderr, "-progress needs auto, bar, line, off, counter, "
                            "dots, digits, ticks or index\n");
            return 1;
         }
         continue;
      }
      /* Handle the program's other arguments here. */
   }

   process_rois(nroi, process_roi, mode, quiet);

With that option in place, ``-progress bar`` requests a filling bar,
``-progress line`` writes milestone lines suitable for a log, and
``-progress off`` silences progress. For a smaller display, choose
``counter`` for an in-place count, ``dots``, ``digits`` or ``ticks`` for a
trail of marks, or ``index`` for sampled completion counts. All of these
choices use the same processing loop.

Report stages with different units
----------------------------------

Suppose a program loads four datasets and then fits 200 ROIs. A reader
should see ``[1/2] Loading datasets`` count up to four, then
``[2/2] Fitting ROIs`` start at zero and count up to 200. Reuse the
configured display and begin each stage with its own unit and total.

.. code-block:: c

   void run_analysis(int ndsets, int nroi, void (*load_dataset)(int),
                     void (*fit_roi)(int), int mode, int quiet)
   {
      THD_progress progress;
      THD_progress_config(&progress, "roi_demo", mode, quiet);

      THD_progress_begin(&progress, 1, 2, "Loading datasets", "datasets",
                         ndsets, THD_PROGRESS_SHOW_DEFAULT);
      for (int d = 0; d < ndsets; ++d) {
         load_dataset(d);
         THD_progress_advance(&progress);
      }
      THD_progress_finish(&progress);

      THD_progress_begin(&progress, 2, 2, "Fitting ROIs", "ROIs",
                         nroi, THD_PROGRESS_SHOW_DEFAULT);
      for (int roi = 0; roi < nroi; ++roi) {
         fit_roi(roi);
         THD_progress_advance(&progress);
      }
      THD_progress_finish(&progress);
   }

Count completions in an OpenMP loop
-----------------------------------

If the ROI fits are independent and ``fit_roi`` is thread-safe, replace
the second loop above with this one. Compile both the application and
``thd_progress.c`` with OpenMP enabled and AFNI's ``USE_OMP`` defined.

.. code-block:: c

   #pragma omp parallel for schedule(dynamic) shared(progress)
   for (int roi = 0; roi < nroi; ++roi) {
      fit_roi(roi);
      THD_progress_advance(&progress);
   }

Workers can finish out of order. Each advances the shared count by one
after its fit returns, so the displayed count always measures completed
fits. The library serializes the increment and its output. Keep the
stage's ``begin`` before the parallel loop and its ``finish`` after the
implicit barrier, when all workers have finished.
