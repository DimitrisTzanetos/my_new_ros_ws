from launch import LaunchDescription
from launch.actions import ExecuteProcess
from launch_ros.actions import Node
import os

def generate_launch_description():
    pkg_path = os.path.join(os.getenv('HOME'), 'my_telemedicine_simulation')
    urdf_path = os.path.join(pkg_path, 'davinci_xi.urdf')
    world_path = os.path.join(pkg_path, 'world', 'telemedicine.world')
    controllers_path = os.path.join(pkg_path, 'config', 'controllers.yaml')

    return LaunchDescription([
        # Εκκίνηση του Gazebo
        ExecuteProcess(
            cmd=['gazebo', '--verbose', world_path, '-s', 'libgazebo_ros_factory.so'],
            output='screen'
        ),

        # Δημοσίευση της περιγραφής URDF
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            output='screen',
            parameters=[{'robot_description': open(urdf_path).read()}]
        ),

        # ros2_control
        Node(
            package='controller_manager',
            executable='ros2_control_node',
            parameters=[{'robot_description': open(urdf_path).read()}, controllers_path],
            output='screen'
        ),

        # Spawn το URDF μέσα στο Gazebo
        Node(
            package='gazebo_ros',
            executable='spawn_entity.py',
            arguments=['-entity', 'davinci_xi', '-file', urdf_path],
            output='screen'
        ),
    ])

