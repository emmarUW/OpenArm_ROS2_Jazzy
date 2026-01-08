#!/bin/bash
set -e

# Source ROS setup
source /opt/ros/jazzy/setup.bash
if [ -f /root/openarm_ws/install/setup.bash ]; then
    source /root/openarm_ws/install/setup.bash
fi

# Configure CAN interfaces (Privileged container with host networking)
if [ -f /root/openarm_ws/configure_can.sh ]; then
    echo "Entrypoint: Running CAN configuration..."
    /root/openarm_ws/configure_can.sh || true
fi

exec "$@"
