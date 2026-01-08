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
    for _ in range(50):
        arm.enable_all()
        # Also send MIT commands to keep them awake (using 0 pos initially)
        params = [oa.MITParam(0.0, 0.0, 0.0, 0.0, 0.0) for _ in range(7)]
        arm.get_arm().mit_control_all(params)
        arm.recv_all()
        time.sleep(0.01)
    
    print("Pre-reading initial pose...")
    arm.recv_all()
    motors = arm.get_arm().get_motors()
    qs_start = []
    for m in motors:
        q = m.get_position()
        qs_start.append(q)
    
    print(f"Read positions (deg): {[np.rad2deg(q) for q in qs_start]}")
    enabled = [m.is_enabled() for m in motors]
    print(f"Enabled states: {enabled}")

    if not any(enabled):
        print("WARNING: No motors enabled! Attempting one last forceful enable...")
        arm.enable_all()
        time.sleep(0.1)
        arm.recv_all()

    # Use conservative but sufficient gains
    KPS = [100.0, 100.0, 50.0, 50.0, 30.0, 30.0, 30.0]
    KDS = [1.0, 1.0, 1.0, 1.0, 0.4, 0.4, 0.4]
    
    def send_step(qs, idx=None):
        params = [oa.MITParam(kp, kd, q, 0.0, 0.0) for kp, kd, q in zip(KPS, KDS, qs)]
        arm.get_arm().mit_control_all(params)
        arm.recv_all()
        if idx is not None and idx % 20 == 0:
            m7 = motors[6]
            print(f"J7: {np.rad2deg(m7.get_position()):.2f} deg | Enabled: {m7.is_enabled()}")

    print("Sending move command...")
    target_pos_j7 = qs_start[6] + np.deg2rad(30)
    
    for i in range(100):
        alpha = i / 100.0
        qs = list(qs_start)
        qs[6] = qs_start[6] + (target_pos_j7 - qs_start[6]) * alpha
        send_step(qs, i)
        time.sleep(0.01)

    print("Holding...")
    for i in range(50):
        qs = list(qs_start)
        qs[6] = target_pos_j7
        send_step(qs)
        time.sleep(0.01)

    print("Disabling.")
    arm.disable_all()

if __name__ == "__main__":
    main()
