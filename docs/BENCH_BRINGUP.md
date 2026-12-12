# SKYCON ADDC 2026 — Bench Bring-Up & First-Flight Checklist

> **MANDATORY SAFETY RULE:** Complete **Section 1 (Props-Off Bench Checklist)** with **ALL PROPELLERS REMOVED** before any powered motor or flight test. Never bypass ArduPilot pre-arm checks (`ARMING_CHECK=1`).

---

## 1. Props-Off Bench Checklist

### 1.1 Power & Battery Calibration
- [ ] Inspect LiPo pack, XT60/power module wiring, and Pi 5V BEC voltage under load (`>= 5.05V`, zero undervoltage throttling).
- [ ] Verify Pixhawk `BATT_MONITOR=4` voltage reading matches a calibrated multimeter within `±0.1V`.
- [ ] **Verify LiPo cell count** in `params/skycon_competition.parm`:
  - **3S LiPo:** `BATT_LOW_VOLT=10.5`, `BATT_CRT_VOLT=10.0`
  - **4S LiPo:** update to `BATT_LOW_VOLT=14.0`, `BATT_CRT_VOLT=13.2`

### 1.2 Raspberry Pi 4 UART & Udev Setup
- [ ] Run `sudo bash deployment/raspberry-pi/configure.sh` on the Pi (disables serial login console, enables hardware UART, installs `99-skycon-pixhawk.rules` for `/dev/skycon_pixhawk`).
- [ ] Confirm Pi `TELEM2` TX/RX wiring (Pi TX → Pixhawk RX, Pi RX → Pixhawk TX, shared GND, no RTS/CTS `BRD_SER2_RTSCTS=0`).

### 1.3 MAVLink 2 Link, 1 Hz Heartbeat & Parameters
- [ ] Apply competition profile (`params/skycon_competition.parm`):
  ```bash
  python tools/apply_params.py --file params/skycon_competition.parm --port /dev/skycon_pixhawk --baud 921600
  ```
  *(If Pixhawk TELEM2 is currently at 57600 or 115200, apply once at that baud, reboot Pixhawk, then reconnect at `921600`.)*
- [ ] Run parameter read-back verification and confirm **100% PASS**:
  ```bash
  python tools/verify_params.py --file params/skycon_competition.parm --port /dev/skycon_pixhawk --baud 921600 --arena-check
  ```
- [ ] Verify `HEARTBEAT` (`1 Hz` companion → Pixhawk) keeps `FS_GCS_ENABLE=2` satisfied while in `GUIDED`/`AUTO`.

### 1.4 Sensors, RC Mapping & Pre-Arm Checks
- [ ] Complete Accelerometer & Compass calibration in Mission Planner (no compass offsets > 300 mGauss, no `PreArm: Mag` errors).
- [ ] Confirm RC transmitter `RC1` (Roll) and `RC2` (Pitch) rest within `1485–1515 µs` at neutral.
- [ ] Map 3-pos / 6-pos RC Flight Mode switch (`FLTMODE1..6`) so the pilot ALWAYS has instant one-flip access to **`LOITER`**, **`STABILIZE`**, **`RTL`**, and **`AUTO`**.
- [ ] Confirm `ARMING_CHECK=1` is active; verify that holding pitch/roll stick off-center blocks arming and displays the exact `STATUSTEXT` reason in the GCS UI.

### 1.5 Geofence & Failsafe Verification (Props Off)
- [ ] Confirm `FENCE_ENABLE=1`, `FENCE_TYPE=7`, `FENCE_ACTION=1` (`RTL`), `FENCE_ALT_MAX=13.0`, `RTL_ALT=600` (`6.0m < 13.0m`).
- [ ] **Radio Failsafe (`FS_THR_ENABLE=1`):** Power off RC transmitter while disarmed/testing in Mission Planner → confirm Failsafe triggers `RTL`.
- [ ] **GCS / Companion Failsafe (`FS_GCS_ENABLE=2`):** Stop companion script while in `GUIDED` (bench) → confirm GCS failsafe triggers after timeout.
- [ ] **Battery Failsafe (`FS_BATT_ENABLE=2`):** Verify low-voltage trigger threshold matches your 3S/4S pack.
- [ ] **EKF Failsafe (`FS_EKF_ACTION=1`):** Verify enabled (`FS_EKF_THRESH=0.8`).

---

## 2. ArduCopter Firmware Verification Note
Before field flight, confirm these parameter names/values against your exact **ArduCopter 4.7.x** documentation:
1. `SERIAL2_BAUD=921` maps to `921600` baud on your Pixhawk 2.4.8 board/serial driver.
2. `LAND_SPEED_HIGH` exists and uses cm/s on your ArduCopter build.
3. If flying indoors (`arena_mode: indoor_flow`), verify `FLOW_TYPE`, `RNGFND1_TYPE`, and `EK3_SRC1_*` in `params/skycon_indoor_flow.parm` match your exact optical flow and rangefinder hardware (**AUTO GPS missions do not apply indoors**).

---

## 3. First-Flight Progression Checklist (Field, Outdoors)

### Stage 1: Low Hover & RC Override Test
- [ ] Confirm GPS `3D Fix`, `>= 10` satellites, `HDOP < 1.4`, and clear flight perimeter.
- [ ] Arm in `STABILIZE`, hover at `1.5–2.0m` for `15s`, switch to `LOITER`, confirm solid position/altitude hold with minimal drift.
- [ ] Verify instant manual pilot authority on RC mode switch flip. Land and disarm.

### Stage 2: Simple Waypoint Square (`AUTO`)
- [ ] Upload a 4-point `10m × 10m` square at `3.0m` altitude (`WPNAV_SPEED=180` cm/s).
- [ ] Verify EEPROM read-back, execute takeoff → `AUTO`, observe smooth cornering (`WPNAV_RADIUS=150`), and verify `RTL` lands smoothly at `LAND_SPEED=40` cm/s.

### Stage 3: Full Autonomous Reconnaissance Mission
- [ ] Confirm `config/arena.yaml` values match organizer briefing (`width_m`, `length_m`, `max_alt_m`, `qr_side_m`, `landing_zone_radius_m`).
- [ ] Boot Pi offline (no internet), wait for `PREP` all-green checklist inside the 2-minute prep window, start mission on Flight Marshal signal, and verify `SEARCH → APPROACH → DECODE → REPORT → RTL` completes cleanly with blackbox logs saved in `logs/runs/`.
