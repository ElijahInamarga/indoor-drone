import rclpy
from rclpy.node import Node


class PosePublisher(Node):
    def __init__(self):
        super().__init__('pose_publisher')
        self.get_logger().info('PosePublisher node started')
        self.timer = self.create_timer(1.0 / 30.0, self.on_timer)   # 30 Hz

    def on_timer(self):
        self.get_logger().info('tick', throttle_duration_sec=1.0)


def main():
    rclpy.init()
    node = PosePublisher()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass

    node.destroy_node()
    rclpy.shutdown()