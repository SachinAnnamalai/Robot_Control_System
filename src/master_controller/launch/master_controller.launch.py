from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='master_controller',
            executable='master_controller',
            name='master_controller',
            output='screen'
        )
    ])

