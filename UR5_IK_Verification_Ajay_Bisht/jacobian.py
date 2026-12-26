"""
Module 5a — Jacobian
=====================
Computes the 6×6 Geometric Jacobian for the UR5
at a given joint configuration.
"""

import numpy as np
from dh import UR5_DH, dh_matrix


def compute_jacobian(q):
    """
    Compute the 6×6 Geometric Jacobian at joint configuration q.

    Returns J where:
        J[:3, i]  — linear velocity contribution of joint i
        J[3:, i]  — angular velocity contribution of joint i
    """
    J = np.zeros((6, 6))
    T = np.eye(4)
    frames = [T.copy()]

    for i, theta in enumerate(q):
        a, d, alpha, off = UR5_DH[i]
        T = T @ dh_matrix(a, d, alpha, theta + off)
        frames.append(T.copy())

    p_e = frames[-1][:3, 3]

    for i in range(6):
        z_i = frames[i][:3, 2]
        p_i = frames[i][:3, 3]
        J[:3, i] = np.cross(z_i, p_e - p_i)
        J[3:, i] = z_i

    return J