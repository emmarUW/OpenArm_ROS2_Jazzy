#!/usr/bin/env python3
import openarm_can as oa
import time
import numpy as np

def setup_arm(interface):
    print(f"Initializing {interface}...")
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

    print("\n1. Enabling both arms...")
    for _ in range(50):
        for arm in arms.values():
            arm.enable_all()
        time.sleep(0.01)

    print("\n2. Reading current pose...")
    for arm in arms.values():
        arm.refresh_all()
        arm.recv_all()
    
    poses = {}
    for name, arm in arms.items():
        motors = arm.get_arm().get_motors()
        q = [m.get_position() for m in motors]
        poses[name] = q
        print(f"[{name}] Starting Pose (deg): {[f'{np.rad2deg(p):.2f}' for p in q]}")

    print("\n3. Holding position for 5 seconds (200Hz)...")
    kp = [100, 100, 50, 50, 30, 30, 30]
    kd = [1.0, 1.0, 1.0, 1.0, 0.4, 0.4, 0.4]
    
    start_time = time.time()
    count = 0
    while time.time() - start_time < 5.0:
        for name, arm in arms.items():
            q_target = poses[name]
            params = [oa.MITParam(kp[i], kd[i], q_target[i], 0.0, 0.0) for i in range(7)]
            arm.get_arm().mit_control_all(params)
            arm.recv_all()
        count += 1
        time.sleep(0.005) # 200Hz

    print(f"\nDone. Sent {count} command loops.")
    print("Disabling both arms...")
    for arm in arms.values():
        arm.disable_all()

if __name__ == "__main__":
    main()
