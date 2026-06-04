# ADR 0004: Selection of Visualization Environment (Host Native vs Containerized ParaView)

## Status
Approved

## Context
After running CFD simulations, we need to visualize 3D flow fields (streamlines, pressure color-maps) using ParaView.
We need to decide whether to:
1. Install ParaView on the host OS (e.g. Windows/macOS native).
2. Install ParaView inside the OpenFOAM Docker container.
3. Pull a pre-bundled OpenFOAM + ParaView Docker image.

## Decision
We choose to **install and run ParaView natively on the host OS (Windows/macOS)**, utilizing `make post` to generate a lightweight `.foam` link file.

## Rationale
1. **GPU Acceleration & Rendering Performance**:
   - 3D CFD visualization is rendering-intensive. Running ParaView natively on the host OS allows it to directly leverage the host's GPU (NVIDIA, AMD, or Intel) via native graphics drivers.
   - Running ParaView inside a Docker container (especially on WSL2/Windows) often defaults to CPU-based software rendering, making 3D rotation and fluid animation extremely slow and laggy.

2. **Elimination of GUI Forwarding Complexity (X11/Wayland)**:
   - Docker containers are headless by default. Running a GUI application like ParaView inside a container requires setting up X11 forwarding or Wayland bridges, and installing X-server software (like VcXsrv) on Windows. This introduces significant configuration overhead and potential display socket errors.
   - A host-native ParaView bypasses all network display forwarding.

3. **Container Lightweightness**:
   - ParaView is a heavy software package, containing large GUI libraries (Qt, OpenGL, VTK) exceeding 1GB when uncompressed.
   - Sourcing data from the mounted `case/` directory allows the container to remain dedicated to solving (CFD solver) while the host handles visualization, keeping the Docker image lightweight and easy to maintain.
