# SKYCON Cloud-Only Architecture — Field Deployment & Flight Checklist

Operational runbook for **Task 1 (Cloud-Only Map Waypoints, Circles & Rectangles)** spanning **PythonAnywhere Cloud Relay**, **Raspberry Pi 4 Companion**, **Pixhawk 2.4.8 (`TELEM2`)**, and **GCS Browser**.

---

## 1. PythonAnywhere Cloud Relay Deployment

1. **Pull latest code & install dependencies:**
   ```bash
   cd ~/Skycon_upgrade
   git pull origin main
   pip install -r requirements.txt
   ```
2. **Verify compiled SPA bundle & cache headers:**
   - Ensure `frontend/dist/index.html` and `frontend/dist/assets/*` are synced (`npm run build --workspace=frontend` runs `sync-dist.js`).
   - `backend/main.py` serves `index.html` with `Cache-Control: no-cache, no-store, must-revalidate` so browsers always load the latest Cloud-Only GCS UI after deployments.
   - Map `/assets/` in PythonAnywhere **Web -> Static files** to `/home/<user>/Skycon_upgrade/frontend/dist/assets`.
3. **WSGI & SQLite WAL Database (`backend/cloud_db.py`):**
   - Ensure the PythonAnywhere WSGI file points to `wsgi.py` (`from backend.main import app as application`).
   - Database defaults to `<repo_root>/data/skycon_cloud.db` (or set `SKYCON_CLOUD_DB_PATH`) with `PRAGMA journal_mode=WAL` and `BEGIN IMMEDIATE` transactions across workers.
   - Verify `.gitignore` excludes `data/skycon_cloud.db`, `*.db-wal`, and `*.db-shm` (`git status` must show zero `.db*` files).
4. **Reload Web App & Smoke-Check:**
   - Click **Reload** in PythonAnywhere Web dashboard.
   - Check `https://teamskycon.pythonanywhere.com/api/telemetry` returns HTTP `200`.

---

## 2. Raspberry Pi 4 UART & `systemd` Setup

### 2.1 Hardware Wiring & Serial Port
- Wire **Pixhawk `TELEM2`** to **Raspberry Pi 4 UART** (`TX -> GPIO 15 RXD`, `RX -> GPIO 14 TXD`, `GND -> GND`).
- Configure RPi 4 serial port via `sudo raspi-config`:
  - **Interface Options -> Serial Port**:
    - Login shell accessible over serial? **No**
    - Serial port hardware enabled? **Yes**
- Reboot and verify permissions:
  ```bash
  sudo usermod -aG dialout $USER
  ls -l /dev/serial0
  ```

### 2.2 Install Dependencies & Run Bench Preflight
```bash
cd ~/Upgrade_skycon
git pull
~/skycon-env/bin/pip install -r requirements.txt
~/skycon-env/bin/python scripts/verify_pi_uart.py --bench --cloud-url https://teamskycon.pythonanywhere.com
```
Confirm exit code `0` (`[PASS]` on Serial R/W, MAVLink v2 `0xFD` Heartbeat, `SERIAL2_PROTOCOL`, `SERIAL2_BAUD`, `RC_CHANNELS Trim`, `EEPROM Mission List`, `Cloud HTTPS Relay`; GPS is `WARN` indoors with `--bench`).

### 2.3 Install & Start `systemd` Service
Copy and enable [`scripts/skycon-pi.service`](../scripts/skycon-pi.service):
```bash
sudo cp scripts/skycon-pi.service /etc/systemd/system/skycon-pi.service
sudo systemctl daemon-reload
sudo systemctl enable --now skycon-pi
sudo systemctl status skycon-pi
journalctl -u skycon-pi -f
```
Key environment variables baked into `skycon-pi.service`:
- `MAVLINK20=1`
- `SKYCON_MAVLINK_PORT=/dev/serial0`
- `SKYCON_MAVLINK_BAUD=57600`
- `SKYCON_CLOUD_URL=https://teamskycon.pythonanywhere.com`
- `SKYCON_ALLOW_ARMING=True`
- `SKYCON_MIN_SATS=10`

---

## 3. Required Pixhawk 2.4.8 (ArduCopter) Parameters

