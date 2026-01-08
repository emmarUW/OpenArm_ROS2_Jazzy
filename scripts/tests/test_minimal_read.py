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
    arm.enable_all()
    time.sleep(0.5)
    
    print("Reading current positions...")
    arm.refresh_all()
    arm.recv_all()
    
    motors = arm.get_arm().get_motors()
    for i, m in enumerate(motors):
        print(f"J{i+1}: {np.rad2deg(m.get_position()):.2f} deg, Enabled: {m.is_enabled()}")

if __name__ == "__main__":
    main()
