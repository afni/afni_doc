.. _gifti_format:

*****************************************
**The GIFTI format**
*****************************************

.. contents:: :local:

.. _gifti_format_oview:

Overview
========

GIfTI (usually written GIFTI here) is the surface counterpart to
:ref:`NIFTI <nifti_format>`.  It was developed so that different
neuroimaging packages could exchange surfaces and measurements made
on those surfaces.

Consider a map of cortical thickness.  To display it, SUMA needs two
pieces of information, often stored in separate files.

* **The surface** gives the position of each node (also called a
  vertex) and specifies which triples of nodes form triangles.  For
  example, ``lh.pial.gii`` describes the outer boundary of the cortex
  in the left hemisphere.

* **The surface dataset** gives the values to display at those nodes.
  For example, ``lh.thickness.gii.dset`` contains a thickness value in
  mm for each node.

Both files are GIFTI.  One advantage of keeping them separate is that
we can display thickness, curvature and FMRI results on the same
surface without making a copy of the mesh for each dataset.  We can
also display the same thickness values on the subject's inflated
surface if it has the :ref:`same node numbering <gifti_spaces_nodes>`.

.. _gifti_format_afni:

GIFTI in AFNI and SUMA
======================

If you have run ``@SUMA_Make_Spec_FS`` after FreeSurfer's
``recon-all``, you may already have both kinds of GIFTI files in the
``SUMA/`` directory.  The script also prepares a surface volume and
:ref:`spec files <Spec_File>` describing how the surfaces are related.
See the :ref:`FreeSurfer tutorial <tut_fs_fsprep>` for a worked example.

In that directory you may also find files such as
``std.141.lh.thickness.niml.dset``.  There are two differences here.
``.niml.dset`` tells us :ref:`how the values are stored <gifti_notes>`,
while ``std.141`` identifies the :ref:`standard mesh <standard_meshes>`
on which they were sampled.

.. _gifti_format_history:

Development of the GIFTI format
===============================

The GIFTI project brought together developers from several
neuroimaging groups.  AFNI's Richard Reynolds and Ziad Saad were
among the authors of the `GIFTI Surface Data Format, version 1.0
<https://www.nitrc.org/frs/download.php/2871/GIFTI_Surface_Format.pdf>`_
(Harwell et al., 2011).

The `GIFTI project on NITRC <https://www.nitrc.org/projects/gifti/>`_
hosts the specification and early conference materials.  The
`GIFTI C library <https://github.com/NIFTI-Imaging/gifti_clib>`_
includes the source for ``gifti_tool``, which we use below to
:ref:`inspect a file <gifti_spaces_info>`.
