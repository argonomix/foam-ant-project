# ADR 0002: Solver and Case Setup Design

## Status
Approved

## Context
To evaluate the aerodynamic benefits of specific gliding ant structures, we need to resolve the external flow around the ant's body. We need to compute aerodynamic forces (Lift $L$, Drag $D$) to determine the glide ratio ($L/D$).
We must decide on:
1. The solver algorithm (Steady vs Transient).
2. The turbulence model (Laminar vs Turbulent).
3. The configuration baseline for case setup.

## Decision
1. **Solver**: Use `simpleFoam` (Steady-state solver for incompressible, turbulent flow).
2. **Turbulence Model**: Use `kOmegaSST` (standard RANS model).
3. **Reference Baseline**: Modeled after the official OpenFOAM `motorBike` tutorial case.

## Consequences
### Solver Choice (`simpleFoam`)
- **Pros**: 
  - Extremely fast convergence compared to transient solvers (`pimpleFoam`).
  - Directly yields average lift and drag coefficients, which are primary metrics for gliding efficiency.
  - Less sensitive to time-step constraints (Courant number), making it easier for beginners to set up and run.
- **Cons**:
  - Cannot capture transient vortex shedding or highly unsteady stall behaviors. However, for steady gliding flight regimes, a steady-state approximation is highly effective.

### Turbulence Model (`kOmegaSST`)
- **Pros**:
  - `kOmegaSST` (K-Omega Shear Stress Transport) is the industry standard for external aerodynamics, especially under adverse pressure gradients and boundary layer separation.
  - Handles the complex curved geometries of insects well.
- **Cons**:
  - Requires defining turbulence fields ($k$, $\omega$, $\nu_t$) at boundary layers, complicating input configurations. We resolve this by providing standard templates.

### Case Setup Baseline (`motorBike`)
- We adopt a wind tunnel configuration bounding the ant model.
- We configure a `forceCoeffs` function object in `system/controlDict` to automatically calculate Lift ($C_L$), Drag ($C_D$), and Moment ($C_m$) coefficients based on user-defined reference area, length, and velocity.
