#!/usr/bin/env python3
import openarm_can as oa
import time
import numpy as np

def main():
    can_port = "can0"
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
    time.sleep(0.1)
    arm.recv_all()
    
    comp = arm.get_arm()
    m7 = comp.get_motors()[6]
    q0 = m7.get_position()
    print(f"Start pos: {np.rad2deg(q0):.2f}°")

    print("Moving J7 with mit_control_one...")
    for i in range(100):
        target_q = q0 + np.deg2rad(45 * (i/100.0))
        comp.mit_control_one(6, oa.MITParam(30.0, 0.8, target_q, 0.0, 0.0))
        arm.recv_all()
        if i % 20 == 0:
            print(f"J7 Pos: {np.rad2deg(m7.get_position()):.2f}°")
        time.sleep(0.01)

    print("Finished.")
    arm.disable_all()

if __name__ == "__main__":
    main()
