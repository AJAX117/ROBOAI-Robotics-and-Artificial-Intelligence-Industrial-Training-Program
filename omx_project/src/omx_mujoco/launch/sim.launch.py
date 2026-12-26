#!/usr/bin/env python3
"""
Bring up the OpenMANIPULATOR-X in MuJoCo under ros2_control.

    ros2 launch omx_mujoco sim.launch.py
    ros2 launch omx_mujoco sim.launch.py headless:=true

Starts:
  - robot_state_publisher  (TF from the URDF)
  - mujoco_ros2_control ros2_control_node  (MuJoCo physics + controller_manager)
  - spawners for joint_state_broadcaster, arm_controller, gripper_controller
"""
import os

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, OpaqueFunction, Shutdown
from launch.substitutions import (
    Command,
    FindExecutable,
    LaunchConfiguration,
    PathJoinSubstitution,
)
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue, ParameterFile
from launch_ros.substitutions import FindPackageShare


def launch_setup(context, *args, **kwargs):
    pkg = FindPackageShare("omx_mujoco")

    robot_description_content = Command([
        PathJoinSubstitution([FindExecutable(name="xacro")]),
        " ",
        PathJoinSubstitution([pkg, "urdf", "omx.urdf.xacro"]),
        " headless:=",
        LaunchConfiguration("headless"),
    ])
    robot_description = {
        "robot_description": ParameterValue(
            robot_description_content.perform(context), value_type=str
        )
    }

    controllers_file = PathJoinSubstitution([pkg, "config", "controllers.yaml"])

    nodes = []

    nodes.append(Node(
        package="robot_state_publisher",
        executable="robot_state_publisher",
        output="both",
        parameters=[robot_description, {"use_sim_time": True}],
    ))

    nodes.append(Node(
        package="mujoco_ros2_control",
        executable="ros2_control_node",
        emulate_tty=True,
        output="both",
        parameters=[{"use_sim_time": True}, ParameterFile(controllers_file)],
        remappings=(
            [("~/robot_description", "/robot_description")]
            if os.environ.get("ROS_DISTRO") == "humble" else []
        ),
        on_exit=Shutdown(),
    ))

    for controller in ["joint_state_broadcaster", "arm_controller", "gripper_controller"]:
        nodes.append(Node(
            package="controller_manager",
            executable="spawner",
            arguments=[controller, "--param-file", controllers_file],
            output="both",
        ))

    return nodes


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument(
            "headless", default_value="false",
            description="Run MuJoCo without the Simulate window",
        ),
        OpaqueFunction(function=launch_setup),
    ])
