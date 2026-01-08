# OpenArm ROS 2 Jazzy Suite

This repository contains the complete software stack for the OpenArm robotic platform, migated to **ROS 2 Jazzy (Ubuntu 24.04)** for enhanced stability and modern control features on NVIDIA AArch64 platforms (Orin/Thor).

## 🚀 Quick Start (Cold Boot)

Standard operating procedure for bringing up the arms:

1.  **Hardware Power Cycle**: Ensure both arms are powered OFF, then ON.
2.  **Environment Check**: Run the master bringup script from the host:
    ```bash
    ./openarm_full_bringup.sh
    ```
    *This will reset Docker, verify host CAN interfaces (can0/can1), and run the bimanual initialization sequence.*

---

## 🏗 System Architecture

- **OS**: Ubuntu 24.04 (Host) + Docker (ROS 2 Jazzy).
- **Control Interface**: Custom ROS 2 Hardware Interface (`openarm_hardware`) using MIT-style control.
- **Protocol**: SocketCAN FD (1M/5M bitrate) for Damiao v10 actuators.
- **Kinematics**: Unified URDF for bimanual operation with automatic joint mirroring.

## 📦 Prerequisites

### 1. Hardware
- NVIDIA Jetson Orin or Thor (or other AArch64 Linux host).
- Dual SocketCAN FD adapters (PEAK-CAN FD recommended).
- 2x OpenArm assemblies with Damiao v10 motors.

### 2. Software (Host)
- Docker & Docker Compose.
- `can-utils` (for host-side diagnostics).

---

## 🔧 Installation & Configuration

### 1. Host CAN Setup
The motors require a specific bitrate (1M/5M FD). To automate this, add the following UDEV rule:

```bash
# /etc/udev/rules.d/99-pcan-fd.rules
ACTION=="add", SUBSYSTEM=="net", ENV{ID_VENDOR_ID}=="0c72", ENV{ID_MODEL_ID}=="0011", RUN+="/usr/sbin/ip link set %k up type can bitrate 1000000 dbitrate 5000000 fd on sample-point 0.8 dsample-point 0.8"
```

### 2. Docker Workspace Installation
Clone the repository and build the container image. This process ensures all ROS 2 Jazzy dependencies and `openarm_can` bindings are correctly installed for the AArch64 architecture.

```bash
# Clone the workspace
git clone <your-repo-url> openarm_ws
cd openarm_ws

# Build the Docker image (this may take several minutes)
docker compose build

# Once built, you can start the system using the bringup script:
./openarm_full_bringup.sh
```

---

## 🛠 Operation Manual

### Launching the ROS 2 Stack
The `docker-launch-openarm.sh` script automates the cleanup and launch:
```bash
./docker-launch-openarm.sh
```

### Key Performance Settings (Optimized)
We have perfomed limited tuning of the system for high stiffness without high-frequency noise:
- **Kp**: 45.0
- **Kd**: 1.0 (Reduced from 3.0 to mitigate acoustic whine)
- **Joint Multipliers**: Applied in C++ driver for left-arm mirroring.

### Bimanual Mirroring
The system handles mirrored arms using a dual-layer approach:
1. **Kinematic Inversion**: Handled in `src/openarm_description/urdf/arm/openarm_arm.xacro` using `${reflect}` axis logic.
2. **Signal Inversion**: Handled in `src/openarm_ros2/openarm_hardware/src/v10_simple_hardware.cpp` to ensure command and feedback signs match ROS expectations.

---

## ⚡ NVIDIA Thor Platform Porting Guide

When porting this repository to the **NVIDIA Thor** platform, keep the following in mind:

1. **Docker Platform**: Ensure `docker-compose.yml` maintains `platform: linux/arm64`.
2. **SocketCAN Interface**: Thor might identify CAN interfaces differently (e.g., `mttcan`). Verify interface names using `ip link show` and update `src/openarm_ros2/openarm_bringup/config/openarm_controllers.yaml` if necessary.
3. **Real-time Kernel**: For optimal control stability, use a kernel with `PREEMPT_RT` enabled.
4. **Library Compatibility**: Jazzy/Noble is the current standard. Do not downgrade to Foxy/Ubuntu 20.04 as it lacks optimized ARMv9 instructions used in Thor.

---

## 🗺 Roadmap
- [ ] **Mello Gello Integration**: Passthrough teleoperation using passive leader arms.
- [ ] **Meta Quest Backend**: Teleoperation via ROS 2 Bridge.
- [ ] **AI Integration**: Training data collection for bimanual manipulation.

---

## 📄 License & Attribution
Developed for the OpenArm project. 
Maintainer: **Emma R** (@emmarUW)
