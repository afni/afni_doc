.. _gifti_usage:

**********************************************
**Using GIFTI data in AFNI and SUMA**
**********************************************

.. contents:: :local:

.. highlight:: none

.. _gifti_usage_oview:

Overview
========

Use ``ConvertSurface`` for **coordinates and triangles** and
``ConvertDset`` for **data at the nodes**.  If you already have GIFTI
files, you can often use them directly.

For the examples below, start in the ``SUMA/`` directory produced by
:ref:`@SUMA_Make_Spec_FS <tut_fs_fsprep>` with GIFTI output.  We use
the original left hemisphere mesh and its thickness dataset.  If you
use a standard mesh, choose the corresponding standard mesh dataset
as well.

.. _gifti_usage_inp:

View a GIFTI surface and dataset in SUMA
========================================

Open the pial surface::

  suma -i lh.pial.gii &

With the pointer in the viewer, press ``Ctrl+s`` to open the surface
controller.  Click **Load Dset** and select ``lh.thickness.gii.dset``
to color the surface by thickness.  See :ref:`Surface Viewing
<Surface_Viewing>` for more about displaying datasets.

To switch among related surfaces, open the subject's spec file
instead.  For a subject called ``sub-01``, the command might be::

  suma -spec sub-01_lh.spec -sv sub-01_SurfVol.nii &

Use the spec file and surface volume from the same preparation.

.. _gifti_usage_out:

Read and write a GIFTI dataset with AFNI
========================================

For example, make a mask of nodes where cortical thickness exceeds
2 mm.  Here ``3dcalc`` reads a GIFTI dataset and writes another one::

  3dcalc -a lh.thickness.gii.dset            \
         -expr 'step(a-2)'                   \
         -prefix lh.mask.gii.dset

Load ``lh.mask.gii.dset`` on the same surface to view the result.
The calculation uses the thickness values alone, so there is no
need to supply the pial coordinates to ``3dcalc``.

.. _gifti_usage_convfrom:

Convert GIFTI to NIML
======================

Write the thickness values as a SUMA NIML dataset::

  ConvertDset -input lh.thickness.gii.dset   \
              -o_niml -prefix lh.thickness.niml.dset

.. _gifti_usage_convto:

Convert NIML to GIFTI
======================

Convert the dataset back, giving the copy a new name::

  ConvertDset -input lh.thickness.niml.dset  \
              -o_gii -prefix lh.copy.gii

With ``-o_gii``, specifying a bare prefix such as ``lh.copy`` produces
``lh.copy.gii.dset``.  The explicit ``.gii`` ending above is useful
when another program expects that extension.

Check the file structure and compare the dataset dimensions::

  gifti_tool -infile lh.copy.gii -gifti_test
  3dinfo -n4 lh.thickness.niml.dset lh.copy.gii

The copy still contains thickness values on the original mesh.
Changing the format does not resample the data onto a standard mesh.

.. _gifti_usage_mesh:

Convert a surface to and from GIFTI
===================================

For a separate example, suppose you have a FreeSurfer ASCII surface
called ``lh.pial.asc``.  In a directory without an existing
``lh.pial.gii``, convert the mesh to GIFTI and back to ASCII::

  ConvertSurface -i_fs lh.pial.asc -o_gii lh.pial.gii
  ConvertSurface -i lh.pial.gii    -o_fs  lh.pial.copy.asc

For a complete FreeSurfer subject, ``@SUMA_Make_Spec_FS`` also
handles the relationship between the surfaces and the anatomy.

.. note:: To sample values from a NIFTI volume onto a mesh, see
          `3dVol2Surf
          <https://afni.nimh.nih.gov/pub/dist/doc/program_help/3dVol2Surf.html>`_.
          For the reverse direction, see `3dSurf2Vol
          <https://afni.nimh.nih.gov/pub/dist/doc/program_help/3dSurf2Vol.html>`_.
          Both operations require :ref:`spatial alignment
          <gifti_spaces_coords>` between the surface and volume.
