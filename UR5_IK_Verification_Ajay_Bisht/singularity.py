"""
Module 5b — Singularity Detection
===================================
Computes manipulability index and condition number
from the Geometric Jacobian to detect singular configurations.
"""

import numpy as np
from jacobian import compute_jacobian


def check_singularity(q, threshold=1e-3):
    """
    Compute manipulability index and detect singularity.

    Parameters
    ----------
    q         : ndarray   Joint angles (radians).
    threshold : float     Manipulability below this value → singular.

    Returns
    -------
    near_singular : bool      True if near a singularity.
    w             : float     Yoshikawa manipulability index.
    cond          : float     Condition number of J (sv_max / sv_min).
    J             : ndarray   6×6 Jacobian matrix.
    """
    J    = compute_jacobian(q)
    w    = np.sqrt(max(0, np.linalg.det(J @ J.T)))
    sv   = np.linalg.svd(J, compute_uv=False)
    cond = sv[0] / sv[-1] if sv[-1] > 1e-10 else np.inf
    near = w < threshold
    return near, w, cond, J