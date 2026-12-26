"""
Module 3 — Inverse Kinematics
==============================
Damped Least Squares (DLS) IK solver for the UR5.
Iteratively minimises position and orientation error
using the Geometric Jacobian.
"""

import numpy as np
from dh import JOINT_LIMITS, HOME_ANGLES
from fk import forward_kinematics
from jacobian import compute_jacobian


def inverse_kinematics(T_desired, q0=None,
                       max_iter=2000, pos_tol=1e-4, ori_tol=1e-3,
                       alpha=0.5, damping=0.05, verbose=True):
    """
    Damped Least Squares IK solver.

    Parameters
    ----------
    T_desired : 4×4 ndarray   Target end-effector transformation matrix.
    q0        : ndarray       Initial joint angles in radians (default: HOME_ANGLES).
    max_iter  : int           Maximum iterations.
    pos_tol   : float         Position convergence tolerance (m).
    ori_tol   : float         Orientation convergence tolerance (rad).
    alpha     : float         Step size scaling factor.
    damping   : float         Damping coefficient for DLS.
    verbose   : bool          Print convergence info.

    Returns
    -------
    q         : ndarray       Solution joint angles (radians).
    success   : bool          True if converged within tolerance.
    pos_err   : float         Final position error (m).
    ori_err   : float         Final orientation error (rad).
    """
    q   = q0.copy() if q0 is not None else HOME_ANGLES.copy()
    p_d = T_desired[:3, 3]
    R_d = T_desired[:3, :3]

    if verbose:
        print(f"\n  [IK] Target: x={p_d[0]:.4f}  y={p_d[1]:.4f}  z={p_d[2]:.4f}")

    pos_err = ori_err = 1.0

    for it in range(max_iter):
        T_c = forward_kinematics(q)
        dp  = p_d - T_c[:3, 3]
        R_e = R_d @ T_c[:3, :3].T
        ang = np.arccos(np.clip((np.trace(R_e) - 1) / 2, -1, 1))
        dw  = np.zeros(3) if abs(ang) < 1e-10 else \
              ang / (2 * np.sin(ang)) * np.array([
                  R_e[2, 1] - R_e[1, 2],
                  R_e[0, 2] - R_e[2, 0],
                  R_e[1, 0] - R_e[0, 1],
              ])

        pos_err = np.linalg.norm(dp)
        ori_err = np.linalg.norm(dw)

        if pos_err < pos_tol and ori_err < ori_tol:
            if verbose:
                print(f"  [IK] ✓ Converged iter={it+1}  "
                      f"pos={pos_err*1000:.3f}mm  ori={np.degrees(ori_err):.4f}°")
            return q, True, pos_err, ori_err

        J     = compute_jacobian(q)
        J_inv = J.T @ np.linalg.inv(J @ J.T + damping**2 * np.eye(6))
        q    += alpha * J_inv @ np.concatenate([dp, dw])

        for i, (lo, hi) in enumerate(JOINT_LIMITS):
            q[i] = np.clip(q[i], lo, hi)

    if verbose:
        print(f"  [IK] ✗ Not converged  pos={pos_err*1000:.3f}mm  "
              f"ori={np.degrees(ori_err):.4f}°")

    return q, False, pos_err, ori_err