| Parameter | Required Value | Purpose |
| :--- | :--- | :--- |
| `SERIAL2_PROTOCOL` | `2` | MAVLink2 protocol on `TELEM2` (matching `MAVLINK20=1`) |
| `SERIAL2_BAUD` | `57` | `57600` baud UART link to Raspberry Pi 4 (`/dev/serial0`) |
| `WPNAV_RADIUS` | `150` (`<= 200` cm) | `1.5m` waypoint acceptance radius; prevents wide corner rounding on 8–15m shapes |
| `WPNAV_SPEED` | `200` (cm/s) | Controlled `2.0 m/s` cruise speed for small search circles and rectangles |
| `RTL_ALT` | `1500` (cm = `15m`) | Safe obstacle-clearance RTL return altitude |
| `ARMING_CHECK` | `1` | Enforce full pre-arm safety checks; **never** force-arm (`21196`) |

---

## 4. 3-Stage Field Test Protocol

### Stage 0: Bench Test (PROPS OFF)
1. **Remove all propellers.** Connect flight battery to Pixhawk and power Raspberry Pi 4 + 4G/hotspot.
2. Run bench preflight over SSH:
   ```bash
   ~/skycon-env/bin/python scripts/verify_pi_uart.py --bench
   ```
   Verify exit code `0`, `MAVLink2 (0xFD)` heartbeat, `SERIAL2_PROTOCOL=2`, `SERIAL2_BAUD=57`, `RC_CHANNELS Trim` (`CH1/CH2` inside `1450–1550` us), and `Cloud HTTPS Relay` HTTP `200`.
3. Open `https://teamskycon.pythonanywhere.com` in browser (hard reload if needed). Confirm Cloud Telemetry HUD shows **Link Alive** (`link_alive=true`) at ~4 Hz.
4. Draw a Circle shape on the map -> click **UPLOAD** -> verify badge transitions strictly from `UPLOADING` -> `UPLOADED & VERIFIED ✓` (`verified_count === expected_count`). Edit radius slightly -> confirm verified badge invalidates immediately (`verified=false`) and **AUTHORIZE & EXECUTE MISSION** locks until re-uploaded.
5. Verify safety controls (`RTL`, `LOITER`/`STABILIZE`, `DISARM`) switch Pixhawk mode cleanly via Priority-1 Cloud queue and confirm `STATUSTEXT` errors appear in the HUD console when pre-arm fails.

### Stage 1: Outdoor Manual Check (`LOITER` Flight + Cloud `RTL`)
1. Mount propellers outdoors in an open test zone; keep pilot transmitter powered on in `LOITER` and safety switch pressed.
2. Run strict outdoor preflight (**no `--bench` flag**):
   ```bash
   ~/skycon-env/bin/python scripts/verify_pi_uart.py
   ```
   **Do NOT fly unless exit code is `0` (`FAIL=0`):** confirms `GPS_RAW_INT` `fix >= 3`, `satellites >= 10`, `hdop < 1.4`, and `CH1/CH2` sticks neutral (`1450–1550` us).
3. Arm and take off manually in `LOITER` to ~5m hover. Confirm clean hover stability and continuous HUD telemetry (`alt`, `sats`, `battery`).
4. Trigger **Cloud `RTL`** from GCS (keeping TX ready to switch back to `LOITER` anytime). Confirm immediate `RTL` mode transition and smooth autonomous landing/disarm.

### Stage 2: First Cloud Autonomous Circle & Rectangle Flight
1. Ensure aircraft is disarmed outdoors with TX in `LOITER`, sticks centered, and pilot ready on mode override switch.
2. Plan a **Circle** (`radius: 8–10m`, `altitude: 7m`, `laps: 1`, `CW`) inside field clearance -> click **UPLOAD** -> wait for `UPLOADED & VERIFIED ✓`.
3. Press **AUTHORIZE & EXECUTE MISSION**. Raspberry Pi executes `GUIDED -> ARM -> TAKEOFF -> climb monitor (tolerance >= +/-1.0m) -> SET_CURRENT(2) -> AUTO` locally over UART.
4. Monitor live telemetry & `STATUSTEXT` messages in GCS as the drone climbs to ~7m, enters `AUTO`, tracks the perimeter waypoints cleanly, and executes terminal `RTL`.
5. After landing & disarming, plan a 4-point **Rectangle** (`altitude: 8–9m`) -> **UPLOAD** -> wait for `UPLOADED & VERIFIED ✓` -> **EXECUTE**. Test one controlled **Cloud `RTL` abort** mid-climb or TX `LOITER` takeover to verify instant preemption.
