import os

from launch import LaunchDescription
from launch.actions import ExecuteProcess
from launch_ros.actions import Node
from launch.substitutions import Command

def generate_launch_description():
    # Ορίζουμε το βασικό μονοπάτι του πακέτου μας
    pkg_share = os.path.join(os.getenv('HOME'), 'my_telemedicine_simulation')
    # Διαδρομή στο xacro αρχείο URDF
    urdf_path = os.path.join(pkg_share, 'urdf', 'my_robot.urdf.xacro')
    # Διαδρομή στο αρχείο παραμέτρων των controllers
    controllers_yaml = os.path.join(pkg_share, 'config', 'controllers.yaml')
    # Διαδρομή στο μοντέλο SDF για το Gazebo
    sdf_model_path = os.path.join(pkg_share, 'models', 'davinci_xi', 'model.sdf')

    # Μετατροπή του xacro αρχείου σε URDF και το περνάμε ως παράμετρο στον robot_state_publisher
    robot_description = {'robot_description': Command(['xacro ', urdf_path])}

    # Node που δημοσιεύει τις καταστάσεις των αρθρώσεων βάσει του URDF
    robot_state_publisher_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[robot_description]
    )

    # Node που τρέχει το ros2_control για έλεγχο των actuators με βάση το URDF και τους controllers
    ros2_control_node = Node(
        package='controller_manager',
        executable='ros2_control_node',
        parameters=[robot_description, controllers_yaml],
        output='screen'
    )

    # Node που φορτώνει το ρομπότ στο Gazebo από το SDF αρχείο
    spawn_entity_node = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=['-entity', 'davinci_xi', '-file', sdf_model_path],
        output='screen'
    )

    # Εκκίνηση του Gazebo server με το ROS plugin για να φορτώνουμε μοντέλα
    gazebo_server = ExecuteProcess(
        cmd=['gazebo', '--verbose', '-s', 'libgazebo_ros_factory.so'],
        output='screen'
    )

    # Εκκίνηση του Gazebo client (GUI)
    gazebo_client = ExecuteProcess(
        cmd=['gzclient'],
        output='screen'
    )

    # Επιστρέφουμε όλα τα παραπάνω σαν launch description
    return LaunchDescription([
        gazebo_server,
        gazebo_client,
        robot_state_publisher_node,
        ros2_control_node,
        spawn_entity_node
    ])

