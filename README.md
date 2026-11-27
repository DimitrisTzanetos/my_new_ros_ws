# Telemedicine Robotic Simulation with the da Vinci Surgical System

A ROS 2 and Gazebo Classic simulation of a telemedicine hospital environment featuring a da Vinci-style surgical robotic arm (P4 arm, Remote Center of Motion mechanism, and needle-driver instrument). Developed as part of the Bachelor thesis *"Simulation of Robotic Systems in Telemedicine"* (Department of Informatics and Telematics, Harokopio University of Athens).

## Overview

The project models a hospital room scenario in Gazebo Classic alongside URDF/Xacro robot descriptions and `ros2_control` joint trajectory controllers for testing remote-surgery and telemedicine motion sequences in a safe, simulated environment.

The Gazebo world (`telemedicines.world`) includes:

* A hospital room (`hospital_room`) with floor, walls, door, and window.

* A hospital bed (`bed`) and a patient model (`patient`).

* A nurse model (`nurse`) and a medicine table (`medicine_table`) with three medicine boxes.

* The da Vinci robotic system (`davinci`).

> **Note:** This project is an academic simulation prototype and is not a medical device or intended for clinical use.

## Technologies & Environment

* **ROS 2** (ROS 2 Humble)

* **Gazebo Classic** (`gzserver` / `gzclient` via `gazebo_ros`)

* **URDF & Xacro** with 3D STL meshes

* **`ros2_control` & `ros2_controllers`** (`JointTrajectoryController`, `JointStateBroadcaster`)

* **`robot_state_publisher` & RViz2**

* **Python** (`rclpy`, `colcon`)

## Workspace Structure

The main simulation packages inside `my_new_ros_ws/src/` are:

```
my_new_ros_ws/
└── src/
    ├── davinci_description/
    │   ├── urdf/
    │   │   ├── davinci.xacro
    │   │   ├── davinci_link_macro.xacro
    │   │   ├── davinci_materials.xacro
    │   │   ├── p4_arm.xacro
    │   │   ├── remote_center_manipulator.xacro
    │   │   └── tower.xacro
    │   ├── instruments/
    │   │   └── needle_driver.xacro
    │   ├── meshes/
    │   ├── CMakeLists.txt
    │   └── package.xml
    │
    ├── my_telemedicine_control/
    │   ├── launch/
    │   │   ├── test_telemedicine_world.launch.py
    │   │   
    │   ├── config/
    │   │   └── controllers.yaml
    │   ├── world/
    │   │   └── telemedicines.world
    │   ├── rviz/
    │   │   └── telemedicine_world.rviz
    │   ├── gazebo_models/
    │   ├── my_telemedicine_control/
    │   ├── CMakeLists.txt
    │   ├── package.xml
    │   └── setup.py
    │
    └── gazebo_ros2_control/
```

Note that the workspace archive also includes generated `build/`, `install/`, and `log/` directories.

## Robot Joints & Controller Configuration

`my_telemedicine_control/config/controllers.yaml` configures `controller_manager` at a `100 Hz` update rate with two controllers:

* `joint_state_broadcaster` (`joint_state_broadcaster/JointStateBroadcaster`) publishing joint states at `50.0 Hz`.

* `davinci_arm_controller` (`joint_trajectory_controller/JointTrajectoryController`) using `position` as its command interface and `position` + `velocity` as its state interfaces across 9 joints:

1. `p4_arm_yaw_joint`

2. `p4_arm_pitch_joint`

3. `p4_arm_yaw2_joint`

4. `p4_arm_roll_joint`

5. `p4_arm_insertion_joint`

6. `p4_rcm_roll_joint`

7. `p4_rcm_pitch_joint`

8. `p4_instrument_jaw_left_joint`

9. `p4_instrument_jaw_right_joint`

## Build & Launch

### 1. Build the workspace

```
cd ~/my_new_ros_ws
source /opt/ros/humble/setup.bash
colcon build
source install/setup.bash

```

*(Source both `/opt/ros/humble/setup.bash` and `install/setup.bash` in every new terminal session.)*

### 2. Launch the Gazebo simulation

```
ros2 launch my_telemedicine_control test_telemedicine_world.launch.py

```

This launch file processes `davinci.xacro`, starts `gzserver` and `gzclient` with `telemedicines.world`, launches `robot_state_publisher` and `ros2_control_node`, spawns the `davinci` entity in Gazebo, and loads/activates `joint_state_broadcaster` and `davinci_arm_controller` once spawning finishes.

### 3. RViz2 visualization (and VM rendering fallback)

When running Gazebo inside a virtual machine, graphics/rendering issues (such as `context mismatch in svga_surface_destroy`) can prevent the robot from appearing cleanly in the Gazebo viewport even when spawned. While Gazebo remains running, you can inspect the robot in RViz2 from a second terminal:

```
cd ~/my_new_ros_ws
source /opt/ros/humble/setup.bash
source install/setup.bash
rviz2

```

Alternatively, `display_telemedicine.launch.py` starts `robot_state_publisher` and RViz2 for visualization without launching the full Gazebo world.

## Sending Joint Trajectories

Commands are sent via the `FollowJointTrajectory` action on `/davinci_arm_controller/follow_joint_trajectory`. The thesis demonstrates a three-stage motion sequence (approach to working position, arm/instrument joint movements, and return to initial position) finishing with `Goal finished with status: SUCCEEDED`.

Example single-point goal command (verify joint order and limits before running):

```
ros2 action send_goal \
  /davinci_arm_controller/follow_joint_trajectory \
  control_msgs/action/FollowJointTrajectory \
  "{trajectory: {joint_names: ['p4_arm_yaw_joint', 'p4_arm_pitch_joint', 'p4_arm_yaw2_joint', 'p4_arm_roll_joint', 'p4_arm_insertion_joint', 'p4_rcm_roll_joint', 'p4_rcm_pitch_joint', 'p4_instrument_jaw_left_joint', 'p4_instrument_jaw_right_joint'], points: [{positions: [0.2, -0.5, 0.3, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], time_from_start: {sec: 3}}]}}"

```

## Implementation Notes & Repository Cleanup

* **Role of `gazebo_ros2_control`:** Beyond `davinci_description`, cloning/including `gazebo_ros2_control` inside `src/` is key to the simulation setup because it provides the plugin that bridges `ros2_control` controllers with the robot in Gazebo. Having it in the workspace ensures the required interfaces and dependencies are present for successful compilation (`colcon build`) and proper controller operation/joint control in the simulated environment. In the primary launch (`test_telemedicine_world.launch.py`), `davinci_description/urdf/davinci.xacro` uses `mock_components/GenericSystem` for `ros2_control`, while separate Xacro/URDF variants in the repository also reference `gazebo_ros2_control`.

* **Teleop / input scripts:** `setup.py` declares entry points for `keyboard_control` and `joystick_control_node`, but `keyboard_control.py` is empty and `joystick_control_node.py` is absent in this archive; treat keyboard and joystick teleoperation as unverified placeholders.

* **Git hygiene:** Exclude generated build/cache directories when committing source code to Git:

```
build/
install/
log/
**/__pycache__/
*.pyc

```