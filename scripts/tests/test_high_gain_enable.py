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
    arm.set_callback_mode_all(oa.CallbackMode.STATE)

    print("Sending Enable...")
    arm.enable_all()
    time.sleep(0.5)
    
    arm.recv_all()
    motors = arm.get_arm().get_motors()
    enabled = [m.is_enabled() for m in motors]
    print(f"Enabled (after enable_all): {enabled}")

    print("Sending MIT Control (Hold current pose with high gains)...")
    qs = [m.get_position() for m in motors]
    # Gains from calibration script
    KPS = [300.0, 300.0, 150.0, 150.0, 40.0, 40.0, 30.0]
    KDS = [2.5, 2.5, 2.5, 2.5, 0.8, 0.8, 0.8]
    
    for i in range(100):
        params = [oa.MITParam(kp, kd, q, 0.0, 0.0) for kp, kd, q in zip(KPS, KDS, qs)]
        arm.get_arm().mit_control_all(params)
        arm.recv_all()
        if i % 20 == 0:
            enabled = [m.is_enabled() for m in motors]
            print(f"Step {i} | Enabled: {enabled} | J7 pos: {np.rad2deg(motors[6].get_position()):.2f}")
        time.sleep(0.01)

    arm.disable_all()

if __name__ == "__main__":
    main()
