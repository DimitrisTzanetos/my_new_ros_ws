import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, Command

def generate_launch_description():

    # Get the package share directory for the daVinci robot model
    davinci_description_dir = get_package_share_directory('davinci_description')

    # Path to the XACRO file
    xacro_file_path = os.path.join(
        davinci_description_dir,
        'urdf',
        'davinci.xacro'
    )
    
    # Use xacro to convert the xacro file to URDF.
    # The Command substitution is key here to run xacro as a command line tool.
    robot_description_content = Command(['xacro', ' ', xacro_file_path])
    
    # Put the description into a parameter dictionary
    robot_description = {'robot_description': robot_description_content}

    # Robot State Publisher Node
    # This node reads the URDF from the parameter server and publishes the joint states.
    robot_state_publisher_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[robot_description],
    )

    # RViz Node
    # This node visualizes the robot model.
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        arguments=['-d', os.path.join(davinci_description_dir, 'rviz', 'config_rviz.rviz')],
    )

    return LaunchDescription([
        robot_state_publisher_node,
        rviz_node
    ])


