#!/usr/bin/env python3
import openarm_can as oa
import time
import numpy as np
import signal
import sys

# Exit gracefully on Ctrl+C
def signal_handler(sig, frame):
    print("\n[INFO] Stop signal received. Disabling arms...")
    for arm in active_arms:
        arm.disable_all()
    sys.exit(0)

signal.signal(signal.SIGINT, signal_handler)

active_arms = []

def setup_arm(interface):
    print(f"[INIT] Configuring {interface}...")
    try:
        arm = oa.OpenArm(interface, True)
        arm.init_arm_motors(
            [oa.MotorType.DM8009, oa.MotorType.DM8009, oa.MotorType.DM4340, oa.MotorType.DM4340,
             oa.MotorType.DM4310, oa.MotorType.DM4310, oa.MotorType.DM4310],
            [0x01, 0x02, 0x03, 0x04, 0x05, 0x06, 0x07],
            [0x11, 0x12, 0x13, 0x14, 0x15, 0x16, 0x17]
        )
        arm.init_gripper_motor(oa.MotorType.DM4310, 0x08, 0x18)
        arm.set_callback_mode_all(oa.CallbackMode.STATE)
        return arm
    except Exception as e:
        print(f"[ERROR] Failed to init {interface}: {e}")
        return None

def main():
    global active_arms
    interfaces = ["can0", "can1"]
    arms = {}

    for iface in interfaces:
        arm_obj = setup_arm(iface)
        if arm_obj:
            arms[iface] = arm_obj
            active_arms.append(arm_obj)

    if not arms:
        print("[ERROR] No CAN interfaces functional. Exiting.")
        return

    print("\n[1] Enabling motors...")
    # Send a burst of enable commands
    for _ in range(20):
        for arm in arms.values():
            arm.enable_all()
        time.sleep(0.01)

    print("[2] Capturing initial pose...")
    # Refresh and read several times to settle
    initial_poses = {}
    for _ in range(5):
        for name, arm in arms.items():
            arm.refresh_all()
            arm.recv_all()
        time.sleep(0.01)

    for name, arm in arms.items():
        motors = arm.get_arm().get_motors()
        q = [m.get_position() for m in motors]
        initial_poses[name] = q
        print(f"[{name}] Holding at: {[f'{np.rad2deg(p):.1f}' for p in q]} deg")

    print("\n[3] Persistent Hold Active (Ctrl+C to disable)...")
    
    # Gains: Conservative hold gains
    kp = [100, 100, 50, 50, 30, 30, 30]
    kd = [1.0, 1.0, 1.0, 1.0, 0.4, 0.4, 0.4]
    
    loop_count = 0
    try:
        while True:
            t_start = time.perf_counter()
            for name, arm in arms.items():
                q_hold = initial_poses[name]
                # mit_control_all( [MITParam(kp, kd, q, dq, tau)...] )
                params = [oa.MITParam(kp[i], kd[i], q_hold[i], 0.0, 0.0) for i in range(7)]
                arm.get_arm().mit_control_all(params)
                arm.recv_all()
            
            loop_count += 1
            if loop_count % 200 == 0:
                print(f"[STATUS] Connected. Frequency: ~{1.0/(time.perf_counter() - t_start + 0.005):.0f}Hz", end='\r')
            
            # Target 100-200Hz
            time.sleep(0.005)
    except KeyboardInterrupt:
        pass

if __name__ == "__main__":
    main()
