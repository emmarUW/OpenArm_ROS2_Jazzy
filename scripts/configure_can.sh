#!/bin/bash
# Script to configure SocketCAN interfaces for OpenArm V10
# This needs to run on the host system with sudo permissions.

BITRATE=1000000
DBITRATE=5000000
SAMPLE_POINT=0.8

configure_iface() {
    local iface=$1
    if ! ip link show "$iface" > /dev/null 2>&1; then
        echo "Warning: Interface $iface not found. Skipping."
        return
    fi
    echo "Configuring $iface..."
    sudo ip link set "$iface" down 2>/dev/null
    sudo ip link set "$iface" up type can bitrate $BITRATE dbitrate $DBITRATE fd on sample-point $SAMPLE_POINT dsample-point $SAMPLE_POINT
    
    if [ $? -eq 0 ]; then
        echo "Successfully configured $iface at $BITRATE/$DBITRATE bps (FD enabled)"
    else
        echo "Error: Failed to configure $iface."
    fi
}

configure_iface can0
configure_iface can1
