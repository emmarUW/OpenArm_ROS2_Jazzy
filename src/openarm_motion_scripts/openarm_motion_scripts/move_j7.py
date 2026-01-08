#!/usr/bin/env python3
import openarm_can as oa
import time
import numpy as np
import argparse

def move_joint_safely(openarm, comp, joint_id, delta_rad, interp_time=2.0, kp=52.0, kd=1.5):
    """
    Interpolates a single joint from its current position to a new position.
    This is based on the 'interpolate' function from the calibration script.
    """
    idx = int(joint_id)
    
    # First, ensure we have the latest motor state
    openarm.recv_all()
    m = comp.get_motors()[idx]
    q0 = m.get_position()
    q1 = q0 + float(delta_rad)
    
    print(f"[INFO] Moving Joint {joint_id}: from {q0:.3f} rad to {q1:.3f} rad...")

    # Interpolation settings
    n_steps = 500
    dt = interp_time / n_steps

    for i in range(n_steps + 1):
        alpha = i / n_steps
        q_target = q0 + (q1 - q0) * alpha
        
        # Send the command for the single joint
        comp.mit_control_one(idx, oa.MITParam(kp, kd, q_target, 0.0, 0.0))
        
        # Receive feedback and sleep
        openarm.recv_all()
        time.sleep(dt)
    
    print(f"[INFO] Move complete. Final position: {comp.get_motors()[idx].get_position():.3f} rad")

def main():
    parser = argparse.ArgumentParser(description='Move a single joint of the OpenArm.')
    parser.add_argument('--canport', type=str, required=True, help='CAN interface name, e.g., can0 or can1')
    args = parser.parse_args()

    # --- 1. Initialization ---
    # Initialize OpenArm with CAN FD enabled
    openarm = oa.OpenArm(args.canport, use_can_fd=True)
    
    # Initialize the 7 arm motors and 1 gripper motor
    openarm.init_arm_motors(
        [oa.MotorType.DM8009, oa.MotorType.DM8009, oa.MotorType.DM4340, oa.MotorType.DM4340,
         oa.MotorType.DM4310, oa.MotorType.DM4310, oa.MotorType.DM4310],
        [0x01, 0x02, 0x03, 0x04, 0x05, 0x06, 0x07],
        [0x11, 0x12, 0x13, 0x14, 0x15, 0x16, 0x17]
    )
    openarm.init_gripper_motor(oa.MotorType.DM4310, 0x08, 0x18)
    
    # Set motors to send state feedback
    openarm.set_callback_mode_all(oa.CallbackMode.STATE)
    print(f"[INFO] Initialized OpenArm on {args.canport}")

    try:
        # --- 2. Enable and Hold ---
        print("[INFO] Enabling motors...")
        openarm.enable_all()
        time.sleep(0.1) # Short pause after enabling

        # CRITICAL STEP: Immediately command motors to hold their current position.
        # This prevents them from faulting after being enabled.
        print("[INFO] Reading initial motor states and sending 'hold position' command.")
        openarm.recv_all()
        arm = openarm.get_arm()
        grip = openarm.get_gripper()
        
        initial_arm_q = [m.get_position() for m in arm.get_motors()]
        initial_grip_q = [m.get_position() for m in grip.get_motors()]

        # Use gains from the calibration script for holding
        arm_gains = [
            (300, 2.5), (300, 2.5), (150, 2.5), (150, 2.5), 
            (40, 0.8), (40, 0.8), (30, 0.8)
        ]
        grip_gains = [(10.0, 0.9)]

        arm_params = [oa.MITParam(kp, kd, q, 0.0, 0.0) for (kp, kd), q in zip(arm_gains, initial_arm_q)]
        grip_params = [oa.MITParam(kp, kd, q, 0.0, 0.0) for (kp, kd), q in zip(grip_gains, initial_grip_q)]
        
        arm.mit_control_all(arm_params)
        grip.mit_control_all(grip_params)
        openarm.recv_all()
        print("[INFO] Motors enabled and holding position.")
        time.sleep(1.0) # Pause to observe the hold

        # --- 3. Perform Movement ---
        j7_id = 6 # Joint J7 is index 6
        move_angle_deg = 45.0
        move_angle_rad = np.deg2rad(move_angle_deg)

        # Move J7 +45 degrees
        move_joint_safely(openarm, arm, j7_id, move_angle_rad, interp_time=3.0, kp=40, kd=1.0)
        time.sleep(1.5)

        # Move J7 -45 degrees (back to start)
        move_joint_safely(openarm, arm, j7_id, -move_angle_rad, interp_time=3.0, kp=40, kd=1.0)
        time.sleep(1.5)

    except KeyboardInterrupt:
        print("\n[INFO] Ctrl+C pressed.")
    finally:
        # --- 4. Disable ---
        print("[INFO] Disabling motors and exiting.")
        openarm.disable_all()

if __name__ == "__main__":
    main()
