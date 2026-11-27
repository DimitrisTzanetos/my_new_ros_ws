#!/usr/bin/env python3
import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, Command
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue

def generate_launch_description():
    """
    Δημιουργεί μια περιγραφή εκκίνησης για τον έλεγχο του ρομπότ σε RViz.
    """
    # Πακέτα και διαδρομές
    my_telemedicine_control_dir = get_package_share_directory('my_telemedicine_control')
    davinci_description_dir = get_package_share_directory('davinci_description')
    
    # Διαδρομή προς το αρχείο διαμόρφωσης του controller
    control_config_path = os.path.join(my_telemedicine_control_dir, 'config', 'controllers.yaml')
    
    # Διαδρομή προς το αρχείο διαμόρφωσης του RViz
    rviz_config_path = os.path.join(davinci_description_dir, 'rviz', 'config_rviz.rviz')
    
    # Φορτώνει την περιγραφή του ρομπότ από το αρχείο xacro
    robot_description_content = ParameterValue(
        Command(['xacro ', os.path.join(davinci_description_dir, 'urdf', 'davinci.xacro')])
    )
    robot_description = {'robot_description': robot_description_content}

    # Κόμβος για τον robot state publisher
    # Αυτός ο κόμβος διαβάζει την περιγραφή του ρομπότ και δημοσιεύει τις καταστάσεις των αρθρώσεων
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[robot_description],
        output='screen'
    )

    # Κόμβος για το ROS 2 Control (Controller Manager)
    # Αυτός ο κόμβος είναι απαραίτητος για να λειτουργήσουν οι controllers
    control_node = Node(
        package='controller_manager',
        executable='ros2_control_node',
        parameters=[robot_description, control_config_path],
        output='screen',
        # Το wait_for_server είναι απαραίτητο για να εξασφαλιστεί ότι ο κόμβος έχει ξεκινήσει πριν
        # προσπαθήσουμε να συνδεθούμε με αυτόν.
        arguments=['--ros-args', '--log-level', 'info'] 
    )

    # Spawner για τον joint state broadcaster
    joint_state_broadcaster_spawner = Node(
        package='controller_manager',
        executable='spawner',
        arguments=['joint_state_broadcaster'],
        output='screen'
    )

    # Spawner για τον controller του βραχίονα
    davinci_arm_controller_spawner = Node(
        package='controller_manager',
        executable='spawner',
        arguments=['davinci_arm_controller'],
        output='screen'
    )

    # Κόμβος για τον έλεγχο με το joystick
    joystick_control_node = Node(
        package='my_telemedicine_control',
        executable='joystick_control_node.py',
        name='joystick_control_node',
        output='screen'
    )

    # Κόμβος για την ανάγνωση των εισόδων του joystick
    joy_node = Node(
        package='joy_linux',
        executable='joy_linux_node',
        name='joy_node',
        output='screen',
        parameters=[{'autorepeat_rate': 100.0, 'coalesce_interval_ms': 1}]
    )

    # Κόμβος RViz
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        arguments=['-d', rviz_config_path],
    )
    
    # Επιστρέφει τη λίστα όλων των κόμβων και των ενεργειών που θα εκτελεστούν
    return LaunchDescription([
        robot_state_publisher,
        control_node,
        joint_state_broadcaster_spawner,
        davinci_arm_controller_spawner,
        joystick_control_node,
        joy_node,
        rviz_node
    ])
