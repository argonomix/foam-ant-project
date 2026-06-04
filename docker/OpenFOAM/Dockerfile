FROM opencfd/openfoam-default:2312

# Use root user to install packages and configure system
USER root

# Install sudo and other utilities
RUN apt-get update && apt-get install -y --no-install-recommends \
    sudo \
    && rm -rf /var/lib/apt/lists/*

# Arguments for passing host's UID and GID to avoid permission mismatch
ARG USER_ID=1000
ARG GROUP_ID=1000
ARG USERNAME=foam

# Create group and user matching the host user
RUN groupadd --gid ${GROUP_ID} ${USERNAME} || true && \
    useradd --uid ${USER_ID} --gid ${GROUP_ID} -m ${USERNAME} -s /bin/bash || true

# Add foam user to sudoers
RUN echo "${USERNAME} ALL=(ALL) NOPASSWD:ALL" > /etc/sudoers.d/${USERNAME} \
    && chmod 0440 /etc/sudoers.d/${USERNAME}

# Ensure the OpenFOAM environment is automatically sourced for bash sessions
# In ESI-OpenCFD v2312, the bashrc is located at /usr/lib/openfoam/openfoam2312/etc/bashrc
RUN echo "source /usr/lib/openfoam/openfoam2312/etc/bashrc" >> /etc/bash.bashrc

# Set working directory inside the container
WORKDIR /workspace

# Switch to the configured non-root user
USER ${USERNAME}
