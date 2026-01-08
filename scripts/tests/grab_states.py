import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState

class StateGrabber(Node):
    def __init__(self):
        super().__init__('state_grabber')
        self.subscription = self.create_subscription(
            JointState,
            '/joint_states',
            self.listener_callback,
            10)
        self.msg = None

    def listener_callback(self, msg):
        self.msg = msg

def main():
    rclpy.init()
    node = StateGrabber()
    start = rclpy.clock.Clock().now()
    while rclpy.ok() and node.msg is None:
        rclpy.spin_once(node, timeout_sec=0.1)
        if (rclpy.clock.Clock().now() - start).nanoseconds > 5e9: # 5s timeout
            print("Timeout waiting for /joint_states")
            break
    
    if node.msg:
        for name, pos in zip(node.msg.name, node.msg.position):
            print(f"{name}: {pos}")
    
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
