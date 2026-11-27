#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint
from builtin_interfaces.msg import Duration
import sys
import tty
import termios
import argparse

class DaVinciTeleop(Node):
    def __init__(self, mode):
        super().__init__('davinci_teleop')

        self.mode = mode
        # Ονόματα των αρθρώσεων που θα ελεγχθούν
        self.joint_names = [
            'base_to_arm_1_shoulder',
            'arm_1_shoulder_to_upper',
            'arm_1_upper_to_forearm',
            'base_to_arm_2_shoulder',
            'arm_2_shoulder_to_upper',
            'arm_2_upper_to_forearm',
            'base_to_arm_3_shoulder',
            'arm_3_shoulder_to_upper',
            'arm_3_upper_to_camera_head'
        ]
        # Θέσεις αρθρώσεων, αρχικοποιημένες στο 0
        self.positions = [0.0] * len(self.joint_names)

        # Δημιουργία publisher που στέλνει Trajectory μηνύματα στον αντίστοιχο controller
        self.publisher_ = self.create_publisher(
            JointTrajectory,
            '/arm_trajectory_controller/joint_trajectory',
            10
        )

        if self.mode == 'keyboard':
            self.get_logger().info("Keyboard mode active: use w/s/a/d, q to quit")
            self.keyboard_control()
        elif self.mode == 'auto':
            self.get_logger().info("Auto mode active")
            # Στέλνει προεπιλεγμένη κίνηση κάθε 2 δευτερόλεπτα
            self.create_timer(2.0, self.send_predefined_trajectory)

    def send_predefined_trajectory(self):
        traj = JointTrajectory()
        traj.joint_names = self.joint_names

        point = JointTrajectoryPoint()
        point.positions = [0.3, 0.2, -0.3, 0.3, -0.2, 0.4, 0.1, 0.2, -0.1]
        point.time_from_start = Duration(sec=2)

        traj.points.append(point)
        self.publisher_.publish(traj)

    def keyboard_control(self):
        fd = sys.stdin.fileno()
        old_settings = termios.tcgetattr(fd)
        try:
            tty.setraw(fd)
            while True:
                key = sys.stdin.read(1)
                if key == 'q':
                    break
                elif key == 'w':
                    self.positions[0] += 0.1
                elif key == 's':
                    self.positions[0] -= 0.1
                elif key == 'a':
                    self.positions[1] += 0.1
                elif key == 'd':
                    self.positions[1] -= 0.1
                else:
                    continue

                traj = JointTrajectory()
                traj.joint_names = self.joint_names
                point = JointTrajectoryPoint()
                point.positions = self.positions
                point.time_from_start = Duration(sec=1)
                traj.points.append(point)
                self.publisher_.publish(traj)
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)

def main(args=None):
    parser = argparse.ArgumentParser()
    parser.add_argument('--mode', choices=['keyboard', 'auto'], default='keyboard')
    parsed_args, _ = parser.parse_known_args()

    rclpy.init(args=args)
    node = DaVinciTeleop(mode=parsed_args.mode)
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()

