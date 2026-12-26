"""
Module 4 — IK Verification
============================
Verifies an IK solution by applying FK to the solution
and comparing against the original target pose.
"""

import numpy as np
from fk import forward_kinematics


def verify_ik(T_desired, q_sol, pos_tol=1e-3, ori_tol=0.1):
    """
    Verify an IK solution by FK re-application.

    Parameters
    ----------
    T_desired : 4×4 ndarray   Target transformation matrix.
    q_sol     : ndarray       IK solution joint angles (radians).
    pos_tol   : float         Position tolerance (m).
    ori_tol   : float         Orientation tolerance (degrees).

    Returns
    -------
    valid   : bool    True if within both tolerances.
    pos_err : float   Position error (mm).
    ori_err : float   Orientation error (degrees).
    """
    T_got   = forward_kinematics(q_sol)
    pos_err = np.linalg.norm(T_desired[:3, 3] - T_got[:3, 3]) * 1000
    R_e     = T_desired[:3, :3] @ T_got[:3, :3].T
    ori_err = np.degrees(np.arccos(np.clip((np.trace(R_e) - 1) / 2, -1, 1)))
    valid   = pos_err < pos_tol * 1000 and ori_err < ori_tol
    status  = "✓ VALID" if valid else "✗ INVALID"
    print(f"  [VERIFY] pos_err={pos_err:.4f}mm  ori_err={ori_err:.5f}°  → {status}")
    return valid, pos_err, ori_err