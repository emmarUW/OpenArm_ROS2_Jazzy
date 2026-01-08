#!/usr/bin/env python3
import openarm_can as oa
import time
import socket
import struct

def check_bus(interface):
    print(f"\n--- Checking {interface} ---")
    try:
        # We'll use raw sockets to see exactly what is happening
        s = socket.socket(socket.AF_CAN, socket.SOCK_RAW, socket.CAN_RAW)
        # Enable FD
        s.setsockopt(socket.SOL_CAN_RAW, socket.CAN_RAW_FD_FRAMES, 1)
        s.bind((interface,))
        s.settimeout(1.0)
    except Exception as e:
        print(f"Error binding to {interface}: {e}")
        return

    # Try to initialize the OpenArm object to send an enable
    arm = oa.OpenArm(interface, True)
    arm.init_arm_motors(
        [oa.MotorType.DM8009, oa.MotorType.DM8009, oa.MotorType.DM4340, oa.MotorType.DM4340,
         oa.MotorType.DM4310, oa.MotorType.DM4310, oa.MotorType.DM4310],
        [0x01, 0x02, 0x03, 0x04, 0x05, 0x06, 0x07],
        [0x11, 0x12, 0x13, 0x14, 0x15, 0x16, 0x17]
    )

    print("Sending Enable All...")
    arm.enable_all()
    
    print("Listening for 2 seconds for ANY responses...")
    start = time.time()
    count = 0
    while time.time() - start < 2.0:
        try:
            # CAN frame format: id (4 bytes), dlc (1 byte), padding (3 bytes), data (8/64 bytes)
            # For FD it's slightly different but let's just see if we get anything
            cf, addr = s.recvfrom(1024)
            can_id = struct.unpack("=I", cf[:4])[0] & socket.CAN_EFF_MASK or struct.unpack("=I", cf[:4])[0] & socket.CAN_SFF_MASK
            print(f"[{interface}] Received packet: ID=0x{can_id:02x}, Length={len(cf)}")
            count += 1
        except socket.timeout:
            continue
    print(f"Total packets received on {interface}: {count}")
    s.close()

if __name__ == "__main__":
    check_bus("can0")
    check_bus("can1")
