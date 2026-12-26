#!/usr/bin/env python3
"""
Pick-and-place for the OpenMANIPULATOR-X using moveit_py.

Plans with MoveIt and executes on the omx_mujoco simulation. The physical
grasp is done by MuJoCo (contact + friction hold the cube during the lift).

The arm waypoints are commanded as JOINT poses (not fingertip positions) so
the wrist stays at one clean ~75 deg downward angle through the whole motion
instead of cocking at a different angle each step. Configs were solved offline
for a fixed wrist pitch and verified reachable + table-clearing + grasp-holding.

Run order:
    ros2 launch omx_mujoco sim.launch.py
    ros2 launch omx_moveit_config pick_place.launch.py
"""
import time

import numpy as np
import rclpy
import rclpy.logging
from geometry_msgs.msg import Pose
from moveit.core.robot_state import RobotState
from moveit.planning import MoveItPy
from moveit_msgs.msg import CollisionObject
from shape_msgs.msg import SolidPrimitive

PLANNING_FRAME = "world"

# arm joint poses [joint1..joint4] — fixed ~75 deg downward wrist at every step
PRE_GRASP = [0.0000, -0.1637, -0.2691, 1.7418]
GRASP     = [0.0000, -0.2494,  0.1829, 1.3755]
LIFT      = [0.0000, -0.1228, -0.4029, 1.8347]
CARRY     = [0.5464,  0.0977, -0.6700, 1.8813]
PLACE     = [0.5464, -0.0549, -0.0184, 1.3823]
RETREAT   = [0.5464,  0.0977, -0.6700, 1.8813]


def plan_and_execute(robot, pc, logger, sleep=0.0):
    logger.info("Planning...")
    result = pc.plan()
    if not result:
        logger.error("  planning FAILED")
        return False
    robot.execute(result.trajectory, controllers=[])
    if sleep:
        time.sleep(sleep)
    return True


def add_table(robot, logger):
    """Add the table as a collision object (shorter than the real table so the
    gripper can still reach the cube)."""
    psm = robot.get_planning_scene_monitor()
    with psm.read_write() as scene:
        co = CollisionObject()
        co.header.frame_id = PLANNING_FRAME
        co.id = "table"
        box = SolidPrimitive()
        box.type = SolidPrimitive.BOX
        box.dimensions = [0.14, 0.22, 0.044]
        pose = Pose()
        pose.position.x, pose.position.y, pose.position.z = 0.18, 0.0, 0.022
        pose.orientation.w = 1.0
        co.primitives.append(box)
        co.primitive_poses.append(pose)
        co.operation = CollisionObject.ADD
        scene.apply_collision_object(co)
        scene.current_state.update()
    logger.info("Added table to planning scene")


def move_joints(robot, arm, logger, joints):
    """Plan+execute the arm to a fixed joint pose [joint1..joint4]."""
    rs = RobotState(robot.get_robot_model())
    rs.set_joint_group_positions("arm", np.array(joints, dtype=float))
    rs.update()
    arm.set_start_state_to_current_state()
    arm.set_goal_state(robot_state=rs)
    return plan_and_execute(robot, arm, logger)


def move_gripper(robot, gripper, logger, state):
    gripper.set_start_state_to_current_state()
    gripper.set_goal_state(configuration_name=state)   # "open" / "close" from SRDF
    return plan_and_execute(robot, gripper, logger, sleep=0.6)


def main():
    rclpy.init()
    logger = rclpy.logging.get_logger("omx_pick_place")

    robot = MoveItPy(node_name="moveit_py")
    arm = robot.get_planning_component("arm")
    gripper = robot.get_planning_component("gripper")
    logger.info("MoveItPy ready")

    add_table(robot, logger)
    time.sleep(1.0)

    steps = [
        ("open gripper",    lambda: move_gripper(robot, gripper, logger, "open")),
        ("go to pre-grasp", lambda: move_joints(robot, arm, logger, PRE_GRASP)),
        ("go to grasp",     lambda: move_joints(robot, arm, logger, GRASP)),
        ("close gripper",   lambda: move_gripper(robot, gripper, logger, "close")),
        ("lift",            lambda: move_joints(robot, arm, logger, LIFT)),
        ("carry to place",  lambda: move_joints(robot, arm, logger, CARRY)),
        ("lower to place",  lambda: move_joints(robot, arm, logger, PLACE)),
        ("open gripper",    lambda: move_gripper(robot, gripper, logger, "open")),
        ("retreat",         lambda: move_joints(robot, arm, logger, RETREAT)),
        ("go home",         lambda: (arm.set_start_state_to_current_state(),
                                     arm.set_goal_state(configuration_name="init"),
                                     plan_and_execute(robot, arm, logger))[-1]),
    ]

    for name, fn in steps:
        logger.info(f"=== {name} ===")
        if not fn():
            logger.error(f"Step '{name}' failed — stopping.")
            break
    else:
        logger.info("Pick-and-place complete.")

    robot.shutdown()
    rclpy.shutdown()


if __name__ == "__main__":
    main()
