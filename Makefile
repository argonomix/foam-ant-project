# Makefile for Gliding Ant OpenFOAM Simulation
# Automatically configures Docker build args to match host user permissions

USER_ID := $(shell id -u)
GROUP_ID := $(shell id -g)

export USER_ID
export GROUP_ID

COMPOSE := docker-compose

.PHONY: help build mesh run clean post shell clean-geom

help:
	@echo "Available commands:"
	@echo "  make build  - Build the OpenFOAM Docker image with current host UID/GID"
	@echo "  make mesh   - Generate grid (runs blockMesh and snappyHexMesh inside container)"
	@echo "  make run    - Run the simpleFoam simulation inside container"
	@echo "  make clean  - Remove simulation output, generated mesh, and logs"
	@echo "  make post   - Create a dummy .foam file for ParaView visualization"
	@echo "  make shell  - Open an interactive bash session inside the container"
	@echo "  make clean-geom - Auto-clean raw STL using Blender (blender -b) on host"
	@echo "                  Options: GEOM_INPUT=... GEOM_OUTPUT=... GEOM_RATIO=..."

build:
	$(COMPOSE) build

mesh:
	@echo "==> Running blockMesh (creating background mesh)..."
	$(COMPOSE) run --rm openfoam bash -c "cd /workspace && blockMesh"
	@echo "==> Running snappyHexMesh (refining mesh around ant geometry)..."
	$(COMPOSE) run --rm openfoam bash -c "cd /workspace && snappyHexMesh -overwrite"

run:
	@echo "==> Running simpleFoam simulation..."
	$(COMPOSE) run --rm openfoam bash -c "cd /workspace && simpleFoam"

clean:
	@echo "==> Cleaning case directory..."
	# Run clean commands inside the container to avoid permission issues
	$(COMPOSE) run --rm openfoam bash -c "rm -rf [1-9]* postProcessing log.* constant/polyMesh case.foam"
	# Also clean locally just in case
	rm -rf case/[1-9]* case/postProcessing case/log.* case/constant/polyMesh case/case.foam

post:
	touch case/case.foam
	@echo "Created 'case/case.foam'. You can now open this file in ParaView to visualize results."

shell:
	$(COMPOSE) run --rm openfoam bash

# Variables for automatic geometry cleanup (Requires Blender installed on host)
GEOM_INPUT  ?= case/constant/triSurface/ant_raw.stl
GEOM_OUTPUT ?= case/constant/triSurface/ant.stl
GEOM_RATIO  ?= 0.05

clean-geom:
	@echo "==> Running automatic geometry cleanup script via Blender (host)..."
	@if command -v blender >/dev/null 2>&1; then \
		blender -b -P scripts/auto_cleanup.py -- $(GEOM_INPUT) $(GEOM_OUTPUT) $(GEOM_RATIO); \
	else \
		echo "Error: 'blender' command not found on host. Please install Blender first."; \
		exit 1; \
	fi

