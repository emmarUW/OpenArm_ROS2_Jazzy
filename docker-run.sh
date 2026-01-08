#!/bin/bash
# Helper script to run OpenArm in Docker with Jazzy

# Allow X11 connections
xhost +local:docker

# Configure CAN interfaces
chmod +x ./configure_can.sh
./configure_can.sh

# Build and run the container
docker-compose up -d

# Attach to the container
docker-compose exec openarm bash
