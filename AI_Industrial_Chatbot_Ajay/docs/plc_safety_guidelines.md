# Plant Safety Standard: PLC, Control System & Electrical Work

Document No: SAF-ELEC-009-Rev7
Applies to: All maintenance, automation and contractor personnel

## 1. Lockout / Tagout (LOTO) Procedure

LOTO is mandatory before any work on equipment where unexpected energisation,
start-up, or release of stored energy could cause injury.

### 1.1 The Seven Steps

1. **Prepare** — Identify every energy source: electrical, pneumatic,
   hydraulic, thermal, gravitational, and stored (capacitors, springs,
   accumulators).
2. **Notify** — Inform the area operator and the shift supervisor. Record the
   permit number in the LOTO logbook.
3. **Shut down** — Stop the equipment using its normal control sequence. Never
   use an emergency stop as a routine shutdown method.
4. **Isolate** — Open the disconnect switch or breaker. Close and lock manual
   valves for fluid and gas lines.
5. **Apply locks and tags** — Each worker applies their own personal padlock
   to the isolation point using a hasp. Tags must show the worker's name,
   department, date, and reason.
6. **Dissipate stored energy** — Bleed pneumatic and hydraulic lines to zero,
   block or lower suspended loads, and wait the capacitor discharge time
   printed on the drive enclosure (minimum 5 minutes for drives up to 75 kW,
   minimum 15 minutes above 75 kW).
7. **Verify** — Attempt to start the equipment from the local control station,
   then return the selector to OFF. Test for absence of voltage with a meter
   that has been proven live-dead-live on a known source.

### 1.2 Group Lockout

For work involving more than two trades, use a group lockout box. The lead
technician applies the primary lock; each worker adds a personal lock to the
box. The primary lock is removed last.

### 1.3 Lock Removal

Only the person who applied a lock may remove it. If that person is
unavailable, removal requires written authorisation from the Maintenance
Manager and the Plant Safety Officer, and a documented attempt to contact the
lock owner.

## 2. Arc Flash and PPE Requirements

| Task | Minimum PPE Category | Arc Rating |
|---|---|---|
| Operating a breaker with doors closed | Category 1 | 4 cal/cm² |
| Voltage testing inside an MCC bucket | Category 2 | 8 cal/cm² |
| Racking a breaker in or out | Category 3 | 25 cal/cm² |
| Work on switchgear above 600 V | Category 4 | 40 cal/cm² |

The approach boundary for equipment rated 480 V is 1.07 m (limited approach)
and 0.30 m (restricted approach). Only qualified persons with a written
energised work permit may cross the restricted approach boundary.

## 3. PLC Program Change Control

Uncontrolled PLC changes are a leading cause of unplanned downtime and safety
incidents. The following applies to all controllers on site.

### 3.1 Authorisation

- No change may be downloaded to a production PLC without an approved Change
  Request Form (CRF) signed by the Automation Engineer and the Production
  Supervisor.
- Emergency changes may proceed verbally with the Shift Manager's approval,
  but the CRF must be completed within 24 hours.

### 3.2 Backup Requirements

- Take a full program upload and archive it before any change.
- Archives are stored on the automation server under
  `\\plant-srv-01\PLC_Backups\<Line>\<Date>`.
- Retain a minimum of the last 10 versions plus one verified annual baseline.
- Backup files must be named `<PLCName>_<YYYYMMDD>_<CRF number>.acd`.

### 3.3 Online Editing

Online edits to running production PLCs are prohibited except during a
scheduled maintenance window, and never on any routine that forms part of a
safety function.

### 3.4 Safety PLC

Changes to the safety PLC (SIL-rated logic) additionally require:
- Review by a TÜV-certified Functional Safety Engineer
- Re-validation of the affected safety function per the Safety Requirements
  Specification
- Signed proof-test record before the line is released to production
- The safety PLC password must never be shared outside the automation team

## 4. Emergency Stop Systems

- E-stops must be tested monthly on every machine and the result recorded on
  the E-stop test sheet.
- E-stop circuits are Category 3 / Performance Level d per ISO 13849-1.
- Resetting an E-stop must never by itself restart the machine. A separate
  deliberate start action is always required.
- A machine with a faulty E-stop must be taken out of service immediately.

## 5. Working at the MCC

- The MCC room is a restricted area. Access is by badge, and the door must not
  be propped open.
- Do not rack a breaker in or out under load.
- Panel doors must be closed and latched before energising.
- Temporary jumper wires are prohibited. Any jumper installed for testing must
  be tagged yellow and removed before the permit is closed.
- Infrared thermographic survey of all MCC buckets is performed every 6 months.
  Any connection above 60 °C or 20 °C above ambient is logged as a defect.

## 6. Permit-to-Work Validity

| Permit Type | Maximum Validity |
|---|---|
| General maintenance permit | One shift (12 hours) |
| Energised electrical work permit | 8 hours |
| Confined space entry permit | 8 hours, revalidated every 4 hours |
| Hot work permit | 8 hours, with fire watch for 60 minutes after completion |

All permits expire at the end of the issuing shift and must be re-issued, not
extended.

## 7. Incident Reporting

Report all incidents, including near misses, to the Shift Supervisor within
30 minutes. Electrical incidents involving contact, arc, or equipment damage
also require notification to the Plant Safety Officer within 2 hours and a
formal investigation started within 24 hours.
