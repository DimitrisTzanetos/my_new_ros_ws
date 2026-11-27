import os
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
import xacro
from ament_index_python.packages import get_package_share_directory

def generate_launch_description():
    davinci_description_path = get_package_share_directory('davinci_description')
    my_telemedicine_control_path = get_package_share_directory('my_telemedicine_control')

    robot_description_xacro_path = os.path.join(
        davinci_description_path,
        'urdf',
        'davinci_description.xacro'
    )
    controller_config_file_path = os.path.join(
        my_telemedicine_control_path,
        'config',
        'davinci_controllers.yaml'
    )

    robot_description_content = xacro.process_file(
        robot_description_xacro_path,
        mappings={'ros2_controllers_path': controller_config_file_path},
        package_dirs=[
            davinci_description_path,
            get_package_share_directory('my_telemedicine_control')
        ]
    ).toxml()

    declare_use_sim_time_arg = DeclareLaunchArgument(
        'use_sim_time',
        default_value='true',
        description='Use simulation (Gazebo) clock if true'
    )
    declare_gui_arg = DeclareLaunchArgument(
        'gui',
        default_value='true',
        description='Set to "false" to run headless'
    )

    my_telemedicine_control_path_sub = PathJoinSubstitution([FindPackageShare('my_telemedicine_control')])

    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            PathJoinSubstitution([
                FindPackageShare('gazebo_ros'), 'launch', 'gazebo.launch.py'
            ])
        ]),
        launch_arguments={
            'world': PathJoinSubstitution([my_telemedicine_control_path_sub, 'world', 'telemedicined.world']),
            'gui': LaunchConfiguration('gui')
        }.items(),
    )

    robot_state_publisher_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[
            {'robot_description': robot_description_content},
            {'use_sim_time': LaunchConfiguration('use_sim_time')}
        ],
        output='screen'
    )

    spawn_entity_node = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=[
            '-topic', 'robot_description',
            '-entity', 'davinci_robot',
            '-x', '0', '-y', '0', '-z', '0'
        ],
        output='screen',
    )

    return LaunchDescription([
        declare_use_sim_time_arg,
        declare_gui_arg,
        gazebo,
        robot_state_publisher_node,
        spawn_entity_node,
    ])
