# CP-200 Series Centrifugal Pump — Operation & Maintenance Manual

Document No: OM-CP200-Rev4
Equipment Class: Rotating — Category A (critical service)

## 1. Technical Specifications

| Parameter | Value |
|---|---|
| Model | CP-200 / CP-200H |
| Rated flow | 145 m³/h |
| Rated head | 62 m |
| Rated speed | 2950 rpm |
| Motor rating | 45 kW, 415 V, 3-phase, 50 Hz |
| Impeller diameter | 265 mm |
| Suction / discharge | DN150 / DN125 |
| Maximum casing pressure | 16 bar |
| Maximum liquid temperature | 120 °C (standard seal), 180 °C (high-temp seal) |
| Bearing type | DE: 6310-C3, NDE: 6308-C3 |
| Mechanical seal | John Crane Type 21, 45 mm shaft |
| Dry weight | 410 kg |

## 2. Safety Warnings

**WARNING:** Never operate the pump against a fully closed discharge valve for
more than 60 seconds. Internal recirculation will cause rapid temperature rise
and seal failure.

**WARNING:** Before any mechanical work, isolate and lock out the motor at the
MCC, close and tag the suction and discharge valves, and vent the casing
through the drain valve. Confirm zero pressure at the casing gauge before
removing any bolt.

**CAUTION:** The pump casing may remain above 60 °C for up to 45 minutes after
shutdown. Wear thermal gloves.

**CAUTION:** Never run the pump dry. Minimum continuous stable flow is
32 m³/h. Operation below this point causes cavitation damage to the impeller.

## 3. Routine Maintenance Schedule

| Task | Interval |
|---|---|
| Visual inspection for leaks and abnormal noise | Daily |
| Vibration reading (velocity, mm/s RMS) | Weekly |
| Bearing temperature log | Weekly |
| Bearing lubrication — regrease | Every 2000 operating hours |
| Mechanical seal inspection | Every 4000 operating hours |
| Coupling alignment check | Every 6000 operating hours |
| Impeller clearance check | Every 8000 operating hours |
| Full overhaul | Every 24000 operating hours or 3 years |

### 3.1 Bearing Lubrication

Use Shell Gadus S2 V100 2 lithium-complex grease. Do not mix grease types.

- Drive-end bearing: 22 grams per regrease interval
- Non-drive-end bearing: 15 grams per regrease interval

Regrease with the pump running at normal speed. Remove the drain plug, inject
grease slowly, run for 30 minutes with the drain plug open, then refit the plug.

Over-greasing is the most common cause of premature bearing failure on this
model. Do not exceed the stated quantities.

## 4. Vibration Limits (ISO 10816-3, Group 1, rigid mounting)

| Zone | Velocity (mm/s RMS) | Action |
|---|---|---|
| A — Good | < 2.3 | No action |
| B — Acceptable | 2.3 to 4.5 | Continue, trend weekly |
| C — Unsatisfactory | 4.5 to 7.1 | Plan corrective work within 30 days |
| D — Unacceptable | > 7.1 | Shut down immediately |

Bearing temperature alarm setpoint: 85 °C. Trip setpoint: 95 °C.

## 5. Torque Specifications

| Fastener | Size | Torque |
|---|---|---|
| Casing cover bolts | M20 | 285 Nm |
| Bearing housing bolts | M12 | 78 Nm |
| Impeller retaining nut | M24 | 340 Nm |
| Baseplate hold-down bolts | M20 | 250 Nm |
| Coupling guard bolts | M8 | 22 Nm |
| Seal gland nuts | M10 | 45 Nm |

Tighten casing cover bolts in a diagonal star pattern in three passes:
40 %, 70 %, then 100 % of final torque.

## 6. Alignment Tolerances

Measured at the coupling with a dial indicator or laser alignment tool, with
the machine at operating temperature:

- Parallel (offset) misalignment: maximum 0.05 mm
- Angular misalignment: maximum 0.03 mm per 100 mm of coupling diameter
- Soft foot: maximum 0.05 mm at any foot

## 7. Troubleshooting

### Alarm Codes

| Code | Meaning | First Action |
|---|---|---|
| E-101 | Motor overload trip | Check discharge valve position and liquid density |
| E-102 | Low suction pressure | Check strainer differential and tank level |
| E-118 | Bearing temperature high | Verify grease condition and cooling water flow |
| E-204 | Seal flush flow low | Check Plan 11 flush line orifice for blockage |
| E-207 | Vibration high | Compare against ISO 10816-3 zones, inspect coupling |
| E-311 | Motor winding temperature high | Check ambient temperature and motor cooling fan |

### Common Faults

**Pump does not deliver rated flow**
Likely causes: suction strainer blocked, impeller wear ring clearance excessive
(replace when radial clearance exceeds 0.65 mm), air ingress at suction flange
gasket, or reverse rotation.

**Excessive noise resembling gravel in the casing**
This is cavitation. Verify NPSH available exceeds NPSH required by at least
1.0 m. Check suction line for partially closed valves.

**Seal leakage above 5 drops per minute**
Replace the mechanical seal. Do not attempt to tighten the gland to stop
leakage on a Type 21 seal; this destroys the faces.

## 8. Spare Parts

| Part | Part Number |
|---|---|
| Mechanical seal kit | CP200-SK-45 |
| Bearing set (DE + NDE) | CP200-BRG-01 |
| Wear ring set | CP200-WR-265 |
| Casing gasket | CP200-GSK-16 |
| Shaft sleeve | CP200-SLV-45 |
| Impeller (265 mm) | CP200-IMP-265 |

Recommended minimum stock: one mechanical seal kit and one bearing set per
installed pump.
