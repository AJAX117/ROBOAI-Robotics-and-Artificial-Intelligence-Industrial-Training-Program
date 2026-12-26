# CB-1200 Belt Conveyor System — Specification & Service Manual

Document No: SPEC-CB1200-Rev2
Line: Packaging Line 3

## 1. System Specification

| Parameter | Value |
|---|---|
| Model | CB-1200 |
| Belt width | 1200 mm |
| Centre-to-centre length | 24.5 m |
| Rated capacity | 320 tonnes per hour |
| Belt speed (nominal) | 1.6 m/s |
| Belt speed range (VFD) | 0.4 to 2.2 m/s |
| Inclination | 12 degrees |
| Drive motor | 22 kW, 415 V, 4-pole |
| Gearbox | Helical bevel, ratio 25:1 |
| VFD | Siemens G120, 30 kW frame |
| Belt type | EP 500/4, 5 mm top cover, 2 mm bottom cover |
| Belt joint | Vulcanised, 400 mm step splice |
| Drive pulley diameter | 500 mm, lagged 12 mm rubber |
| Tail pulley diameter | 400 mm |
| Idler spacing (carry side) | 1200 mm |
| Idler spacing (return side) | 3000 mm |
| Take-up type | Screw take-up, 600 mm travel |

## 2. Safety Devices

| Device | Function | Test Interval |
|---|---|---|
| Pull-cord switches (both sides, 20 m spacing) | Emergency stop along the length | Monthly |
| Belt misalignment switches (4 off) | Alarm at 40 mm drift, trip at 75 mm | Monthly |
| Zero-speed / underspeed sensor | Trips on belt slip below 80 % of setpoint for 5 s | Quarterly |
| Chute blockage level probe | Stops upstream feed | Quarterly |
| Guarding interlocks on drive and tail | Prevents access to nip points | Monthly |

**WARNING:** Nip points at the drive pulley, tail pulley, and every idler are
capable of causing amputation. Never attempt to remove spillage, adjust a
scraper, or true a belt while the conveyor is running.

**WARNING:** Belt tension is stored energy. Before removing a splice or
releasing the take-up, verify the belt is restrained with an approved belt
clamp on both sides of the work area.

## 3. Lockout Sequence Before Servicing

Follow SAF-ELEC-009 for the full LOTO standard. Conveyor-specific steps:

1. Stop the conveyor from the HMI and allow the belt to come to a complete
   standstill. Do not use a pull-cord for routine stopping.
2. Isolate the VFD at the local isolator and apply a personal lock and tag.
3. Wait a minimum of 5 minutes for the VFD DC bus capacitors to discharge.
   Confirm the DC bus LED on the drive is extinguished.
4. On inclined sections, engage the mechanical backstop or install the anti-
   runback pin before working under the belt. A loaded inclined belt will
   roll back when the brake is released.
5. Relieve take-up tension only after the belt clamps are fitted.
6. Verify absence of voltage at the motor terminal box using a proven meter.
7. Barricade the walkway beneath the work area and post a warning sign.

## 4. Maintenance Schedule

| Task | Interval |
|---|---|
| Walk-down inspection: belt tracking, spillage, unusual noise | Daily |
| Clean belt scrapers and check blade contact | Daily |
| Check for seized idlers by touch or thermal camera | Weekly |
| Gearbox oil level check | Weekly |
| Drive chain / coupling inspection | Monthly |
| Pull-cord and misalignment switch function test | Monthly |
| Belt splice inspection | Quarterly |
| Gearbox oil change (ISO VG 220 synthetic) | Every 8000 hours or 2 years |
| Pulley lagging wear measurement | Every 6 months |
| Belt thickness measurement | Annually |

### 4.1 Wear Limits

- Replace the belt when top cover thickness falls below 2.0 mm at any point.
- Replace pulley lagging when remaining thickness is below 4 mm.
- Replace idler rollers when shell wear exceeds 3 mm or the roller does not
  turn freely by hand.
- Replace scraper blades when 60 % of the original blade height is worn.

## 5. Belt Tracking Adjustment

Track the belt with the conveyor running empty, and adjust only one component
at a time. Allow at least three full belt revolutions between adjustments.

Rules:
- The belt moves toward the side of the idler that it contacts first.
- Adjust the carry side using the carrying idlers; adjust the return side
  using the return idlers and the tail pulley.
- Never adjust the drive pulley to correct tracking.
- Maximum idler skew is 2 degrees.
- If the belt consistently runs off in the same place regardless of load, the
  cause is usually a bad splice or a bent frame, not idler alignment.

## 6. Fault Codes

| Code | Meaning | First Action |
|---|---|---|
| CV-01 | Pull-cord activated | Identify and reset the tripped switch at source, then reset at the HMI |
| CV-02 | Belt misaligned — trip | Inspect for material build-up on pulleys and idlers |
| CV-03 | Underspeed / belt slip | Check take-up tension and drive pulley lagging condition |
| CV-04 | VFD fault — overcurrent | Check for a jammed or overloaded belt before resetting |
| CV-05 | Motor thermistor trip | Allow motor to cool; check ambient and cooling fan |
| CV-06 | Chute blocked | Isolate, clear the blockage from the designated access door only |
| CV-07 | Guard interlock open | Close and latch all guards, then reset |
| CV-08 | Gearbox oil temperature high | Trip at 95 °C; check oil level and grade |

Do not reset CV-04 more than twice consecutively. Repeated overcurrent
indicates a mechanical problem that must be investigated.

## 7. Belt Splicing

Vulcanised splices are performed only by certified splicers.

- Step splice, 4 ply, 400 mm step length
- Cure temperature: 145 °C
- Cure pressure: 10 bar
- Cure time: 30 minutes at temperature, plus cooling to below 70 °C under
  pressure before releasing the press
- Minimum splice efficiency: 65 % of belt rated tension
- A new splice must be run empty for 2 hours before loading

## 8. Spare Parts

| Part | Part Number |
|---|---|
| Carry idler roller, 1200 mm | CB1200-IDL-C |
| Return idler roller, 1200 mm | CB1200-IDL-R |
| Primary scraper blade set | CB1200-SCR-P |
| Secondary scraper blade set | CB1200-SCR-S |
| Pull-cord switch | CB1200-PCS-02 |
| Misalignment switch | CB1200-MAS-01 |
| Drive pulley lagging kit | CB1200-LAG-500 |
| Belt, per metre, EP 500/4 | CB1200-BLT-EP500 |
