#!/usr/bin/env python3
import openarm_can as oa
import time
import numpy as np

def main():
    can_port = "can0"
    arm = oa.OpenArm(can_port, True) 

    motor_types = [
        oa.MotorType.DM8009, oa.MotorType.DM8009,
        oa.MotorType.DM4340, oa.MotorType.DM4340,
        oa.MotorType.DM4310, oa.MotorType.DM4310, oa.MotorType.DM4310
    ]
    send_ids = [0x01, 0x02, 0x03, 0x04, 0x05, 0x06, 0x07]
    recv_ids = [0x11, 0x12, 0x13, 0x14, 0x15, 0x16, 0x17]
    
    arm.init_arm_motors(motor_types, send_ids, recv_ids)
    
    print("Enabling...")
    arm.enable_all()
    time.sleep(1)
    
    KPS = [50.0] * 7
    KDS = [1.0] * 7
    
    arm.refresh_all()
    arm.recv_all()
    motors = arm.get_arm().get_motors()
    start_qs = [m.get_position() for m in motors]
    
    duration = 5.0
    hz = 200
    steps = int(duration * hz)
    
    packet_counts = [0] * 7
    start_time = time.perf_counter()
    
    print(f"Monitoring 7 motors at {hz} Hz for {duration} seconds...")
    
    for i in range(steps):
        target_step_time = start_time + (i * (1.0 / hz))
        
        params = [oa.MITParam(kp, kd, q, 0.0, 0.0) for kp, kd, q in zip(KPS, KDS, start_qs)]
        arm.get_arm().mit_control_all(params)
        
        # We need a way to count packets. 
        # Since the library doesn't expose it, we check for position changes or use candump externally.
        arm.recv_all()
        
        while time.perf_counter() < target_step_time:
            pass
            
    # Measure bus load with candump in background maybe?
    # Actually, let's just use the 'dropping' clue.
    
    print("Finished monitoring. Disabling.")
    arm.disable_all()

if __name__ == "__main__":
    main()
