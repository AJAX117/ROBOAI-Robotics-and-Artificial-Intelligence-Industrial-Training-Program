"""
main.py — UR5 CoppeliaSim Controller
======================================
Imports all modules and provides the UR5Controller class
with full joint input testing and interactive mode.

Requirements:
    pip install coppeliasim-zmqremoteapi-client numpy

CoppeliaSim must be running with the UR5 scene open.
ZMQ Remote API plugin enabled (default in CoppeliaSim 4.4+).
"""

import numpy as np
import time
from coppeliasim_zmqremoteapi_client import RemoteAPIClient

from dh          import UR5_DH, JOINT_LIMITS, JOINT_NAMES, HOME_ANGLES, print_dh_table
from fk          import forward_kinematics, get_ee_position, get_ee_rpy, print_fk
from ik          import inverse_kinematics
from verify      import verify_ik
from jacobian    import compute_jacobian
from singularity import check_singularity


class UR5Controller:
    """
    Full UR5 controller for CoppeliaSim.
    Wraps all 5 IK verification modules with live robot control.
    """

    def __init__(self, host='localhost', port=23000, step_size=0.05):
        print(f"\n{'='*55}")
        print(f"  Connecting to CoppeliaSim at {host}:{port}")
        print(f"{'='*55}")
        self.client    = RemoteAPIClient(host=host, port=port)
        self.sim       = self.client.require('sim')
        self.step_size = step_size
        self._q        = HOME_ANGLES.copy()
        self.handles   = self._get_handles()
        print("[OK] Connected.\n")

    # ── Handle setup ──────────────────────────────────────────────────────────

    def _get_handles(self):
        handles = []
        print("  Joint handles:")
        for name in JOINT_NAMES:
            try:
                h = self.sim.getObject(name)
                handles.append(h)
                print(f"    ✓  {name}  (handle={h})")
            except Exception as e:
                handles.append(None)
                print(f"    ✗  {name}  NOT FOUND — check scene tree")
        return handles

    # ── Sim lifecycle ─────────────────────────────────────────────────────────

    def start(self):
        self.sim.startSimulation()
        print("[SIM] Started.")
        time.sleep(0.5)

    def stop(self):
        self.sim.stopSimulation()
        print("[SIM] Stopped.")

    def pause(self):
        self.sim.pauseSimulation()
        print("[SIM] Paused.")

    # ── Joint I/O ─────────────────────────────────────────────────────────────

    def read_joints(self):
        """Read current joint positions from CoppeliaSim."""
        q = []
        for h in self.handles:
            q.append(self.sim.getJointPosition(h) if h is not None else 0.0)
        self._q = np.array(q)
        return self._q

    def send_joints(self, q, wait=1.5):
        """Send target joint angles to CoppeliaSim and wait."""
        for h, angle in zip(self.handles, q):
            if h is not None:
                self.sim.setJointTargetPosition(h, float(angle))
        time.sleep(wait)
        self._q = np.array(q)
        pos = get_ee_position(self._q)
        print(f"  [SIM] EE → x={pos[0]:.4f}  y={pos[1]:.4f}  z={pos[2]:.4f}  (m)")

    # ── Preset poses ──────────────────────────────────────────────────────────

    def go_home(self):
        print("\n[CMD] → HOME")
        self.send_joints(HOME_ANGLES, wait=2.0)

    def go_zeros(self):
        print("\n[CMD] → ALL ZEROS  ⚠ singularity pose")
        self.send_joints(np.zeros(6), wait=2.0)

    def go_to_angles(self, angles_deg):
        """Move to specific joint angles given in degrees."""
        q = np.radians(angles_deg)
        print(f"\n[CMD] → JOINT ANGLES  {angles_deg} deg")
        self.send_joints(q, wait=2.0)

    # ── IK-based cartesian moves ──────────────────────────────────────────────

    def move_to_pose(self, x, y, z, roll_deg=180, pitch_deg=0, yaw_deg=90):
        """Move end-effector to absolute XYZ + orientation (RPY degrees)."""
        r, p, yw = np.radians(roll_deg), np.radians(pitch_deg), np.radians(yaw_deg)
        Rz = np.array([[np.cos(yw), -np.sin(yw), 0],
                       [np.sin(yw),  np.cos(yw), 0],
                       [0,           0,          1]])
        Ry = np.array([[ np.cos(p), 0, np.sin(p)],
                       [0,          1, 0         ],
                       [-np.sin(p), 0, np.cos(p)]])
        Rx = np.array([[1, 0,          0         ],
                       [0, np.cos(r), -np.sin(r) ],
                       [0, np.sin(r),  np.cos(r) ]])
        R = Rz @ Ry @ Rx

        T_des = np.eye(4)
        T_des[:3, :3] = R
        T_des[:3,  3] = [x, y, z]

        print(f"\n{'─'*50}")
        print(f"  [MOVE] Target: x={x:.3f}  y={y:.3f}  z={z:.3f}  "
              f"roll={roll_deg}°  pitch={pitch_deg}°  yaw={yaw_deg}°")

        q_sol, ok, pe, oe = inverse_kinematics(T_des, q0=self._q)
        verify_ik(T_des, q_sol)
        near, w, cond, _ = check_singularity(q_sol)
        print(f"  [JAC]  w={w:.5f}  cond={cond:.1f}  "
              f"{'⚠ SINGULAR' if near else '✓ OK'}")

        self.send_joints(q_sol, wait=2.0)
        return q_sol, ok

    def move_to_xyz(self, x, y, z):
        """Move to XYZ keeping current orientation."""
        T_cur = forward_kinematics(self._q)
        T_des = T_cur.copy()
        T_des[:3, 3] = [x, y, z]
        print(f"\n[CMD] → XYZ  x={x:.3f}  y={y:.3f}  z={z:.3f}")
        q_sol, ok, pe, oe = inverse_kinematics(T_des, q0=self._q)
        verify_ik(T_des, q_sol)
        near, w, cond, _ = check_singularity(q_sol)
        print(f"  [JAC]  w={w:.5f}  cond={cond:.1f}  {'⚠ SINGULAR' if near else '✓ OK'}")
        self.send_joints(q_sol, wait=2.0)
        return q_sol, ok

    # ── Directional moves (relative, step-based) ──────────────────────────────

    def _shift(self, dx, dy, dz, label):
        cur   = get_ee_position(self._q)
        tgt   = cur + np.array([dx, dy, dz])
        T_des = forward_kinematics(self._q).copy()
        T_des[:3, 3] = tgt
        print(f"\n[CMD] {label}  "
              f"({cur[0]:.3f},{cur[1]:.3f},{cur[2]:.3f}) → "
              f"({tgt[0]:.3f},{tgt[1]:.3f},{tgt[2]:.3f})")
        q_sol, ok, pe, oe = inverse_kinematics(T_des, q0=self._q, verbose=False)
        near, w, _, _ = check_singularity(q_sol)
        print(f"  IK err={pe*1000:.2f}mm  manip={w:.4f}  "
              f"{'⚠ SINGULAR' if near else '✓ OK'}")
        self.send_joints(q_sol, wait=1.5)

    def move_forward(self, step=None):
        self._shift( step or self.step_size, 0, 0, f"FORWARD  +X {(step or self.step_size)*100:.0f}cm")

    def move_back(self, step=None):
        self._shift(-(step or self.step_size), 0, 0, f"BACK     -X {(step or self.step_size)*100:.0f}cm")

    def move_left(self, step=None):
        self._shift(0,  step or self.step_size, 0, f"LEFT     +Y {(step or self.step_size)*100:.0f}cm")

    def move_right(self, step=None):
        self._shift(0, -(step or self.step_size), 0, f"RIGHT    -Y {(step or self.step_size)*100:.0f}cm")

    def move_up(self, step=None):
        self._shift(0, 0,  step or self.step_size, f"UP       +Z {(step or self.step_size)*100:.0f}cm")

    def move_down(self, step=None):
        self._shift(0, 0, -(step or self.step_size), f"DOWN     -Z {(step or self.step_size)*100:.0f}cm")

    # ── Sequences ─────────────────────────────────────────────────────────────

    def run_sequence(self, commands, pause=0.5):
        """
        Run a list of named commands.
        Valid: 'forward','back','left','right','up','down','home'
        Also accepts tuples: ('xyz', x, y, z) or ('pose', x, y, z, r, p, y)
        """
        MAP = {
            'forward': self.move_forward,
            'back':    self.move_back,
            'left':    self.move_left,
            'right':   self.move_right,
            'up':      self.move_up,
            'down':    self.move_down,
            'home':    self.go_home,
        }
        print(f"\n{'═'*50}")
        print(f"  SEQUENCE: {len(commands)} commands")
        print(f"{'═'*50}")
        for i, cmd in enumerate(commands):
            print(f"\n  Step {i+1}/{len(commands)}")
            if isinstance(cmd, tuple) and cmd[0] == 'xyz':
                self.move_to_xyz(cmd[1], cmd[2], cmd[3])
            elif isinstance(cmd, tuple) and cmd[0] == 'pose':
                self.move_to_pose(*cmd[1:])
            elif cmd in MAP:
                MAP[cmd]()
            else:
                print(f"  [WARN] Unknown command: {cmd}")
            time.sleep(pause)
        print(f"\n  ✓ Sequence complete.")

    # ── Manual Joint Input Testing ─────────────────────────────────────────────

    def test_joints(self, angles_deg, send_to_robot=True):
        """
        Test a specific set of joint angles (in degrees).
        Runs full FK → IK verify → Jacobian pipeline and optionally sends to robot.

        Usage:
            robot.test_joints([0, -90, 90, -90, -90, 0])
            robot.test_joints([30, -60, 120, -45, -90, 15], send_to_robot=False)
        """
        if len(angles_deg) != 6:
            print("  [ERROR] Provide exactly 6 joint angles in degrees.")
            return None, None, None, None

        q = np.radians(angles_deg)

        print(f"\n{'═'*55}")
        print(f"  JOINT INPUT TEST")
        print(f"{'═'*55}")
        print(f"  Input (deg) : {angles_deg}")
        print(f"  Input (rad) : {np.round(q, 4).tolist()}")

        # Module 2: Forward Kinematics
        T, pos = print_fk(q, label="FK Result")

        # Module 4: IK Verification
        print(f"\n  [IK] Solving from FK pose to verify reachability...")
        q_sol, ok, pe, oe = inverse_kinematics(T, q0=q)
        valid, pos_err, ori_err = verify_ik(T, q_sol)

        # Module 5: Jacobian + Singularity
        near, w, cond, J = check_singularity(q)
        print(f"  [JAC]  manipulability={w:.6f}  cond={cond:.2f}  "
              f"{'⚠ SINGULAR' if near else '✓ OK'}")

        # Joint limit check
        print(f"\n  Joint limit check:")
        all_ok = True
        for i, (angle, (lo, hi)) in enumerate(zip(q, JOINT_LIMITS)):
            in_range = lo <= angle <= hi
            status = "✓" if in_range else "✗ OUT OF RANGE"
            print(f"    J{i+1}: {np.degrees(angle):8.2f}°  "
                  f"[{np.degrees(lo):.0f}° to {np.degrees(hi):.0f}°]  {status}")
            if not in_range:
                all_ok = False

        # Summary
        print(f"\n  ── Summary ──────────────────────────────────────")
        print(f"  IK solution   : {'✓ Found' if ok else '✗ Not found'}")
        print(f"  Pose valid    : {'✓ Yes' if valid else '✗ No'}")
        print(f"  Joint limits  : {'✓ All OK' if all_ok else '✗ Violation'}")
        print(f"  Singularity   : {'⚠ Yes' if near else '✓ No'}")
        print(f"  EE pos        : x={pos[0]:.5f}  y={pos[1]:.5f}  z={pos[2]:.5f} m")
        print(f"{'═'*55}")

        if send_to_robot:
            confirm = input("\n  Send to robot? (y/n): ").strip().lower()
            if confirm == 'y':
                self.send_joints(q, wait=2.0)
                print("  [SIM] Joints sent.")
            else:
                print("  [SKIP] Not sent.")

        return q, T, valid, near

    def interactive_mode(self):
        print(f"\n{'═'*55}")
        print(f"  INTERACTIVE JOINT INPUT MODE")
        print(f"  ── Joint input ──────────────────────────────────")
        print(f"  <j1 j2 j3 j4 j5 j6>  test joint angles (deg)")
        print(f"  send                  send last tested angles to robot")
        print(f"  ── IK input ─────────────────────────────────────")
        print(f"  ik <x> <y> <z>                  IK (position only)")
        print(f"  ik <x> <y> <z> <r> <p> <yaw>   IK (position + orientation)")
        print(f"  ── FK input ─────────────────────────────────────")
        print(f"  fk <j1> <j2> <j3> <j4> <j5> <j6>  FK from joint angles (deg)")
        print(f"  ── Other ────────────────────────────────────────")
        print(f"  home | status | zeros | quit")
        print(f"{'═'*55}")

        last_q = None

        while True:
            try:
                raw = input("\n  > ").strip()
            except (KeyboardInterrupt, EOFError):
                print("\n  [EXIT] Interactive mode ended.")
                break

            if not raw:
                continue

            parts = raw.split()
            cmd   = parts[0].lower()

            # ── Quit ──────────────────────────────────────────────────────────
            if cmd == 'quit':
                print("  [EXIT] Interactive mode ended.")
                break

            # ── Presets ───────────────────────────────────────────────────────
            elif cmd == 'home':
                self.go_home()
                last_q = HOME_ANGLES.copy()

            elif cmd == 'zeros':
                self.go_zeros()
                last_q = np.zeros(6)

            elif cmd == 'status':
                self.status()

            # ── Send last tested angles to robot ──────────────────────────────
            elif cmd == 'send':
                if last_q is None:
                    print("  [WARN] Nothing to send. Run IK or enter joint angles first.")
                else:
                    print(f"  [SIM] Sending: {np.round(np.degrees(last_q), 2).tolist()} deg")
                    self.send_joints(last_q, wait=2.0)

            # ── IK — give EE position (and optional orientation) ──────────────
            elif cmd == 'ik':
                # ik x y z
                if len(parts) == 4:
                    try:
                        x, y, z = float(parts[1]), float(parts[2]), float(parts[3])
                    except ValueError:
                        print("  [ERROR] Usage: ik x y z   e.g. ik 0.3 0.2 0.5")
                        continue

                    T_cur      = forward_kinematics(self._q)
                    T_des      = T_cur.copy()
                    T_des[:3, 3] = [x, y, z]
                    print(f"\n  [IK] Target EE pos: x={x}  y={y}  z={z}")

                # ik x y z roll pitch yaw
                elif len(parts) == 7:
                    try:
                        x, y, z = float(parts[1]), float(parts[2]), float(parts[3])
                        r, p, yw = float(parts[4]), float(parts[5]), float(parts[6])
                    except ValueError:
                        print("  [ERROR] Usage: ik x y z roll pitch yaw")
                        continue

                    r_r, p_r, yw_r = np.radians(r), np.radians(p), np.radians(yw)
                    Rz = np.array([[np.cos(yw_r), -np.sin(yw_r), 0],
                                    [np.sin(yw_r),  np.cos(yw_r), 0],
                                    [0,             0,            1]])
                    Ry = np.array([[ np.cos(p_r), 0, np.sin(p_r)],
                                    [0,            1, 0           ],
                                    [-np.sin(p_r), 0, np.cos(p_r)]])
                    Rx = np.array([[1, 0,           0          ],
                                    [0, np.cos(r_r), -np.sin(r_r)],
                                    [0, np.sin(r_r),  np.cos(r_r)]])
                    T_des          = np.eye(4)
                    T_des[:3, :3]  = Rz @ Ry @ Rx
                    T_des[:3,  3]  = [x, y, z]
                    print(f"\n  [IK] Target EE pos: x={x}  y={y}  z={z}  "
                          f"roll={r}°  pitch={p}°  yaw={yw}°")

                else:
                    print("  [ERROR] Usage:")
                    print("    ik x y z                  (position only)")
                    print("    ik x y z roll pitch yaw   (position + orientation)")
                    continue

                # Run IK
                q_sol, ok, pe, oe = inverse_kinematics(T_des, q0=self._q)

                print(f"\n  ── IK Result ────────────────────────────────────")
                print(f"  Converged     : {'✓ Yes' if ok else '✗ No'}")
                print(f"  Pos error     : {pe*1000:.4f} mm")
                print(f"  Ori error     : {np.degrees(oe):.4f}°")
                print(f"  Joint angles  :")
                for i, a in enumerate(q_sol):
                    print(f"    J{i+1}: {np.degrees(a):8.3f}°   ({a:.5f} rad)")

                # Singularity check
                near, w, cond, _ = check_singularity(q_sol)
                print(f"  Manipulability: {w:.6f}")
                print(f"  Condition #   : {cond:.2f}")
                print(f"  Singularity   : {'⚠ Yes' if near else '✓ No'}")

                # Verify
                verify_ik(T_des, q_sol)

                if ok:
                    last_q = q_sol
                    print(f"\n  [TIP] Type 'send' to move the robot to these angles.")
                else:
                    print(f"\n  [WARN] IK did not converge — 'send' not recommended.")

            # ── FK — give joint angles, get EE position ───────────────────────
            elif cmd == 'fk':
                if len(parts) != 7:
                    print("  [ERROR] Usage: fk j1 j2 j3 j4 j5 j6   (degrees)")
                    print("  Example: fk 0 -90 90 -45 -90 0")
                    continue

                try:
                    angles = [float(p) for p in parts[1:]]
                except ValueError:
                    print("  [ERROR] Non-numeric values. Use degrees.")
                    continue

                q = np.radians(angles)
                T = forward_kinematics(q)
                pos = T[:3, 3]
                r, p, y = get_ee_rpy(q)
                near, w, cond, _ = check_singularity(q)

                print(f"\n  ── FK Result ────────────────────────────────────")
                print(f"  Input joints  : {angles} deg")
                print(f"  EE position   : x={pos[0]:.5f}  y={pos[1]:.5f}  z={pos[2]:.5f}  (m)")
                print(f"  EE orientation: roll={r:.3f}°  pitch={p:.3f}°  yaw={y:.3f}°")
                print(f"\n  Transform matrix T0_6:")
                for row in T:
                    print("    " + "  ".join(f"{v:8.4f}" for v in row))
                print(f"\n  Manipulability: {w:.6f}")
                print(f"  Condition #   : {cond:.2f}")
                print(f"  Singularity   : {'⚠ Yes' if near else '✓ No'}")

                last_q = q
                print(f"\n  [TIP] Type 'send' to move the robot to these angles.")

            # ── Joint angle input (6 numbers) ─────────────────────────────────
            elif len(parts) == 6:
                try:
                    angles = [float(p) for p in parts]
                except ValueError:
                    print("  [ERROR] Unrecognised command. Type 6 joint angles or use ik / fk.")
                    continue

                if any(abs(a) > 360 for a in angles):
                    print("  [WARN] Some angles exceed ±360°. Proceeding anyway.")

                result = self.test_joints(angles, send_to_robot=False)
                if result[0] is not None:
                    last_q = result[0]
                    print(f"  [TIP] Type 'send' to move the robot to these angles.")

            else:
                print(f"  [ERROR] Unknown command '{raw}'.")
                print(f"  Type 'ik', 'fk', 6 joint angles, or one of: send home status zeros quit")

    def status(self):
        """Print full robot status: joints, FK, Jacobian."""
        print(f"\n{'═'*55}")
        print(f"  ROBOT STATUS")
        print(f"{'═'*55}")
        q = self.read_joints()
        print_fk(q, label="LIVE FK")
        near, w, cond, J = check_singularity(q)
        print(f"\n  Jacobian (6×6):")
        labels = ['Jvx', 'Jvy', 'Jvz', 'Jwx', 'Jwy', 'Jwz']
        for i, row in enumerate(J):
            print(f"    {labels[i]}  " + "  ".join(f"{v:8.4f}" for v in row))
        print(f"\n  Manipulability : {w:.6f}")
        print(f"  Condition #    : {cond:.2f}")
        print(f"  Singularity    : {'⚠ YES' if near else '✓ No'}")
        print_dh_table()


