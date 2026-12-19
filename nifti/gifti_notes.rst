.. _gifti_notes:

***************************************************************
**GIFTI and NIML surface datasets**
***************************************************************

.. contents:: :local:

.. _gifti_notes_oview:

Overview
========

SUMA often uses GIFTI for a surface mesh and NIML
(``.niml.dset``) for the data on it.  GIFTI can store the data, too.
When moving files between programs, first check whether the program
is asking for a **mesh** or for **values at nodes**.

.. _gifti_notes_arrays:

What is in a GIFTI file?
========================

A GIFTI file is an XML document containing one or more ``DataArray``
elements.  Each array has dimensions, a numeric data type and an
``Intent`` describing what the numbers mean.  GIFTI borrows the
``NIFTI_INTENT_*`` names from NIFTI.

.. list-table::
   :header-rows: 1
   :widths: 24 34 42

   * - Example filename
     - Array intent
     - What the array contains
   * - ``lh.pial.gii``
     - ``NIFTI_INTENT_POINTSET``
     - One (x, y, z) coordinate triplet per node.
   * - ``lh.pial.gii``
     - ``NIFTI_INTENT_TRIANGLE``
     - Three node indices per triangle, referring to rows of the
       point set.  Node indices start at 0.
   * - ``lh.thickness.shape.gii``
     - ``NIFTI_INTENT_SHAPE``
     - A measurement such as cortical thickness at each node.
   * - ``lh.aparc.label.gii``
     - ``NIFTI_INTENT_LABEL``
     - An integer key per node.  The file's ``LabelTable`` associates
       keys with region names and, optionally, colors.

The first two rows describe two arrays in a *single* surface file.
Names like ``.surf.gii``, ``.shape.gii``, ``.func.gii`` and
``.label.gii`` are useful hints.  Programs can also write a generic
intent such as ``NIFTI_INTENT_NONE`` for node values.  Use
:ref:`gifti_tool <gifti_spaces_info>` to see what the writer stored.

The numbers can appear as text or as Base64-encoded binary data,
optionally compressed.  GIFTI also allows external binary files.
If an array uses ``ExternalFileBinary``, copy the referenced data
file along with the XML file and preserve their relative paths.

.. _gifti_notes_nodes:

Which row goes with which node?
===============================

In a **full** dataset with rows in node order, the first value goes
with node 0, the second with node 1, and so on.  In a **sparse**
dataset we might have values only for nodes 12, 29 and 42.  The
first value then goes with node 12.  A missing node and a node with
a measured value of zero are different cases.

.. list-table::
   :header-rows: 1
   :widths: 25 35 40

   * - Information
     - NIML surface dataset
     - GIFTI surface dataset
   * - Node indices, when explicit
     - ``INDEX_LIST``
     - An array with intent ``NIFTI_INTENT_NODE_INDEX``
   * - Measurements
     - Columns of ``SPARSE_DATA``
     - One or more data arrays
   * - Descriptions of the values
     - Attributes such as ``COLMS_LABS`` and ``COLMS_STATSYM``
     - Array intents and metadata such as ``Name``

When exchanging a sparse dataset, check that the receiving program
uses the node indices.  Also check any column labels, statistical
parameters and label tables you rely on.  Programs can differ in the
metadata they preserve during :ref:`conversion <gifti_usage_convto>`.
