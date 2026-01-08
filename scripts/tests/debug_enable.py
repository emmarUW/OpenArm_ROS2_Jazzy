#!/usr/bin/env python3
import openarm_can as oa
import time

def main():
    can_port = "can0"
    print(f"Opening {can_port}...")
    arm = oa.OpenArm(can_port, True) 

    motor_types = [
        oa.MotorType.DM8009, oa.MotorType.DM8009,
        oa.MotorType.DM4340, oa.MotorType.DM4340,
        oa.MotorType.DM4310, oa.MotorType.DM4310, oa.MotorType.DM4310
    ]
    send_ids = [0x01, 0x02, 0x03, 0x04, 0x05, 0x06, 0x07]
    recv_ids = [0x11, 0x12, 0x13, 0x14, 0x15, 0x16, 0x17]
    
    arm.init_arm_motors(motor_types, send_ids, recv_ids)
    arm.init_gripper_motor(oa.MotorType.DM4310, 0x08, 0x18)
    
    print("Setting callback mode to STATE...")
    arm.set_callback_mode_all(oa.CallbackMode.STATE)
    
    print("Sending ENABLE commands...")
    for i in range(10):
        arm.enable_all()
        time.sleep(0.05)
    
    print("Refreshing state...")
    arm.recv_all()
    
    motors = arm.get_arm().get_motors()
    enabled_count = 0
    for i, m in enumerate(motors):
        en = m.is_enabled()
        if en: enabled_count += 1
        print(f"Motor J{i+1}: ID=0x{send_ids[i]:02x} | Enabled={en} | Pos={m.get_position():.3f}")
    
    gripper_motors = arm.get_gripper().get_motors()
    if gripper_motors:
        gm = gripper_motors[0]
        print(f"Gripper: Enabled={gm.is_enabled()} | Pos={gm.get_position():.3f}")
    
    print(f"Total enabled: {enabled_count}/7")

if __name__ == "__main__":
    main()
