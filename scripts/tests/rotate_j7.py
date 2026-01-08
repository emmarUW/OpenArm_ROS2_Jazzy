#!/usr/bin/env python3
import openarm_can as oa
import time
import numpy as np

def main():
    can_port = "can0"
    print(f"Initializing OpenArm on {can_port}...")
    arm = oa.OpenArm(can_port, True) # True for CAN FD

    # Standard IDs for OpenArm 7DOF
    motor_types = [oa.MotorType.DM4310] * 7
    send_ids = [0x01, 0x02, 0x03, 0x04, 0x05, 0x06, 0x07]
    recv_ids = [0x11, 0x12, 0x13, 0x14, 0x15, 0x16, 0x17]
    
    arm.init_arm_motors(motor_types, send_ids, recv_ids)
    
    # Initialize gripper just in case, though we won't use it
    arm.init_gripper_motor(oa.MotorType.DM4310, 0x08, 0x18)
    
    print("Enabling motors...")
    arm.enable_all()
    time.sleep(1)
    
    # Get initial positions
    arm.refresh_all()
    arm.recv_all()
    
    motors = arm.get_arm().get_motors()
    if len(motors) < 7:
        print(f"Error: Found only {len(motors)} motors, expected 7.")
        arm.disable_all()
        return

    j7_motor = motors[6]
    start_pos = j7_motor.get_position()
    print(f"J7 start position: {start_pos:.4f} rad ({np.rad2deg(start_pos):.2f} deg)")

    target_delta = np.deg2rad(45)
    target_pos = start_pos + target_delta
    
    print(f"Moving J7 to {np.rad2deg(target_pos):.2f} deg...")
    
    steps = 100
    duration = 2.0
    dt = duration / steps
    
    # Move to +45
    for i in range(steps + 1):
        alpha = i / steps
        q_cmd = start_pos + (target_pos - start_pos) * alpha
        # Using MIT control for smooth motion
        # Params: kp, kd, pos, vel, torque
        # Using values similar to calibration script (kp=52, kd=1.5)
        arm.get_arm().mit_control_one(6, oa.MITParam(20.0, 1.0, q_cmd, 0.0, 0.0))
        arm.recv_all()
        time.sleep(dt)

    print("Reached target. Dwelling for 1 second...")
    time.sleep(1.0)

    print("Moving back to start position...")
    # Move back to start
    for i in range(steps + 1):
        alpha = i / steps
        q_cmd = target_pos + (start_pos - target_pos) * alpha
        arm.get_arm().mit_control_one(6, oa.MITParam(20.0, 1.0, q_cmd, 0.0, 0.0))
        arm.recv_all()
        time.sleep(dt)

    print("Finished motion. Disabling motors.")
    arm.disable_all()

if __name__ == "__main__":
    main()
