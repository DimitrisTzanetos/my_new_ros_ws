from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    # Δημιουργούμε ένα node που τρέχει το εκτελέσιμο davinci_teleop από το πακέτο my_telemedicine_control
    return LaunchDescription([
        Node(
            package='my_telemedicine_control',
            executable='davinci_teleop',
            name='davinci_teleop',
            output='screen'
        )
    ])

