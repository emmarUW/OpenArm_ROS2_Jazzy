#!/usr/bin/env python3
import openarm_can as oa
import time
import numpy as np

def main():
    can_port = "can0"
    print(f"Initializing OpenArm on {can_port}...")
    arm = oa.OpenArm(can_port, True) 

    motor_types = [
        oa.MotorType.DM8009, oa.MotorType.DM8009, # J1, J2
        oa.MotorType.DM4340, oa.MotorType.DM4340, # J3, J4
        oa.MotorType.DM4310, oa.MotorType.DM4310, oa.MotorType.DM4310  # J5, J6, J7
    ]
    send_ids = [0x01, 0x02, 0x03, 0x04, 0x05, 0x06, 0x07]
    recv_ids = [0x11, 0x12, 0x13, 0x14, 0x15, 0x16, 0x17]
    
    arm.init_arm_motors(motor_types, send_ids, recv_ids)
    arm.init_gripper_motor(oa.MotorType.DM4310, 0x08, 0x18)
    
    # MODERATE GAINS
    KPS = [100.0, 100.0, 50.0, 50.0, 30.0, 30.0, 30.0]
    KDS = [1.5, 1.5, 1.5, 1.5, 0.8, 0.8, 0.8]
    
    print("Enabling motors...")
    for _ in range(5):
        arm.enable_all()
        time.sleep(0.1)
    
    arm.refresh_all()
    arm.recv_all()
    
    motors = arm.get_arm().get_motors()
    current_qs = [m.get_position() for m in motors]
    start_pos_j7 = current_qs[6]
    
    target_delta = np.deg2rad(45)
    target_pos_j7 = start_pos_j7 + target_delta
    
    hz = 100
    duration = 3.0
    steps = int(duration * hz)
    
    print(f"Moving J7 to 45 deg at {hz} Hz...")
    
    def send_step(qs, idx):
        params = [oa.MITParam(kp, kd, q, 0.0, 0.0) for kp, kd, q in zip(KPS, KDS, qs)]
        arm.get_arm().mit_control_all(params)
        arm.recv_all()
        if idx % 20 == 0:
            m7 = motors[6]
            print(f"J7 Pos: {m7.get_position():.3f} | Torque: {m7.get_torque():.2f} | Enabled: {m7.is_enabled()}")

    start_time = time.perf_counter()
    for i in range(steps + 1):
        target_step_time = start_time + (i * (1.0 / hz))
        alpha = i / steps
        qs = list(current_qs)
        qs[6] = start_pos_j7 + (target_pos_j7 - start_pos_j7) * alpha
        send_step(qs, i)
        while time.perf_counter() < target_step_time:
            pass

    print("Holding at 45 deg...")
    dwell_hz = 50
    dwell_duration = 2.0
    dwell_steps = int(dwell_duration * dwell_hz)
    hold_qs = list(current_qs)
    hold_qs[6] = target_pos_j7
    dwell_start = time.perf_counter()
    for i in range(dwell_steps):
        target_step_time = dwell_start + (i * (1.0 / dwell_hz))
        send_step(hold_qs, i)
        while time.perf_counter() < target_step_time:
            pass

    print("Moving back...")
    back_start = time.perf_counter()
    for i in range(steps + 1):
        target_step_time = back_start + (i * (1.0 / hz))
        alpha = i / steps
        qs = list(current_qs)
        qs[6] = target_pos_j7 + (start_pos_j7 - target_pos_j7) * alpha
        send_step(qs, i)
        while time.perf_counter() < target_step_time:
            pass

    print("Finished. Disabling.")
    arm.disable_all()

if __name__ == "__main__":
    main()
