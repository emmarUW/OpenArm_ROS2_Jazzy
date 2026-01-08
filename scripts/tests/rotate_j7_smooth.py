#!/usr/bin/env python3
import openarm_can as oa
import time
import numpy as np

def main():
    can_port = "can0"
    print(f"Initializing OpenArm on {can_port} (High Frequency Mode)...")
    arm = oa.OpenArm(can_port, True) 

    # CORRECT MOTOR TYPES from calibration script
    motor_types = [
        oa.MotorType.DM8009, oa.MotorType.DM8009, # J1, J2
        oa.MotorType.DM4340, oa.MotorType.DM4340, # J3, J4
        oa.MotorType.DM4310, oa.MotorType.DM4310, oa.MotorType.DM4310  # J5, J6, J7
    ]
    send_ids = [0x01, 0x02, 0x03, 0x04, 0x05, 0x06, 0x07]
    recv_ids = [0x11, 0x12, 0x13, 0x14, 0x15, 0x16, 0x17]
    
    arm.init_arm_motors(motor_types, send_ids, recv_ids)
    arm.init_gripper_motor(oa.MotorType.DM4310, 0x08, 0x18)
    
    # DRASTICALLY LOWER GAINS for testing oscillation vs jitter
    # Using 1/10th of calibration gains
    KPS = [30.0, 30.0, 15.0, 15.0, 10.0, 10.0, 10.0]
    KDS = [1.0, 1.0, 1.0, 1.0, 0.5, 0.5, 0.5]
    
    print("Enabling motors...")
    arm.enable_all()
    time.sleep(0.5)
    
    arm.refresh_all()
    arm.recv_all()
    
    motors = arm.get_arm().get_motors()
    current_qs = [m.get_position() for m in motors]
    start_pos_j7 = current_qs[6]
    
    target_delta = np.deg2rad(45)
    target_pos_j7 = start_pos_j7 + target_delta
    
    # Frequency: 150 Hz (slower, safer)
    duration = 3.0
    hz = 150
    steps = int(duration * hz)
    
    print(f"Moving J7 to 45 deg at {hz} Hz (Low Gain Test)...")
    
    def send_step(qs):
        params = [oa.MITParam(kp, kd, q, 0.0, 0.0) for kp, kd, q in zip(KPS, KDS, qs)]
        arm.get_arm().mit_control_all(params)
        arm.recv_all()
        
        # ACTIVE RE-ENABLE AND STATUS PRINT
        for idx, motor in enumerate(arm.get_arm().get_motors()):
            enabled = motor.is_enabled()
            fault = motor.get_state_trotor()
            # If motor disabled itself during motion, it's a fault
            if not enabled:
                 arm.enable_all() # Try to recover
            
            if fault != 0:
                 # Print only once every 50 steps to avoid flooding
                 if i % 30 == 0:
                     print(f"J{idx+1} Fault: {fault} | T:{motor.get_torque():.2f} | P:{motor.get_position():.3f}")

    # Move to +45
    start_time = time.perf_counter()
    for i in range(steps + 1):
        target_step_time = start_time + (i * (1.0 / hz))
        
        alpha = i / steps
        qs = list(current_qs)
        qs[6] = start_pos_j7 + (target_pos_j7 - start_pos_j7) * alpha
        
        send_step(qs)
        
        while time.perf_counter() < target_step_time:
            pass

    print("Reached target. Dwelling (Holding all)...")
    dwell_hz = 100
    dwell_duration = 2.0
    dwell_steps = int(dwell_duration * dwell_hz)
    dwell_start_time = time.perf_counter()
    
    hold_qs = list(current_qs)
    hold_qs[6] = target_pos_j7
    
    for i in range(dwell_steps):
        target_step_time = dwell_start_time + (i * (1.0 / dwell_hz))
        send_step(hold_qs)
        while time.perf_counter() < target_step_time:
            pass

    print("Moving back...")
    back_qs = list(current_qs)
    back_start_time = time.perf_counter()
    for i in range(steps + 1):
        target_step_time = back_start_time + (i * (1.0 / hz))
        
        alpha = i / steps
        qs = list(current_qs)
        qs[6] = target_pos_j7 + (start_pos_j7 - target_pos_j7) * alpha
        
        send_step(qs)
        
        while time.perf_counter() < target_step_time:
            pass

    print("Finished. Disabling.")
    arm.disable_all()

if __name__ == "__main__":
    main()
