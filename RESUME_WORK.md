# OpenArm Project Resume (Jan 7, 2026)

## 🏁 Summary of Recent Accomplishments
1.  **Transition to ROS 2 Jazzy (Dockerized):** Successfully moved from host-level ROS Foxy to a containerized **ROS 2 Jazzy (Ubuntu 24.04 Noble)** environment. This resolves dependency conflicts on the NVIDIA Orin and provides a modern base for control.
2.  **ARM64 Compatibility:** Configured Docker to explicitly target `linux/arm64` to prevent "exec format errors" and ensure native performance.
3.  **Cross-Arm Calibration:** Completed full mechanical-stop calibration for **both** arms:
    *   **can0** (Right Arm)
    *   **can1** (Left Arm)
4.  **Hardware Binding:** Installed `openarm_can` Python bindings directly into the Jazzy environment, enabling joint-level control from within the container.
5.  **Acoustic Noise Mitigation:** Reduced derivative gains ($K_d$) from 3.0+ down to **0.4 - 1.0** range, significantly reducing high-frequency motor whine.
6.  **Automated CAN Configuration (UDEV):** Implemented a persistent `udev` rule on the host to automatically set bitrates (1M/5M FD) and bring up `can0`/`can1` upon plug-in, removing the need for manual `sudo ip link` commands.

## 🐳 Docker & ROS Jazzy Setup
This setup differs from the standard online guidance (which usually targets Foxy/Ubuntu 20.04):

### 1. Dockerfile Logic
*   **Base Image:** Uses `ros:jazzy-ros-base` to ensure compatibility with Ubuntu 24.04 library versions (especially `libglib2.0-dev`).
*   **Python Bindings:** Due to PEP 668 (externally managed environments) in Ubuntu 24.04, the bindings must be installed using:
    `pip3 install . --break-system-packages`
*   **Dependencies:** Explicitly includes `can-utils`, `iproute2`, and `python3-numpy` for diagnostic and control scripts.

### 2. Docker Compose (Critical for Hardware Access)
*   **Network:** `network_mode: host` is required for the container to see the host's SocketCAN interfaces (`can0`, `can1`).
*   **Privileged:** `privileged: true` is necessary for raw socket access.
*   **Volumes:** The entire workspace root is mapped (`- .:/root/openarm_ws:rw`) to allow persistent editing of scripts and builds.

### 3. CAN Configuration
The Damiao motors require specific FD settings to communicate reliably at high frequencies (1M base / 5M FD).

**Automated Setup (Host):**
A `udev` rule has been added at `/etc/udev/rules.d/99-pcan-fd.rules` to handle this automatically:
```bash
ACTION=="add", SUBSYSTEM=="net", ENV{ID_VENDOR_ID}=="0c72", ENV{ID_MODEL_ID}=="0011", RUN+="/usr/sbin/ip link set %k up type can bitrate 1000000 dbitrate 5000000 fd on sample-point 0.8 dsample-point 0.8"
```

## 🛠 Current Status (Updated Jan 8, 2026)
*   **Environment:** ROS 2 Jazzy Docker container is fully operational on NVIDIA Orin.
*   **Safety Gains:** Stabilized at $K_p \approx 45$. This provides a balance between control stiffness and acoustic comfort, removing the high-frequency vibration observed at higher gains.
*   **Arm Motion:** Verified bimanual control. Both arms successfully executed trajectories with 100% kinematic alignment.
*   **Bimanual Mirroring (Fixed):** Corrected the "Joint 1 Backward" issue on the left arm. This required a dual-layer fix:
    *   **Kinematic Layer:** URDF axis set to `0 0 ${reflect}` in [openarm_arm.xacro](src/openarm_description/urdf/arm/openarm_arm.xacro).
    *   **Driver Layer:** Inversion multipliers (`-1.0`) applied to J1/J7 in [v10_simple_hardware.cpp](src/openarm_ros2/openarm_hardware/src/v10_simple_hardware.cpp) for the `left_` prefix.
*   **Bringup Automation:** Implemented `full_system_test.sh` for cold-starts and integrated a hardware power cycle safety prompt to clear persistent motor error states.

## 🚀 Roadmap: Mello Gello & Meta Quest Teleop
The next phase shifts from hardware validation to **Teleoperation**.
*   **Target Device:** [Mello Gello](https://github.com/personalrobotics/mellogello) (Passive Potentiometer-based leader).
*   **Objective:** Create a ROS 2 node that ingests joint values from the Mello Gello hardware/Meta Quest and publishes `FollowJointTrajectory` or `JointGroupPosition` goals to the OpenArms.
*   **Hardware Interface:** We will design a custom backend to bridge the Mello Gello's MCU data into the ROS 2 workspace.

## 🛠 Recent Changes (Development Layer)
### C++ Hardware Interface
The `openarm_hardware` package now explicitly handles bimanual mirroring:
*   **`joint_multipliers_`**: A new vector in the hardware interface that applies `1:1` or `-1:1` scaling based on the `arm_prefix` parameter. This ensures that high-level ROS commands are consistent across both arms while the physical motors receive the correct directional pulses.
*   **Stability Resolution:** A previous jitter incident caused by manual C++ sign inversion was resolved by unifying the inversion logic (both command and feedback) into a single multiplier system in the driver, matching the URDF axis inversion.

### Persistence & Deployment
*   **Hard Reset script:** `hard_reset_arms.py` is now a mandatory part of the initialization sequence.
*   **Docker Portability:** The workspace is structured to be "Cold-Start Ready" on any AArch64 device (Orin/Thor) running SocketCAN.

---

## 📦 GitHub & Hardware Porting Notes
*   *Refer to the latest AI transcript for detailed instructions on preparing the repo for GitHub and porting to NVIDIA Thor.*

---
**Resume Prompt for Copilot:**
"Resume session on OpenArm project. The system is stable with bimanual mirroring correctly aligned between the URDF and the ROS2 hardware driver. Performance gains are at Kp=45. The next task is to integrate the Mello Gello or Meta Quest teleop backend."

---
*Note: Always source the workspace inside the container: `source /root/openarm_ws/install/setup.bash`*
