FROM ros:jazzy-ros-base

# Set environment variables
ENV DEBIAN_FRONTEND=noninteractive

# Install additional utilities and dependencies
# We include ros-jazzy-desktop here to get visualization tools if needed, 
# but if it fails we can fallback to ros-jazzy-ros-base+.
RUN apt-get update && apt-get install -y \
    python3-colcon-common-extensions \
    python3-rosdep \
    python3-vcstool \
    ros-jazzy-kdl-parser \
    ros-jazzy-desktop \
    git \
    vim \
    python3-pip \
    python3-dev \
    python3-numpy \
    can-utils \
    iproute2 \
    && rm -rf /var/lib/apt/lists/*

# Create workspace
WORKDIR /root/openarm_ws

# Copy source files (for initial build)
COPY src/ /root/openarm_ws/src/

# Install python bindings for openarm_can
RUN cd /root/openarm_ws/src/openarm_can/python && pip3 install . --break-system-packages

# Initialize rosdep
RUN if [ ! -d "/etc/ros/rosdep/sources.list.d/" ]; then rosdep init; fi && \
    rosdep update

# Install dependencies from src
RUN apt-get update && \
    rosdep install --from-paths src --ignore-src -r -y && \
    rm -rf /var/lib/apt/lists/*

# Build workspace. 
RUN . /opt/ros/jazzy/setup.sh && \
    colcon build --symlink-install --packages-up-to openarm_can && \
    . /root/openarm_ws/install/setup.sh && \
    colcon build --symlink-install --packages-skip openarm_teleop

# Source workspace automatically
RUN echo "source /opt/ros/jazzy/setup.bash" >> ~/.bashrc && \
    echo "source /root/openarm_ws/install/setup.bash" >> ~/.bashrc

# Set up entrypoint
COPY docker-entrypoint.sh /root/docker-entrypoint.sh
RUN chmod +x /root/docker-entrypoint.sh

ENTRYPOINT ["/root/docker-entrypoint.sh"]
CMD ["bash"]
