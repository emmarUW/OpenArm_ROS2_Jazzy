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
    for _ in range(20):
        arm.enable_all()
        time.sleep(0.01)
    
    arm.recv_all()
    motors = arm.get_arm().get_motors()
    qs_start = [m.get_position() for m in motors]
    print(f"Initial positions: {[f'{np.rad2deg(q):.2f}' for q in qs_start]} deg")

    KPS = [40.0, 40.0, 20.0, 20.0, 15.0, 15.0, 15.0]
    KDS = [1.0, 1.0, 1.0, 1.0, 0.6, 0.6, 0.6]
    
    target_pos_j7 = qs_start[6] + np.deg2rad(20)
    
    print("Moving J7...")
    for i in range(100):
        alpha = i / 100.0
        qs = list(qs_start)
        qs[6] = qs_start[6] + (target_pos_j7 - qs_start[6]) * alpha
        
        params = [oa.MITParam(kp, kd, q, 0.0, 0.0) for kp, kd, q in zip(KPS, KDS, qs)]
        arm.get_arm().mit_control_all(params)
        arm.recv_all()
        
        if i % 20 == 0:
            m7 = motors[6]
            print(f"Step {i} | J7: {np.rad2deg(m7.get_position()):.2f} deg | Enabled: {m7.is_enabled()}")
        time.sleep(0.01)

    print("Disabling.")
    arm.disable_all()

if __name__ == "__main__":
    main()
