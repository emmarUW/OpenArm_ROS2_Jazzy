#!/usr/bin/env python3
import openarm_can as oa
import time
import numpy as np
import sys

def main():
    can_port = "can0"
    print(f"Initializing OpenArm on {can_port} (Hold & Monitor Mode)...")
    arm = oa.OpenArm(can_port, True) 

    # 7 DOF + Gripper
    motor_types = [oa.MotorType.DM4310] * 7
    send_ids = [0x01, 0x02, 0x03, 0x04, 0x05, 0x06, 0x07]
    recv_ids = [0x11, 0x12, 0x13, 0x14, 0x15, 0x16, 0x17]
    
    arm.init_arm_motors(motor_types, send_ids, recv_ids)
    arm.init_gripper_motor(oa.MotorType.DM4310, 0x08, 0x18)
    
    KP = 52.0
    KD = 1.5
    
    print("Enabling all motors...")
    arm.enable_all()
    time.sleep(1)
    
    # Get current position
    arm.refresh_all()
    arm.recv_all()
    
    motors = arm.get_arm().get_motors()
    if len(motors) < 7:
        print(f"Error: Found only {len(motors)} motors.")
        return

    # Target J7 to 45 degrees relative to its current (which should be ~0)
    current_pos = motors[6].get_position()
    target_pos = current_pos + np.deg2rad(45)
    
    print(f"Holding J7 at {np.rad2deg(target_pos):.2f} degrees.")
    print("Press Ctrl+C to stop.")

    hz = 250
    dt = 1.0 / hz
    
    # First move to 45 slowly
    move_duration = 2.0
    move_steps = int(move_duration * hz)
    for i in range(move_steps):
        alpha = i / move_steps
        q_cmd = current_pos + (target_pos - current_pos) * alpha
        # Send full command vector to keep all motors alive
        params = [oa.MITParam(0, 0, 0, 0, 0)] * 7
        params[6] = oa.MITParam(KP, KD, q_cmd, 0.0, 0.0)
        arm.get_arm().mit_control_all(params)
        arm.recv_all()
        time.sleep(dt)

    print("Now holding at 45. Monitoring enabled status...")
    
    # Hold loop
    try:
        count = 0
        while True:
            params = [oa.MITParam(0, 0, 0, 0, 0)] * 7
            params[6] = oa.MITParam(KP, KD, target_pos, 0.0, 0.0)
            arm.get_arm().mit_control_all(params)
            arm.recv_all()
            
            if count % hz == 0: # Every second
                all_motors = arm.get_arm().get_motors()
                j7 = all_motors[6]
                print(f"J7 Pos: {np.rad2deg(j7.get_position()):.2f} | Enabled: {j7.is_enabled()} | Torque: {j7.get_torque():.2f}")
                if not j7.is_enabled():
                    print("WARNING: J7 Motor reported DISABLED state!")
            
            count += 1
            time.sleep(dt)
            
    except KeyboardInterrupt:
        print("\nStopping...")
    finally:
        print("Disabling all.")
        arm.disable_all()

if __name__ == "__main__":
    main()
