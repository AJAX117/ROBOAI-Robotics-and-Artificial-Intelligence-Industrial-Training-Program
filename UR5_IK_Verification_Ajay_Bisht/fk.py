"""
Module 2 — Forward Kinematics
==============================
Computes end-effector pose from joint angles
using the UR5 Modified DH parameters.
"""

import numpy as np
from dh import UR5_DH, dh_matrix


def forward_kinematics(q):
    """Compute T0_6 = T1*T2*T3*T4*T5*T6 from joint angles."""
    T = np.eye(4)
    for i, theta in enumerate(q):
        a, d, alpha, off = UR5_DH[i]
        T = T @ dh_matrix(a, d, alpha, theta + off)
    return T


def get_ee_position(q):
    """Return end-effector XYZ position (m)."""
    return forward_kinematics(q)[:3, 3]


def get_ee_rpy(q):
    """Return roll-pitch-yaw (degrees) from FK rotation matrix."""
    R = forward_kinematics(q)[:3, :3]
    sy = np.sqrt(R[0, 0]**2 + R[1, 0]**2)
    if sy > 1e-6:
        roll  = np.degrees(np.arctan2( R[2, 1], R[2, 2]))
        pitch = np.degrees(np.arctan2(-R[2, 0], sy))
        yaw   = np.degrees(np.arctan2( R[1, 0], R[0, 0]))
    else:
        roll  = np.degrees(np.arctan2(-R[1, 2], R[1, 1]))
        pitch = np.degrees(np.arctan2(-R[2, 0], sy))
        yaw   = 0.0
    return roll, pitch, yaw


def print_fk(q, label="FK"):
    """Print FK result: joint angles, EE position, and orientation."""
    T   = forward_kinematics(q)
    pos = T[:3, 3]
    r, p, y = get_ee_rpy(q)
    print(f"\n  [{label}]  angles(deg): {np.round(np.degrees(q), 2)}")
    print(f"  EE pos  : x={pos[0]:.5f}  y={pos[1]:.5f}  z={pos[2]:.5f}  (m)")
    print(f"  EE ori  : roll={r:.2f}°  pitch={p:.2f}°  yaw={y:.2f}°")
    return T, pos