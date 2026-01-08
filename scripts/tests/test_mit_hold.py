#!/usr/bin/env python3
import openarm_can as oa
import time
import numpy as np

def main():
    can_port = "can0"
    print(f"Opening {can_port}...")
    arm = oa.OpenArm(can_port, True) 

    arm.init_arm_motors(
        [oa.MotorType.DM8009, oa.MotorType.DM8009, oa.MotorType.DM4340, oa.MotorType.DM4340,
         oa.MotorType.DM4310, oa.MotorType.DM4310, oa.MotorType.DM4310],
        [0x01, 0x02, 0x03, 0x04, 0x05, 0x06, 0x07],
        [0x11, 0x12, 0x13, 0x14, 0x15, 0x16, 0x17]
    )
    arm.init_gripper_motor(oa.MotorType.DM4310, 0x08, 0x18)
    arm.set_callback_mode_all(oa.CallbackMode.STATE)

    print("Enabling...")
    for _ in range(5):
        arm.enable_all()
        time.sleep(0.05)
    
    print("Reading current positions...")
    arm.recv_all()
    motors = arm.get_arm().get_motors()
    qs = [m.get_position() for m in motors]
    print(f"Current Positions (rad): {qs}")

    print("Sending MIT Command (Hold)...")
    # Low gains for safety
    params = [oa.MITParam(20.0, 0.5, q, 0.0, 0.0) for q in qs]
    arm.get_arm().mit_control_all(params)
    arm.recv_all()
    
    # Wait a bit and check again
    time.sleep(0.1)
    arm.recv_all()
    for i, m in enumerate(motors):
        print(f"J{i+1}: {np.rad2deg(m.get_position()):.2f} deg, Enabled: {m.is_enabled()}, Torque: {m.get_torque():.3f}")

if __name__ == "__main__":
    main()
