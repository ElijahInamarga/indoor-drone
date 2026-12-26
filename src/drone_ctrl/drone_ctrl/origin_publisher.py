import rclpy
from rclpy.node import Node
from geographic_msgs.msg import GeoPointStamped


class OriginPublisher(Node):
    def __init__(self):
        super().__init__('origin_publisher')
        self.publisher = self.create_publisher(GeoPointStamped, '/mavros/global_position/set_gp_origin', 10)

        self.declare_parameter('latitude', 0.0)
        self.declare_parameter('longitude', 0.0)

        self.origin = GeoPointStamped()
        self.origin.position.latitude = self.get_parameter('latitude').value
        self.origin.position.longitude = self.get_parameter('longitude').value

        self.create_timer(5.0, self.on_timer)

    def on_timer(self):
        self.publisher.publish(self.origin)


def main():
    rclpy.init()
    node = OriginPublisher()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()
