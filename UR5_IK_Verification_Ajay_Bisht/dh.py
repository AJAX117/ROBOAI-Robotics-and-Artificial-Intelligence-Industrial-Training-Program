"""
Module 1 — DH Parameters
=========================
UR5 Modified DH parameters, joint limits,
CoppeliaSim joint names, and home pose.
"""

import numpy as np

# ── UR5 DH Table ──────────────────────────────────────────────────────────────

UR5_DH = [
    #   a (m)      d (m)       alpha (rad)   theta_offset
    [  0.0,       0.089159,   np.pi/2,       0.0 ],  # Joint 1
    [ -0.425,     0.0,        0.0,           0.0 ],  # Joint 2
    [ -0.39225,   0.0,        0.0,           0.0 ],  # Joint 3
    [  0.0,       0.10915,    np.pi/2,       0.0 ],  # Joint 4
    [  0.0,       0.09465,   -np.pi/2,       0.0 ],  # Joint 5
    [  0.0,       0.0823,     0.0,           0.0 ],  # Joint 6
]

JOINT_LIMITS = [(-2*np.pi, 2*np.pi)] * 6

# CoppeliaSim joint path names (update if your scene uses different names)
JOINT_NAMES = [
    '/UR5/joint',
    '/UR5/joint/joint',
    '/UR5/joint/joint/joint',
    '/UR5/joint/joint/joint/joint',
    '/UR5/joint/joint/joint/joint/joint',
    '/UR5/joint/joint/joint/joint/joint/joint',
]

# Safe home pose — avoids singularity at all-zeros
HOME_ANGLES = np.array([0.0, -np.pi/2, np.pi/2, -np.pi/2, -np.pi/2, 0.0])


def dh_matrix(a, d, alpha, theta):
    """Build one 4×4 Modified DH transformation matrix."""
    ct, st = np.cos(theta), np.sin(theta)
    ca, sa = np.cos(alpha), np.sin(alpha)
    return np.array([
        [ ct, -st*ca,  st*sa,  a*ct ],
        [ st,  ct*ca, -ct*sa,  a*st ],
        [  0,     sa,     ca,     d ],
        [  0,      0,      0,     1 ],
    ])


def print_dh_table():
    """Pretty-print the UR5 DH parameter table."""
    print("\n" + "="*68)
    print("  UR5 DH Parameters (Modified DH Convention)")
    print("="*68)
    print(f"  {'Joint':<8}{'a (m)':<12}{'d (m)':<12}{'alpha (rad)':<16}{'theta offset'}")
    print("-"*68)
    labels = ['π/2', '0', '0', 'π/2', '-π/2', '0']
    for i, (a, d, alpha, off) in enumerate(UR5_DH):
        print(f"  {i+1:<8}{a:<12.5f}{d:<12.6f}{labels[i]:<16}{off:.4f}")
    print("="*68)