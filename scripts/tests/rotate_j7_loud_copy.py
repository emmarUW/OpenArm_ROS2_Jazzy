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

    KPS = [100.0, 100.0, 50.0, 50.0, 30.0, 30.0, 30.0]
    KDS = [1.5, 1.5, 1.5, 1.5, 0.8, 0.8, 0.8]

    for _ in range(5):
        arm.enable_all()
        time.sleep(0.05)
    
    arm.recv_all()
    motors = arm.get_arm().get_motors()
    qs_start = [m.get_position() for m in motors]
    
    start_time = time.perf_counter()
    duration = 3.0
    hz = 100
    steps = int(duration * hz)

    print("Moving J7...")
    for i in range(steps + 1):
        target_step_time = start_time + (i * (1.0 / hz))
        alpha = i / steps
        qs = list(qs_start)
        qs[6] = qs_start[6] + np.deg2rad(45) * alpha
        
        params = [oa.MITParam(kp, kd, q, 0.0, 0.0) for kp, kd, q in zip(KPS, KDS, qs)]
        arm.get_arm().mit_control_all(params)
        arm.recv_all()
        
        if i % 20 == 0:
            print(f"J7: {np.rad2deg(motors[6].get_position()):.2f}°")
        
        while time.perf_counter() < target_step_time:
            pass

    arm.disable_all()

if __name__ == "__main__":
    main()
