import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, RegisterEventHandler
from launch.event_handlers import OnProcessExit
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, FindExecutable, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare

def generate_launch_description():
    # Paths to packages and files
    davinci_description_path = get_package_share_directory('davinci_description')
    my_telemedicine_control_path = get_package_share_directory('my_telemedicine_control')
    gazebo_ros_path = get_package_share_directory('gazebo_ros')

    # Use FindPackageShare to explicitly get the path to the URDF file
    # and pass it to xacro
    robot_description_content = Command([
        PathJoinSubstitution([
            FindExecutable(name='xacro')
        ]),
        ' ',
        PathJoinSubstitution([
            FindPackageShare('davinci_description'),
            'urdf',
            'davinci.xacro'
        ]),
        ' ',
        'robot_controller_config:=' + os.path.join(my_telemedicine_control_path, 'config', 'controllers.yaml')
    ])
    
    controller_config_path = os.path.join(my_telemedicine_control_path, 'config', 'controllers.yaml')
    world_path = os.path.join(my_telemedicine_control_path, 'world', 'telemedicines.world')

    # Robot State Publisher node
    robot_state_publisher_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[{
            'robot_description': ParameterValue(robot_description_content, value_type=str),
            'use_sim_time': True
        }]
    )

    # Spawn the robot in Gazebo
    spawn_entity_node = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=['-topic', 'robot_description', '-entity', 'davinci'],
        output='screen'
    )

    # Event handler to start controllers after robot is spawned
    start_controllers_event_handler = RegisterEventHandler(
        event_handler=OnProcessExit(
            target_action=spawn_entity_node,
            on_exit=[
                Node(
                    package='controller_manager',
                    executable='spawner',
                    arguments=['joint_state_broadcaster'],
                    output='screen',
                ),
                Node(
                    package='controller_manager',
                    executable='spawner',
                    arguments=['davinci_arm_controller'],
                    output='screen',
                ),
            ]
        )
    )

    return LaunchDescription([
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(os.path.join(gazebo_ros_path, 'launch', 'gazebo.launch.py')),
            launch_arguments={'world': world_path}.items()
        ),
        robot_state_publisher_node,
        spawn_entity_node,
        start_controllers_event_handler
    ])
