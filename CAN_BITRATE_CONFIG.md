https://github.com/enactic/openarm_description, https://github.com/enactic/openarm_can, https://github.com/enactic/openarm_ros2, https://github.com/enactic/openarm_teleop


# CAN FD Bitrate Configuration for OpenARM

## Overview

The OpenARM V10 gripper requires **CAN FD (CAN with Flexible Data-rate)** communication with specific bitrate settings to properly communicate with the motors.

## Correct Configuration

**CAN FD Parameters:**
- **Nominal Bitrate**: 1,000,000 bps (1 Mbps)
- **Data Bitrate**: 5,000,000 bps (5 Mbps)
- **FD Mode**: Enabled

## Applying Configuration

To configure CAN0 or CAN1 with the correct bitrates:

```bash
# Configure CAN0
sudo ip link set can0 down
sudo ip link set can0 type can bitrate 1000000 dbitrate 5000000 fd on
sudo ip link set can0 up

# Configure CAN1
sudo ip link set can1 down
sudo ip link set can1 type can bitrate 1000000 dbitrate 5000000 fd on
sudo ip link set can1 up
```

## Verification

Check that both interfaces are UP with correct settings:

```bash
ip link show can0
ip link show can1
```

Output should show `<NOARP,UP,LOWER_UP,ECHO>` status.

Monitor CAN traffic:

```bash
candump can0
candump can1
```

## Why These Settings?

- **1 Mbps Nominal**: Standard CAN phase for arbitration
- **5 Mbps Data**: High-speed FD data phase for efficient gripper motor communication
- **FD Mode**: Enables flexible data rate for faster communication with modern motor controllers

See official OpenARM documentation: https://docs.openarm.dev/software/setup/can-setup

## Troubleshooting

**Red motor LEDs indicate no CAN communication:**
- Verify bitrates are correctly configured (check `ip link show`)
- Confirm CAN interface is UP
- Check CAN transceiver LEDs
- Verify `can_fd:=true` is passed to the launch command

**Controller configuration failures:**
- Ensure CAN is fully initialized before launching controllers
- Use sufficient delays in launch sequencing (2-4 seconds recommended)

## Integration with Docker

When running OpenARM in Docker, configure CAN interfaces **on the host** before starting the container, as the container uses `network_mode: host` to access the CAN devices.

```bash
# Host configuration (before docker-compose up)
sudo ip link set can0 down && sudo ip link set can0 type can bitrate 1000000 dbitrate 5000000 fd on && sudo ip link set can0 up
sudo ip link set can1 down && sudo ip link set can1 type can bitrate 1000000 dbitrate 5000000 fd on && sudo ip link set can1 up

# Then launch container
cd /home/emmar/openarm_ws
docker compose up -d

# Launch OpenARM inside container
docker exec openarm_jazzy bash -c 'source /opt/ros/jazzy/setup.bash && source /root/openarm_ws/install/setup.bash && ros2 launch openarm_bringup openarm.launch.py can_interface:=can0 can_fd:=true use_rviz:=false'
```

## CAN1 Sanity Check (Jan 6, 2026)

We verified container-to-hardware communication on CAN1 for all motor IDs (0x01–0x08) using raw `cansend`/`candump` inside the Jazzy container.

Steps run inside the container:

```bash
docker exec -it openarm_jazzy bash
source /opt/ros/jazzy/setup.bash

# Monitor CAN1 while toggling all IDs 1–8
timeout 5 sh -c "candump can1 & sleep 0.2; \
	cansend can1 001#FFFFFFFFFFFFFFFC; sleep 0.1; \
	cansend can1 002#FFFFFFFFFFFFFFFC; sleep 0.1; \
	cansend can1 003#FFFFFFFFFFFFFFFC; sleep 0.1; \
	cansend can1 004#FFFFFFFFFFFFFFFC; sleep 0.1; \
	cansend can1 005#FFFFFFFFFFFFFFFC; sleep 0.1; \
	cansend can1 006#FFFFFFFFFFFFFFFC; sleep 0.1; \
	cansend can1 007#FFFFFFFFFFFFFFFC; sleep 0.1; \
	cansend can1 008#FFFFFFFFFFFFFFFC; sleep 1; \
	cansend can1 001#FFFFFFFFFFFFFFFD; sleep 0.1; \
	cansend can1 002#FFFFFFFFFFFFFFFD; sleep 0.1; \
	cansend can1 003#FFFFFFFFFFFFFFFD; sleep 0.1; \
	cansend can1 004#FFFFFFFFFFFFFFFD; sleep 0.1; \
	cansend can1 005#FFFFFFFFFFFFFFFD; sleep 0.1; \
	cansend can1 006#FFFFFFFFFFFFFFFD; sleep 0.1; \
	cansend can1 007#FFFFFFFFFFFFFFFD; sleep 0.1; \
	cansend can1 008#FFFFFFFFFFFFFFFD; wait"
```

Observed responses (examples):
- Enable frames 0x001–0x008 returned 0x011–0x018, confirming each motor replied.
- Disable frames likewise returned 0x011–0x018.

Outcome: CAN1 link is healthy; all eight motor IDs responded. Red LEDs were cleared to green after the enable sequence.

## Current Container State & Motion Attempts (Jan 6, 2026)

- Docker image: Jazzy-based container (`openarm_jazzy`) built via `docker compose build`; runs with host networking and CAN FD access.
- CAN setup: Host config is CAN FD 1M/5M on can0 and can1; container accesses can0/can1 directly (network_mode: host, privileged). CAN0 and CAN1 both show active status (`<NOARP,UP,LOWER_UP,ECHO>`).
- Raw CAN enable/disable: Verified on both CAN0 and CAN1; all motor IDs 0x01–0x08 respond with 0x011–0x018 frames.
- ROS bringup: Controllers launch and activate, but joint trajectory to the gripper did not move hardware (action timeout previously observed).
- Direct motion attempts (J7, ID 0x07/0x17):
	- Method: OpenArmCAN Python MIT control inside container, kp=20, kd=1, target 0.785 rad (~45°), then back to 0, repeated command streaming; tested on CAN0 and CAN1.
	- Result: No observed motion; CAN1 motors returned to red afterward, likely due to fault/timeout after command stop. Re-enabling via raw `cansend` clears to green.
- Next focus: Keep continuous streaming for several seconds (100 Hz) while monitoring candump to catch status/fault bytes; confirm J7 ID mapping on CAN1 and clear faults if still red (power-cycle or disable→enable).
