import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import (
    AnyLaunchDescriptionSource,
    PythonLaunchDescriptionSource,
)
from launch_ros.actions import Node


def generate_launch_description():
    sllidar_launch = os.path.join(
        get_package_share_directory('sllidar_ros2'), 
        'launch', 
        'sllidar_c1_launch.py'
    )

    rf2o_launch = os.path.join(
        get_package_share_directory('rf2o_laser_odometry'), 
        'launch', 
        'rf2o_laser_odometry.launch.py'
    )

    slam_launch = os.path.join(
        get_package_share_directory('slam_toolbox'), 
        'launch', 
        'online_async_launch.py'
    )

    slam_params = os.path.join(
        get_package_share_directory('drone_bringup'), 
        'config', 
        'mapper_params_online_async.yaml'
    )

    foxglove_launch = os.path.join(
        get_package_share_directory('foxglove_bridge'),
        'launch',
        'foxglove_bridge_launch.xml'
    )

    mavros_launch = os.path.join(
        get_package_share_directory('mavros'), 
        'launch', 
        'apm.launch'
    )

    return LaunchDescription([
        # Port 8765
        IncludeLaunchDescription(
            AnyLaunchDescriptionSource(foxglove_launch),
        ),

        IncludeLaunchDescription(
            AnyLaunchDescriptionSource(mavros_launch),
            launch_arguments={
                'fcu_url': '/dev/serial/by-id/usb-ArduPilot_Pixhawk1_410049001251333531353431-if00:115200',
                'namespace': 'mavros',
            }.items(),
        ),

        # base_link -> laser
        Node(
            package='tf2_ros',
            executable='static_transform_publisher',
            arguments=[
                '--frame-id', 
                'base_link', 
                '--child-frame-id', 
                'laser',

                # LiDAR driver front is opposite of LiDAR sensor front
                '--yaw',
                '3.14159'
            ],
        ),

        # Lidar Driver
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(sllidar_launch),
            launch_arguments={
                'serial_port': '/dev/serial/by-id/usb-Silicon_Labs_CP2102N_USB_to_UART_Bridge_Controller_986bd3793a31f111b6208f5f30d20014-if00-port0',
            }.items(),
        ),

        # odom -> base_link
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(rf2o_launch)
        ),

        # map -> odom
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(slam_launch),
            launch_arguments={
                'slam_params_file': slam_params,
                'use_sim_time': 'false',
            }.items(),
        ),

        # map -> base_link pose publish to flight controller
        Node(
            package='drone_bridge',
            executable='pose_publisher',
            output='screen',
        ),

        # set estimator origin
        Node(
            package='drone_bridge',
            executable='origin_publisher',
            output='screen',

            # example coordinates
            parameters=[{
                'latitude': 37.0,
                'longitude': -122.0,
            }]
        )
    ])
