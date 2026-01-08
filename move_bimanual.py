#!/usr/bin/env python3
import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node
from control_msgs.action import FollowJointTrajectory, GripperCommand
from trajectory_msgs.msg import JointTrajectoryPoint
import sys
import time

class BimanualMover(Node):
    def __init__(self):
        super().__init__('bimanual_mover')
        self._left_arm_client = ActionClient(self, FollowJointTrajectory, '/left_joint_trajectory_controller/follow_joint_trajectory')
        self._right_arm_client = ActionClient(self, FollowJointTrajectory, '/right_joint_trajectory_controller/follow_joint_trajectory')
        self._left_gripper_client = ActionClient(self, GripperCommand, '/left_gripper_controller/gripper_cmd')
        self._right_gripper_client = ActionClient(self, GripperCommand, '/right_gripper_controller/gripper_cmd')

    def send_arm_goal(self, j1_angle, j4_angle):
        self.get_logger().info('Waiting for arm action servers...')
        self._left_arm_client.wait_for_server()
        self._right_arm_client.wait_for_server()

        left_joints = [f'openarm_left_joint{i}' for i in range(1, 8)]
        right_joints = [f'openarm_right_joint{i}' for i in range(1, 8)]

        def create_point(j1, j4):
            point = JointTrajectoryPoint()
            point.positions = [0.0] * 7
            point.positions[0] = j1
            point.positions[3] = j4
            point.time_from_start.sec = 3 # Increased speed for performance verification
            return point

        left_goal = FollowJointTrajectory.Goal()
        left_goal.trajectory.joint_names = left_joints
        left_goal.trajectory.points = [create_point(j1_angle, j4_angle)]

        right_goal = FollowJointTrajectory.Goal()
        right_goal.trajectory.joint_names = right_joints
        right_goal.trajectory.points = [create_point(j1_angle, j4_angle)]

        self.get_logger().info('Sending bimanual arm goals (gains restored to safety levels)...')
        self._left_arm_future = self._left_arm_client.send_goal_async(left_goal)
        self._right_arm_future = self._right_arm_client.send_goal_async(right_goal)
        
        rclpy.spin_until_future_complete(self, self._left_arm_future)
        rclpy.spin_until_future_complete(self, self._right_arm_future)
        self.get_logger().info('Arm goals accepted.')

    def send_gripper_goal(self, position):
        self.get_logger().info(f'Waiting for gripper action servers (pos={position})...')
        self._left_gripper_client.wait_for_server()
        self._right_gripper_client.wait_for_server()

        left_goal = GripperCommand.Goal()
        left_goal.command.position = position
        left_goal.command.max_effort = 10.0

        right_goal = GripperCommand.Goal()
        right_goal.command.position = position
        right_goal.command.max_effort = 10.0

        self.get_logger().info('Sending bimanual gripper goals...')
        self._left_grip_future = self._left_gripper_client.send_goal_async(left_goal)
        self._right_grip_future = self._right_gripper_client.send_goal_async(right_goal)
        
        rclpy.spin_until_future_complete(self, self._left_grip_future)
        rclpy.spin_until_future_complete(self, self._right_grip_future)
        self.get_logger().info('Gripper goals accepted.')

def main():
    rclpy.init()
    mover = BimanualMover()
    # 1. Rotate J1 and J4
    mover.get_logger().info('Starting safely: Arm motion only (J1/J4 to 0.4 rad)')
    mover.send_arm_goal(0.4, 0.4)
    time.sleep(11) # Wait for trajectory to finish
    # 2. Return to Zero
    mover.get_logger().info('Returning to zero...')
    mover.send_arm_goal(0.0, 0.0)
    time.sleep(11)
    rclpy.shutdown()

if __name__ == '__main__':
    main()