# ══════════════════════════════════════════════════════════════════════════════
# ENTRY POINT
# ══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":

    robot = UR5Controller(host='localhost', port=23000, step_size=0.05)
    robot.start()
    time.sleep(1.0)

    print_dh_table()
    robot.go_home()
    robot.status()

    print("\n\n── DEMO 1: Directional Moves ──")
    robot.move_forward()
    robot.move_left()
    robot.move_up()
    robot.move_right()
    robot.move_down()
    robot.move_back()
    robot.go_home()

    print("\n\n── DEMO 2: Absolute XYZ Target ──")
    robot.move_to_xyz(0.3, 0.2, 0.4)
    time.sleep(1.0)
    robot.go_home()

    print("\n\n── DEMO 3: Full Pose Control ──")
    robot.move_to_pose(x=0.3, y=0.1, z=0.5, roll_deg=180, pitch_deg=0, yaw_deg=90)
    time.sleep(1.0)
    robot.go_home()

    print("\n\n── DEMO 4: Sequence ──")
    robot.run_sequence([
        'forward', 'forward', 'left', 'up',
        ('xyz', 0.3, 0.2, 0.5),
        'home',
    ])

    print("\n\n── DEMO 5: Singularity Detection ──")
    robot.go_zeros()
    robot.status()
    robot.go_home()

    print("\n\n── DEMO 6: test_joints ──")
    robot.test_joints([0, -90, 90, -45, -90, 0], send_to_robot=False)
    robot.test_joints([0,   0,  0,   0,   0, 0], send_to_robot=False)

    print("\n\n── DEMO 7: Interactive Mode ──")
    robot.interactive_mode()

    robot.stop()