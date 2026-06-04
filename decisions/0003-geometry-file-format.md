# ADR 0003: Selection of Geometry File Format (TIF vs STL)

## Status
Approved

## Context
When obtaining 3D morphological scan data of ants from databases like AntScan, two primary file formats are commonly available:
1. **TIF / TIFF (Tagged Image File Format)**: Typically represents micro-CT scan slice images (voxel/volume data).
2. **STL (Stereolithography)**: Represents 3D surface polygon meshes (triangulated surface boundary data).

We need to decide which format is suitable for the OpenFOAM aerodynamic simulation.

## Decision
We choose the **`stl`** format for the simulation geometry.

## Rationale
1. **Native Solver & Meshing Support**:
   OpenFOAM's grid generator (`snappyHexMesh`) requires boundary geometry definitions in a surface polygon format. It natively reads `.stl` (and `.obj`) files. It cannot read `.tif` volume data directly.
   
2. **Elimination of Reconstruction and Leak Risks**:
   - A `.tif` file or stack is raw volumetric data. To use it in a CFD simulation, it must undergo 3D reconstruction (segmentation, surface extraction, and boundary cleanup).
   - Furthermore, raw biological scans often contain microscopic holes (mouth, joints, or noise artifacts) connecting the outer surface to the inner organs. If the model is not perfectly water-tight, `snappyHexMesh` will detect the internal cavities as connected to the external fluid domain (leakage). This results in the generator attempting to build complex meshes inside the body, causing cell count explosion and solver divergence.
   
3. **External Aerodynamic Requirements**:
   Our simulation runs external flow (calculating lift and drag forces on the outer surface of the ant). Since we only care about the outer boundary and not the internal organs or density distributions of the ant (which are captured in CT `.tif` files), the surface-only representation of the `.stl` file is ideal, lightweight, and computationally efficient. Eliminating internal structures during preprocessing prevents `snappyHexMesh` from computing unnecessary grid intersections, dramatically reducing CPU/memory footprint.
