# Set minimum required CMake version
cmake_minimum_required(VERSION 3.8)

# Set the project name
project(my_telemedicine_control)

# Find all necessary packages
# All packages used in the project must be found here first
find_package(ament_cmake REQUIRED)
find_package(ament_cmake_python REQUIRED)
find_package(gazebo_ros2_control REQUIRED)
find_package(ros2_control REQUIRED)
find_package(ros2_controllers REQUIRED)
# find_package(ament_index_python REQUIRED) # Removed, as ament_cmake_python handles this dependency automatically via package.xml
find_package(robot_state_publisher REQUIRED)
find_package(xacro REQUIRED)
# find_package(launch_ros REQUIRED) # Removed, as it is a core dependency and handled by ament_cmake_python
find_package(rclpy REQUIRED)
find_package(davinci_description REQUIRED)

# Install directories for share folder
# This is a more efficient and cleaner way to install multiple directories
install(
  DIRECTORY
    launch
    config
    world
    urdf
    rviz
    gazebo_models
  DESTINATION share/${PROJECT_NAME}
)

# Install Python scripts
install(
  PROGRAMS
    keyboard_control.py
  DESTINATION lib/${PROJECT_NAME}
)

# Export dependencies to make them available to other packages
# This tells other packages which dependencies this package uses
ament_export_dependencies(
  ament_index_python
  gazebo_ros2_control
  ros2_control
  ros2_controllers
  davinci_description
  robot_state_publisher
  xacro
  launch
  launch_ros
  rclpy
)

# Final ament package command
ament_package()
