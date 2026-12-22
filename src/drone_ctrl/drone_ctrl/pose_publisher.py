import math

import rclpy
from rclpy.node import Node
from rclpy.time import Time
from tf2_ros import Buffer, TransformException, TransformListener
from geometry_msgs.msg import PoseStamped


class PosePublisher(Node):
    def __init__(self):
        super().__init__('pose_publisher')
        self.get_logger().info('PosePublisher node started')
        self.tf_buffer = Buffer()
        self.tf_listener = TransformListener(self.tf_buffer, self)
        self.last_stamp = None
        self.publisher = self.create_publisher(PoseStamped, '/mavros/vision_pose/pose', 10)
        self.timer = self.create_timer(1.0 / 30.0, self.on_timer)   # 30 Hz

    def on_timer(self):
        try:
            t = self.tf_buffer.lookup_transform('map', 'base_link', Time())
        except TransformException as e:
            self.get_logger().warning(f'No pose available: {e}', throttle_duration_sec=1.0)
            return

        # skip if already processed
        if t.header.stamp == self.last_stamp:
            return

        # convert for MAVROS
        pose = t.transform.translation
        msg = PoseStamped()
        msg.header = t.header
        msg.pose.position.x = pose.x
        msg.pose.position.y = pose.y
        msg.pose.position.z = pose.z
        msg.pose.orientation = t.transform.rotation

        # compute yaw to degrees
        # ccw positiive
        q = t.transform.rotation
        yaw = math.degrees(math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y**2 + q.z**2)))

        self.publisher.publish(msg)
        self.get_logger().info(f'Published pose: {f"x: {pose.x:.2f}, y: {pose.y:.2f}, yaw: {yaw:.2f}"}')
        self.last_stamp = t.header.stamp


def main():
    rclpy.init()
    node = PosePublisher()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass

    node.destroy_node()
    rclpy.shutdown()
