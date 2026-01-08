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

    print("\n[STEP 1] Forcing DISABLE on all motors (Resetting internal state)...")
    for _ in range(10):
        for arm in arms.values():
            arm.disable_all()
        time.sleep(0.05)

    print("\n[STEP 2] Sending ENABLE to all motors...")
    for _ in range(20):
        for arm in arms.values():
            arm.enable_all()
        time.sleep(0.05)

    print("\n[STEP 3] Verifying Status...")
    all_enabled = True
    for interface, arm in arms.items():
        arm.refresh_all()
        arm.recv_all()
        motors = arm.get_arm().get_motors()
        enabled = [m.is_enabled() for m in motors]
        print(f"[{interface}] Enabled: {enabled}")
        if not all(enabled):
            all_enabled = False
    
    if all_enabled:
        print("\nSUCCESS: All motors are correctly reporting ENABLED state.")
    else:
        print("\nWARNING: Some motors are still reporting DISABLED state.")

if __name__ == "__main__":
    main()
