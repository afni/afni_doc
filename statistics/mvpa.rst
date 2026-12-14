.. _stats_mvpa:

Multivoxel pattern analysis (MVPA)
==================================

Can a response pattern across voxels identify the object category viewed
in a held-out run? ``3dMVPA`` uses cross-validation to assess classification,
continuous decoding, and encoding. See ``3dMVPA -help`` for input tables,
fold definitions, and examples.

The Haxby classification example uses subject 1 from OpenNeuro ds000105,
version 3.0.0. Follow the :ref:`Haxby DataLad clone and checkout
<rsa_haxby_download>` once. From the directory containing ``haxby_data/``,
fetch the anatomy, 12 BOLD runs, and corresponding event files for that
subject. If you fetched subjects 1–5 for RSA, these files are already local.

.. code-block:: bash

   (cd haxby_data && datalad get sub-1/anat/* sub-1/func/*)

For a related question about the distances among visual categories, see
the :ref:`Haxby RSA walkthrough <rsa_haxby>`.
