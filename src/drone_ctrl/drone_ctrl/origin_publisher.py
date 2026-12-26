import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from geographic_msgs.msg import GeoPointStamped
from sensor_msgs.msg import NavSatFix


class OriginPublisher(Node):
    def __init__(self):
        super().__init__('origin_publisher')
        self.publisher = self.create_publisher(GeoPointStamped, '/mavros/global_position/set_gp_origin', 10)
        self.create_subscription(NavSatFix, '/mavros/global_position/global', self.follow_origin_status, qos_profile_sensor_data)

        self.origin_confirmed = False   # default: origin not set

        self.declare_parameter('latitude', 0.0)
        self.declare_parameter('longitude', 0.0)
        self.origin = GeoPointStamped()
        self.origin.position.latitude = self.get_parameter('latitude').value
        self.origin.position.longitude = self.get_parameter('longitude').value

        self.create_timer(5.0, self.on_timer)

    def follow_origin_status(self, msg: NavSatFix):
        origin_set = False
        if msg.latitude != 0.0 and msg.longitude != 0.0:
            origin_set = True

        if origin_set and not self.origin_confirmed:
            self.get_logger().info('EKF/estimator origin set confirmed')

        self.origin_confirmed = origin_set

    def on_timer(self):
        if not self.origin_confirmed:
            self.publisher.publish(self.origin)


def main():
    rclpy.init()
    node = OriginPublisher()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()
