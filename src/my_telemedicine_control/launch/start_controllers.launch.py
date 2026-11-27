import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, TimerAction
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from xacro import process_file

def generate_launch_description():
    """
    Generates a launch description for starting the ROS2 controllers.
    """
    # Finds the path of the davinci_description package
    davinci_description_pkg_dir = get_package_share_directory('davinci_description')

    # Finds the path of the my_telemedicine_control package for configuration files
    my_pkg_dir = get_package_share_directory('my_telemedicine_control')

    # The path to the controller configuration file
    controller_config_file = os.path.join(
        my_pkg_dir, 'config', 'controllers.yaml'
    )

    # Defines a dictionary with the arguments to be passed to xacro
    xacro_mappings = {
        'robot_controller_config': controller_config_file
    }

    # Finds and processes the xacro file by passing the mappings
    robot_description_path = os.path.join(
        davinci_description_pkg_dir, 'urdf', 'davinci_description.xacro'
    )
    robot_description_content = process_file(
        robot_description_path,
        mappings=xacro_mappings
    ).toprettyxml(indent='  ')

    # Declare the launch argument for the controller config file
    controller_config_file_arg = DeclareLaunchArgument(
        'controllers_config_file',
        default_value=controller_config_file,
        description='Path to the controller config file'
    )

    # Starts the robot_state_publisher node
    robot_state_publisher_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        parameters=[
            {'robot_description': robot_description_content}
        ],
    )

    # Starts the controller manager
    controller_manager_node = Node(
        package='controller_manager',
        executable='ros2_control_node',
        parameters=[LaunchConfiguration('controllers_config_file')],
        output='screen',
    )

    # Starts the spawner with a 10.0-second delay
    spawner_node = TimerAction(
        period=10.0,  # Delay of 10 seconds
        actions=[
            Node(
                package='controller_manager',
                executable='spawner',
                arguments=['joint_state_broadcaster', 'davinci_arm_controller'],
                output='screen',
            ),
        ]
    )

    return LaunchDescription([
        controller_config_file_arg,
        robot_state_publisher_node,
        controller_manager_node,
        spawner_node,
    ])

