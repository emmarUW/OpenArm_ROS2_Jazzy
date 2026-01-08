import openarm_can as oa
import time
import numpy as np

def test_status(can_port):
    print(f"--- Testing {can_port} ---")
    arm = oa.OpenArm(can_port, True)
    arm.init_arm_motors(
        [oa.MotorType.DM8009, oa.MotorType.DM8009, oa.MotorType.DM4340, oa.MotorType.DM4340,
         oa.MotorType.DM4310, oa.MotorType.DM4310, oa.MotorType.DM4310],
        [0x01, 0x02, 0x03, 0x04, 0x05, 0x06, 0x07],
        [0x11, 0x12, 0x13, 0x14, 0x15, 0x16, 0x17]
    )
    arm.set_callback_mode_all(oa.CallbackMode.STATE)
    
    print("Reading initial status...")
    arm.recv_all()
    motors = arm.get_arm().get_motors()
    status = [m.is_enabled() for m in motors]
    positions = [m.get_position() for m in motors]
    print(f"Initial Enabled: {status}")
    print(f"Initial Positions: {positions}")

    print("Enabling...")
    for i in range(20):
        arm.enable_all()
        arm.recv_all()
        time.sleep(0.05)
    
    status = [m.is_enabled() for m in motors]
    print(f"After Enable Attempt, Enabled: {status}")
    
    print("Disabling...")
    arm.disable_all()
    arm.recv_all()
    status = [m.is_enabled() for m in motors]
    print(f"After Disable, Enabled: {status}")

if __name__ == "__main__":
    test_status("can0")
    test_status("can1")
