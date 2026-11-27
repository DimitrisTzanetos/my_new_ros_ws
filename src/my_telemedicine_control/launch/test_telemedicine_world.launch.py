import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, DeclareLaunchArgument, RegisterEventHandler, OpaqueFunction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, Command
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch.event_handlers import OnProcessExit

def launch_setup(context, *args, **kwargs):
    # Get the package directories
    my_telemedicine_control_dir = get_package_share_directory('my_telemedicine_control')
    gazebo_ros_dir = get_package_share_directory('gazebo_ros')
    davinci_description_dir = get_package_share_directory('davinci_description')
    
    # Define the path to the robot's control configuration file
    control_config_path = os.path.join(my_telemedicine_control_dir, 'config', 'controllers.yaml')
    
    # Declare the 'gui' launch argument
    use_gui_arg = DeclareLaunchArgument(
        'gui',
        default_value='true',
        description='Set to "true" to run with Gazebo GUI.'
    )
    gui = LaunchConfiguration('gui').perform(context)

    # Load the robot description
    robot_description_content = ParameterValue(
        Command(['xacro ', os.path.join(davinci_description_dir, 'urdf', 'davinci.xacro')])
    )
    robot_description = {'robot_description': robot_description_content}

    # Start the Gazebo server with the world file
    gazebo_server = Node(
        package='gazebo_ros',
        executable='/usr/bin/gzserver',
        arguments=['-s', 'libgazebo_ros_init.so', '-s', 'libgazebo_ros_factory.so',
                   os.path.join(my_telemedicine_control_dir, 'world', 'telemedicines.world')],
        parameters=[robot_description],
        output='screen'
    )

    # Launch Gazebo client (GUI) if enabled
    gazebo_client = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(gazebo_ros_dir, 'launch', 'gzclient.launch.py')
        ),
        launch_arguments={'gui': gui}.items(),
    )

    # Robot State Publisher Node
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[robot_description]
    )

    # ROS 2 Control Node (Controller Manager)
    control_node = Node(
        package='controller_manager',
        executable='ros2_control_node',
        parameters=[robot_description, control_config_path],
        output='screen'
    )

    # Spawner for the robot entity
    spawn_entity = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=['-topic', 'robot_description', '-entity', 'davinci'],
        output='screen'
    )
    
    # Event handler to spawn controllers after the robot is spawned
    controllers_spawner = RegisterEventHandler(
        OnProcessExit(
            target_action=spawn_entity,
            on_exit=[
                Node(
                    package='controller_manager',
                    executable='spawner',
                    arguments=['joint_state_broadcaster', 'davinci_arm_controller', '-c', '/controller_manager'],
                    output='screen'
                )
            ]
        )
    )

    return [
        use_gui_arg,
        gazebo_server,
        gazebo_client,
        robot_state_publisher,
        control_node,
        spawn_entity,
        controllers_spawner
    ]


def generate_launch_description():
    return LaunchDescription([
        OpaqueFunction(function=launch_setup)
    ])
