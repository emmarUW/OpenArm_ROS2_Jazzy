#!/usr/bin/env python3
import openarm_can as oa
import time

def main():
    can_port = "can1"
    arm = oa.OpenArm(can_port, True) 
    arm.init_arm_motors(
        [oa.MotorType.DM8009, oa.MotorType.DM8009, oa.MotorType.DM4340, oa.MotorType.DM4340,
         oa.MotorType.DM4310, oa.MotorType.DM4310, oa.MotorType.DM4310],
        [0x01, 0x02, 0x03, 0x04, 0x05, 0x06, 0x07],
        [0x11, 0x12, 0x13, 0x14, 0x15, 0x16, 0x17]
    )
    arm.set_callback_mode_all(oa.CallbackMode.STATE)

    print("Attempting to enable motors...")
    motors = arm.get_arm().get_motors()
    
    for i in range(50):
        arm.enable_all()
        time.sleep(0.01)
        arm.recv_all()
        enabled = [m.is_enabled() for m in motors]
        if i % 10 == 0:
            print(f"Iteration {i}: Enabled states: {enabled}")
        if all(enabled):
            print(f"All motors enabled at iteration {i}!")
            break
    
    if not all(enabled):
        print("Failed to enable all motors.")

if __name__ == "__main__":
    main()
