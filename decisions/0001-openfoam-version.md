# ADR 0001: Selection of OpenFOAM Version

## Status
Approved

## Context
We need to run OpenFOAM simulations in a portable containerized environment (Docker). The simulation involves calculating aerodynamic coefficients (lift, drag) for a gliding ant geometry.
OpenFOAM has two primary active development forks:
1. **OpenFOAM Foundation (openfoam.org)**: e.g., OpenFOAM 10, OpenFOAM 11.
2. **ESI-OpenCFD (openfoam.com)**: e.g., OpenFOAM v2312, OpenFOAM v2406.

The choice of version impacts the configuration syntax of dictionaries, the compatibility of meshing and preprocessing tools (like `snappyHexMesh` and `surfaceTransformPoints`), and Docker integration (specifically non-root permission management on Linux/WSL hosts).

## Decision
We chose the **ESI-OpenCFD version v2312 (`opencfd/openfoam-default:2312`)**.

## Consequences
### Pros
- **Docker/Portability Integration**: The ESI-OpenCFD official images are structured in a way that makes running as a non-root user (matching host UID/GID) very straightforward. This avoids files created by the solver inside the case directory being owned by `root`, which makes modification on the host difficult.
- **SnappyHexMesh Improvements**: ESI-OpenCFD has introduced various convenience features and performance enhancements in grid refinement and surface handling.
- **Widespread Industry Adoption**: ESI-OpenCFD is widely utilized in industry and commercial workflows, ensuring excellent documentation, tutorials, and community support.

### Cons
- Syntax of some configuration files (like boundary conditions or function objects) differs slightly from the Foundation version (e.g. OpenFOAM 10). If the user possesses legacy Foundation-specific setups, minor syntax adjustments might be necessary.
- Solvers are compiled slightly differently, but core solvers like `simpleFoam` work identically.
