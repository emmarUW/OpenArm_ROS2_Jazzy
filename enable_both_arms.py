#!/usr/bin/env python3
import openarm_can as oa
import time
import numpy as np

def setup_arm(interface):
    print(f"\n--- Initializing {interface} ---")
    arm = oa.OpenArm(interface, True)
    arm.init_arm_motors(
        [oa.MotorType.DM8009, oa.MotorType.DM8009, oa.MotorType.DM4340, oa.MotorType.DM4340,
         oa.MotorType.DM4310, oa.MotorType.DM4310, oa.MotorType.DM4310],
        [0x01, 0x02, 0x03, 0x04, 0x05, 0x06, 0x07],
        [0x11, 0x12, 0x13, 0x14, 0x15, 0x16, 0x17]
    )
    arm.init_gripper_motor(oa.MotorType.DM4310, 0x08, 0x18)
    arm.set_callback_mode_all(oa.CallbackMode.STATE)
    return arm

def main():
    arms = {
        "can0": setup_arm("can0"),
        "can1": setup_arm("can1")
    }

    print("\nSending Enable to ALL motors on BOTH buses...")
    for _ in range(20):
        for interface, arm in arms.items():
            arm.enable_all()
        time.sleep(0.01)

    print("\nReading Status...")
    for interface, arm in arms.items():
        arm.refresh_all()
        arm.recv_all()
        motors = arm.get_arm().get_motors()
        enabled = [m.is_enabled() for m in motors]
        print(f"[{interface}] Enabled: {enabled}")
        pos = [np.rad2deg(m.get_position()) for m in motors]
        print(f"[{interface}] Pos (deg): {[f'{p:.2f}' for p in pos]}")

if __name__ == "__main__":
    main()
