.. _gifti_spaces:

**************************************************************
GIFTI coordinate spaces and node correspondence
**************************************************************

.. contents:: :local:

.. highlight:: none

.. _gifti_spaces_oview:

Overview
========

When working with a surface, we often need to answer two questions.

* **Where is node 42 in the anatomical volume?**  To sample a volume
  at that location, we need the surface coordinates and the alignment
  between the surface and the volume.

* **Which thickness value belongs to node 42?**  To color the node
  in SUMA, we need the correspondence between the dataset rows and
  the nodes of this particular mesh.

.. _gifti_spaces_coords:

From node coordinates to physical space
=======================================

In a NIFTI volume, the :ref:`qform and sform <nifti_qsform>` describe
how voxel indices map to physical coordinates.  In a GIFTI surface,
each row of the ``NIFTI_INTENT_POINTSET`` array already contains an
(x, y, z) location.  A ``CoordinateSystemTransformMatrix`` associated
with that array describes how to transform those locations.

.. list-table::
   :header-rows: 1
   :widths: 30 25 45

   * - GIFTI element
     - ``gifti_tool`` output
     - Meaning
   * - ``DataSpace``
     - ``dataspace``
     - Coordinate space of the stored points
   * - ``MatrixData``
     - ``xform[0]`` through ``xform[3]``
     - Four rows of the 4 x 4 transformation matrix
   * - ``TransformedSpace``
     - ``xformspace``
     - Coordinate space after applying the matrix

In the GIFTI coordinate convention, transformed coordinates are in
mm.  Increasing x, y and z point to the right, anterior and superior,
respectively.

You may see ``NIFTI_XFORM_UNKNOWN`` for both spaces and an identity
matrix.  The matrix leaves the coordinates unchanged.  To identify
the reference anatomy in this case, check how the surfaces were
created and which :term:`surface volume` was used.

.. _gifti_spaces_nodes:

From one surface to another
===========================

When a pial surface is inflated, node 42 moves in space but retains
its index.  We can display the same thickness dataset on both
surfaces.  To sample an anatomical volume, however, we would use the
anatomically aligned surface.  Sampling at the inflated coordinates
could put us well outside the brain.

Across subjects, node 42 on two original meshes can represent
entirely different cortical locations.
SUMA's :ref:`standard meshes <standard_meshes>` establish correspondence
across subjects through registration and resampling.  A surface like
``std.141.lh.pial.gii`` can still follow an individual subject's
anatomy.  The ``std.141`` prefix identifies the mesh.  To determine
whether the coordinates are in MNI space, check the reference anatomy.

.. _gifti_spaces_info:

Check the mesh and dataset
==========================

Inspect both files without reading the numerical arrays::

  gifti_tool -infile lh.pial.gii           -no_data -show_gifti
  gifti_tool -infile lh.thickness.gii.dset -no_data -show_gifti

Look for ``intent`` and ``dims`` for each array.  The point set has
three coordinates per node.  Its ``coordsys`` section gives the
transform information above.  The thickness array should have one
value per node for a full dataset.

For a quick check of the sizes, run::

  SurfInfo -i lh.pial.gii -N_Node -N_Tri
  3dinfo -n4 lh.thickness.gii.dset

For this single-column, full dataset, expect ``3dinfo`` to print
``N 1 1 1``, where ``N`` equals the ``N_Node`` reported by
``SurfInfo``.  For a :ref:`sparse dataset <gifti_notes_nodes>`, check
the node indices instead.

.. note:: Matching counts alone cannot establish correspondence.
          For example, the left and right hemispheres of a standard
          mesh have the same node count.  Check the hemisphere,
          subject and mesh used to generate the data.
