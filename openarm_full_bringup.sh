#!/bin/bash
# Master Full System Test script (Cold Start)

echo "--- 1. Resetting Docker Environment ---"
docker compose down
docker compose up -d
sleep 5

echo "--- 2. Verifying Host CAN Configuration ---"
for interface in can0 can1; do
    if ip link show $interface | grep -q "UP"; then
        echo "OK: $interface is UP."
    else
        echo "ERROR: $interface is DOWN. Attempting to bring up..."
        sudo ip link set $interface up type can bitrate 1000000 dbitrate 5000000 fd on
    fi
done

echo "--- 3. Starting Bringup Sequence ---"
# This calls the script that contains the Power Cycle prompt
./docker-launch-openarm.sh

echo "--- 4. Waiting for Controllers to stabilize (15s) ---"
sleep 15

echo "--- 5. Executing Bimanual Movement Test ---"
docker compose exec openarm bash -c "source /root/openarm_ws/install/setup.bash && python3 /root/openarm_ws/move_bimanual.py"

echo "--- Simulation Complete ---"
