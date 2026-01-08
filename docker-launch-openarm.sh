#!/bin/bash
# Launch OpenArm bimanual setup inside Docker container

# 0. Safety Prompt: Power Cycle
echo "--------------------------------------------------------"
echo "ATTENTION: Please POWER CYCLE the arms now."
echo "Wait for the arms to fully power down, then power them back up."
echo "This ensures they are in a clean DISABLED state."
echo "--------------------------------------------------------"
read -p "Press [Enter] once the arms have been power cycled and are ready..."

# 1. Hard Reset Hardware (Disable/Enable toggle)
echo "Performing hardware hard reset..."
docker compose exec openarm python3 /root/openarm_ws/hard_reset_arms.py

# 2. Launch ROS 2 components
echo "Launching ROS 2 Bimanual System (Background)..."
docker compose exec -d openarm bash -c "source /opt/ros/jazzy/setup.bash && \
    source /root/openarm_ws/install/setup.bash && \
    ros2 launch openarm_bringup openarm.bimanual.launch.py use_fake_hardware:=false"
