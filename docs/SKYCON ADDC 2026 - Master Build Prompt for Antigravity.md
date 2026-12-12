# SKYCON ADDC 2026: Master Build Prompt for Antigravity

*How to use this: open your SKYCON repo in Antigravity, switch to the highest reasoning mode, and paste PART A first (it sets the rules and context). Then paste ONE phase at a time (Phase 0, 1, 2 ...). Do not move to the next phase until the agent shows the acceptance gate for the current one passing. Anything in \[BRACKETS\] is something only you can fill in after asking the organizers.*

---

## PART A: PASTE THIS FIRST (context and rules for the agent)

You are a senior robotics and UAV software engineer. You are helping a student team finish SKYCON, a complete drone software system, for the SAE ISS Autonomous Drone Development Challenge (ADDC) 2026. The result must work on competition day on real hardware, not just in a demo. Prefer reliability over cleverness. Do not rewrite code that already works; audit first, then refactor only where needed, and explain each change in one or two lines.

### A1. The competition mission (from the rulebook)

- Mission theme: Autonomous Reconnaissance and Intelligence Recovery (human-machine interaction).
- The UAV autonomously takes off from a launch location assigned by the organizers, surveys a reconnaissance area, locates the Intelligence Cache (a box), detects and scans ONE QR code on the top surface of the cache, and decodes TWO digits of a four-digit lock code. No physical contact with the cache or QR is allowed.
- A ground operative simultaneously solves puzzles to get the other two digits. The team combines all four digits to unlock the cache. Only then can the package be retrieved and carried to the Finish Zone.
- Timeline: 2 minutes preparation (UAV powered but DISARMED until the Flight Marshal instructs), then the mission timer starts at the official start signal. The whole mission (UAV, ground operative, retrieval, return) must finish within 5 minutes. One attempt per round.
- The UAV must operate autonomously. Any manual takeover aborts the mission and no dynamic score is awarded (emergency or Flight Marshal instruction only). The UAV must stay inside the flight boundaries. A controlled autonomous landing inside the designated zone is required. Location and orientation of the cache and QR may change between rounds.
- Dynamic points (250 total): autonomous takeoff 20, reconnaissance and navigation 40, cache detection 30, QR detect and decode (2 digits) 40, ground puzzle 40, unlock cache 30, retrieve package 20, return to finish zone 20, safe completion 10. The UAV owns about 130 of these points directly.
- Vehicle rules: multirotor, electric, commercial LiPo only, max 1.2 m in each dimension, max 2 kg, 2.4 GHz radio required, no metal propellers, propeller guards required, team number visible.
- Technical Design Report (100 points) includes: mission concept and architecture 20, UAV design 20, autonomous navigation strategy 15, computer vision and QR detection 15, analysis 10, safety and risk 10, unique technology 10. Build the software so that its evidence (diagrams, logs, plots) can go straight into the report.

### A2. Open items: never hardcode, always put in one config file

Create `config/arena.yaml` with these as explicit, documented fields (use sensible defaults and mark each default with `# CONFIRM WITH ORGANIZERS`):

```yaml
arena_mode: outdoor_gps        # outdoor_gps | indoor_flow
launch_point: assigned_at_event
recon_area: {shape: rectangle, width_m: [ARENA_W], length_m: [ARENA_L]}
max_alt_m: [MAX_ALT]
search_alt_m: 3.0
decode_alt_m: 2.0
qr_side_m: [QR_SIZE]
qr_payload_format: auto        # auto = accept any text, extract two digits
digit_order: uav_first         # uav_first | uav_last (operator can swap in the UI)
mission_hard_rtl_s: 260        # force return at T+4:20
prep_time_s: 120
landing_zone_radius_m: [LZ_R]
camera: {fov_h_deg: [FOV], width: 1280, height: 720}
```

### A3. Non-negotiable engineering rules

1. The Raspberry Pi must be able to run the ENTIRE mission with no internet and no cloud. The cloud is an optional mirror only.
2. One supervisor state machine owns all flight-mode changes and all setpoints. No other module may command the Pixhawk directly.
3. Never arm without passing pre-arm checks. Never force-arm. Never send motor commands in any test unless the test runbook says props are off or the vehicle is in the approved flight area.
4. If the pilot switches mode on the RC transmitter, the software must stop commanding and never fight the pilot. It then marks the mission as manually aborted.
5. Every decision must be logged with a timestamp (monotonic and UTC), so any run can be replayed and explained to judges.
6. Every phase ends with: a short summary, how to run it, automated tests, and the acceptance gate result. If a gate fails, fix it before continuing.
7. Where you are unsure about an ArduPilot parameter name or behavior for our firmware version, say so and tell me to verify it against the ArduCopter docs. Do not invent parameter names.

### A4. Target stack (keep what exists, change only if there is a reason)

- Companion computer: Raspberry Pi 4, Python 3.11, pymavlink, OpenCV (with opencv-contrib for WeChat QR if it installs, with automatic fallback), NumPy, FastAPI, uvicorn, SQLite (WAL).
- Flight controller: Pixhawk 2.4.8 running ArduCopter, connected to the Pi over a TELEM2 UART at a high baud rate.
- GCS: the existing React and TypeScript web app, served by the Pi itself over its own Wi-Fi hotspot (works with zero internet). Cloud relay (PythonAnywhere) stays as an optional store-and-forward mirror for demos and remote viewing.

---

## PHASE 0: Audit the existing repository

Read `backend/` and `frontend/` fully. Produce `docs/AUDIT.md` with: a module map, every place that sends a MAVLink command, every place that changes flight mode, every dependency on the cloud, every hardcoded threshold, and a list of dead or duplicated code. Specifically compare `fsm.py` with the stage A/B logic in `companion_vision_node.py` and tell me which commands each can issue.

**Gate:** AUDIT.md exists and lists a concrete refactor plan with the order of changes. Stop and wait for my approval.

---

## PHASE 1: Foundation (config, logging, links)

1. Implement `config/arena.yaml` loading with validation and a CLI to print the effective config.
2. Build a `blackbox` logger: one folder per run containing a raw MAVLink tlog, telemetry CSV at 10 Hz, an events JSON-lines file, annotated video, and decode evidence frames. Flush to disk every second so a power cut loses at most one second.
3. Build a robust MAVLink connection layer: auto-reconnect, heartbeat monitor, message rate statistics, and a thread-safe telemetry cache. Companion heartbeats must be sent to the Pixhawk at 1 Hz.
4. Time handling: every camera frame gets a monotonic capture timestamp, and telemetry can be interpolated to that timestamp (keep the existing TelemetryBuffer idea).
5. Provide a `--sim` flag that connects to ArduPilot SITL instead of the serial port, so every later phase can be tested without hardware.

**Gate:** unit tests pass; connecting to SITL shows telemetry in the log; unplugging the link and reconnecting recovers within 5 seconds without crashing.

---

## PHASE 2: Pixhawk and Pi parameter profile and bring-up tooling

Create `tools/apply_params.py` and `params/skycon_competition.parm` (a diffable file) plus `tools/verify_params.py` that reads parameters back from the Pixhawk and prints PASS or FAIL per item. Cover these groups (verify exact names and units against the ArduCopter docs for our firmware version, and tell me about any mismatch):

- **Companion link:** TELEM2 serial protocol set to MAVLink 2, baud raised from 57600 to a high rate (for example 921600) so 10 Hz control and telemetry never starve; stream rates for the telemetry groups we use. Include the Pi side: enabling the hardware UART, disabling the serial console, and a udev or systemd setup so the port name is stable.
- **Navigation and speed:** waypoint speed and acceleration limits suited to camera decoding (slow enough to avoid motion blur; start at about 1.5 to 2 m/s), and a conservative climb and descent speed.
- **Geofence:** altitude and circular or polygon fence derived from the arena config with a safety margin inside the boundary; fence action chosen deliberately (document why).
- **Failsafes:** radio failsafe, GCS or companion failsafe (make sure our companion heartbeat actually satisfies it), battery failsafe thresholds, and EKF failsafe. Set RTL altitude and final altitude so RTL never breaches the geofence ceiling and lands softly.
- **Landing:** land speed and, if we implement it, precision-landing parameters (see Phase 7).
- **Arming checks:** keep ArduPilot's own pre-arm checks ENABLED. Our software reads and reports why arming was refused (STATUSTEXT) instead of bypassing it.
- **Indoor variant (arena\_mode: indoor\_flow):** a second parameter file for optical flow plus rangefinder with EKF3 sources set accordingly, and a note that AUTO missions with global coordinates will not apply.

Also create `docs/BENCH_BRINGUP.md`: a props-off checklist (power, UART link, heartbeat, parameters verified, compass and accelerometer calibration, RC mode switch mapping, geofence test, failsafe tests) and a first-flight checklist that goes from hover test, to simple waypoint test, to the full mission.

**Gate:** verify\_params prints all PASS on SITL; bring-up document reviewed by me.

---

## PHASE 3: The single mission supervisor (heart of the system)

Build `backend/supervisor.py` as the only owner of flight commands. It replaces or absorbs `fsm.py` and the flight-command parts of `companion_vision_node.py`. States and rules:

1. **PREP:** run on the Pi from boot. Check heartbeat, GPS or flow readiness, battery, camera, vision model files, disk space, config loaded, and show a green or red readiness panel. The vehicle stays DISARMED. Everything must finish well inside the 2-minute prep window; cache everything possible at boot.
2. **WAIT\_START:** armed only after the operator presses START (which maps to the Flight Marshal's signal). Start the mission clock at that moment.
3. **TAKEOFF:** GUIDED, arm (no force), takeoff to search altitude, with the barometer-drift-tolerant completion rule you already have. Abort if the pilot changes mode.
4. **SEARCH:** fly the coverage pattern (Phase 4) in AUTO using a locally uploaded and read-back-verified mission, so the autopilot keeps flying if the Pi hiccups. A watchdog on the Pi monitors vision results and the mission clock.
5. **CANDIDATE\_APPROACH:** on a confirmed box candidate, switch to GUIDED, hold, and approach using visual servoing (Phase 5), not GPS projection alone.
6. **DECODE:** hover above the box at decode altitude, stabilize, and decode the QR (Phase 5). If the decode fails, do NOT give up: run the recovery ladder (descend a step, small spiral, back up and re-center, re-sweep that area). Each rung has a time budget.
7. **REPORT:** push the two digits to the operator UI immediately, along with the evidence frame, and also send them to the GCS as a MAVLink STATUSTEXT as a second path. Hold position for a short, configurable time so the operator can confirm.
8. **RETURN\_LAND:** return to launch and land. If the landing zone is small, use the precision landing routine from Phase 7. Disarm after touchdown is detected.
9. **ABORT states:** MANUAL\_ABORT (pilot took over, stop commanding), SAFETY\_RTL (geofence, battery, link loss), HARD\_RTL (mission clock reached mission\_hard\_rtl\_s). The preemptive safety lane must be able to interrupt any state in under 200 ms.

Every state transition is logged with the reason. Provide a state diagram generated from the code (Mermaid) for the report.

**Gate:** in SITL, a scripted run goes PREP to LAND with a fake QR event; injecting each abort (pilot mode change, low battery, geofence breach, clock timeout) produces the correct state in every case.

---

## PHASE 4: Coverage search planner

Build `backend/coverage_planner.py`:

- Input: arena rectangle and heading, launch point, search altitude, camera FOV, and the physical QR size. Output: a lawnmower (boustrophedon) pattern with lane spacing computed from the camera footprint with 20 to 30 percent overlap. Compute the footprint from altitude and FOV, and also check that a QR of the configured size will have at least about 4 pixels per module at the chosen altitude; if not, lower the search altitude or tighten lane spacing and tell me.
- Keep a safety margin from the boundary and from the geofence. Make the pattern start from the assigned launch point (the arena changes per round) and optionally order lanes to cover the most likely region first.
- Estimate total time from speeds and turns; print a warning if the estimate exceeds the time budget (target: under 2.5 minutes for search plus approach plus decode, leaving slack inside the 5 minutes).
- Provide a web UI preview of the pattern on the map and a downloadable mission file.

**Gate:** unit tests for geometry (no waypoint outside the boundary, correct lane count, correct overlap); SITL flies the pattern and the log shows coverage percentage of the arena.

---

## PHASE 5: Vision pipeline, visual servoing, and QR decode

Rework the existing vision code into a fast, honest pipeline for a Raspberry Pi 4:

1. **Capture:** a dedicated capture thread with a bounded queue (drop oldest). Prefer a fixed, fast shutter and locked exposure and white balance through V4L2 or Picamera2 controls; document how to set focus for the decode distance.
2. **Box detector (cheap, every frame):** the ground segmentation plus contour and quadrilateral logic you already have, run on a downscaled frame. Output a ranked list of candidates. Treat it ONLY as a candidate generator, because the arena will have other box-like objects (obstacle course, puzzle stations, people).
3. **QR decoder (staged by cost):** run the cheap stage on every frame; run the heavier stages (CLAHE and sharpen, Otsu, perspective-warped contour crop) only on candidate regions or when a QR-like pattern is suspected. Use the full-resolution crop for the decode, not the downscaled frame. Use WeChat QR if available and fall back to OpenCV QRCodeDetector. Bundle model files locally.
4. **Payload parsing:** accept ANY decoded text. Extract exactly two digits from it using a tolerant parser (for example `48`, `4-8`, `CODE:48`). Log the raw payload always. If extraction is ambiguous, show the raw string to the operator and do not guess silently.
5. **Confirmation:** during the sweep, accept a decode after 2 consistent reads and immediately start the approach; during the stationary hover, require a majority vote over about one second of frames. QR error correction makes a false two-digit read very unlikely, so do not make confirmation so strict that a brief view is missed.
6. **Visual servoing:** once a candidate is confirmed, compute the pixel offset between the box or QR center and the image center, and command body-frame velocity setpoints in GUIDED with a P (or PD) controller, speed limits, and a deadband. Use GPS georeferencing only to get close initially, then switch to image-based centering. If the target is lost, hold, then run a small local spiral search.
7. **Performance budget:** measure and report frames per second and end-to-end latency per stage on the Pi. Target at least 10 fps for the candidate detector and at least 5 fps for decode attempts. If the budget is missed, reduce resolution, use ROI decoding, or cut stages, and show me the numbers. Add thermal monitoring and warn if the Pi throttles.
8. **Offline evaluation:** build `tools/vision_eval.py` that runs the pipeline over recorded videos or image sets and prints detection rate, decode rate, and false-positive rate. Include a synthetic generator that renders QR codes at different sizes, angles, blur, and brightness on grass, concrete and clutter backgrounds.

**Gate:** on the synthetic and recorded set, QR decode rate is at least 95 percent when the QR is at least the minimum pixel size, with zero wrong digits; measured fps is reported on the actual Pi.

---

## PHASE 6: Local-first GCS web app (the part that impresses people)

The Pi serves the web app and an API on its own Wi-Fi hotspot (use the 5 GHz band if the hardware supports it, so it does not compete with the 2.4 GHz RC link). Use WebSockets for telemetry and events and MJPEG or WebRTC for video. The app must keep working with zero internet. Build these screens:

- **Pre-flight readiness:** green or red checklist from PREP, with the reason for each red item, and a single START button that is locked until everything is green. Show the 2-minute prep countdown and the 5-minute mission clock with the hard-RTL marker.
- **Live mission view:** map with vehicle, the coverage path, the search progress as a coverage heat map, detected candidates, and the current state of the supervisor. Show the live video with overlays (candidate boxes, QR outline, confidence) and key telemetry (altitude, speed, battery, GPS, mode).
- **Digits panel:** large display of the two UAV digits with the evidence frame, the raw payload, and the decode timestamp. Four digit slots: two filled by the UAV, two typed by the ground operative; a swap-order toggle; a button that shows the combined code clearly for entering into the lock. This panel is also what you show the judges to satisfy the requirement to demonstrate decoding before unlocking.
- **Big red controls:** ABORT and RTL always visible and always usable, and a visible reminder that the RC transmitter is the real emergency control.
- **After-action report:** one click generates an HTML or PDF report of the run: timeline of states, plots of altitude and speed, trajectory on the map, evidence frames, parameter profile used, and pass or fail against each scoring item. This feeds the Technical Design Report.
- **Replay mode:** load any logged run and replay it with video, telemetry and state changes for the technical presentation.

Cloud sync: keep it as an optional background uploader with a local outbox, so a missing connection never blocks anything. Remove any cloud dependency from the flight path, including the verification gate that returns HTTP 409 (the Pi's local verification replaces it).

**Gate:** unplug the Pi's internet entirely, connect a phone to the Pi's hotspot, and run a full SITL mission from the browser; all screens work.

---

## PHASE 7: Landing, safety and endurance features

1. **Precision landing in the designated zone:** if the zone is small, add a landing target routine (visual marker detection at the landing zone or a gentle visual correction in the last few metres) so landing is within the zone, not only within GPS error. Make it optional by config.
2. **Safety monitors:** battery, geofence margin, link health, EKF health, Pi temperature, disk space, camera frame age. Each has a defined action (warn, hold, RTL, land).
3. **Mission clock manager:** hard RTL at the configured time, plus an estimate of remaining time needed to return, so the drone leaves early enough to land inside the 5 minutes.
4. **Camera or vision failure:** if the camera dies, fall back safely (RTL, with a clear message), never keep flying blind in the search pattern.
5. **Pilot discipline mode:** show a clear banner when the pilot's RC mode differs from what the software expects, so no one accidentally takes over.

**Gate:** each monitor can be triggered in SITL and produces its defined action; precision landing lands within the configured radius in at least 9 of 10 SITL runs.

---

## PHASE 8: Simulation, replay and test harness

- Set up ArduPilot SITL with a simple world (Gazebo or a lightweight alternative) that contains a box with a QR texture on top, random placement and rotation, clutter objects, and a camera feed. If a full 3D world is too heavy, build a 2D top-down simulated camera that renders the arena and moves the view with the simulated vehicle pose.
- Write `tools/run_campaign.py` that runs N randomized rounds and prints a table: success rate, time to find, time to decode, total time, failures with their cause.
- **Fault injection:** kill the cloud connection, kill the Wi-Fi, kill the camera mid-flight, stall the vision thread, restart the Pi software mid-mission (AUTO must keep flying), RC mode switch, low battery, GPS glitch, QR absent, wrong or damaged QR, two QR-like objects. Each must end in a defined safe state.
- Continuous integration: run unit tests and a short SITL campaign on every commit.

**Gate:** 50 randomized SITL rounds with at least 90 percent full success and zero unsafe outcomes; every fault ends in the documented safe state.

---

## PHASE 9: Hardware integration and field testing runbook

Generate `docs/FIELD_TEST_PLAN.md` with an ordered sequence, each step having a pass criterion:

1. Bench, props off: link, params, camera, QR decode on a printed code at several distances and angles, thermal soak for 10 minutes.
2. Tethered or very low hover test: stability, mode switch, RC override behavior.
3. Simple waypoint square, then the coverage pattern with the camera recording but no autonomy action.
4. Full mission with a mock arena (box with the real QR size and several orientations, clutter, a person walking), at least 10 timed runs from a cold boot inside the 2-minute prep window, with the internet switched off.
5. Dress rehearsal exactly as the competition will run, with a teammate acting as Flight Marshal and another as the ground operative.

Include a one-page **competition-day checklist** (batteries, spare props with guards, RC bound, SD card space, parameter verify, camera focus and exposure check, QR test, config values from the organizers, Wi-Fi channel, pilot briefed).

**Gate:** at least 8 of 10 timed rehearsal runs complete the UAV part within 2.5 minutes.

---

## PHASE 10: Design report and presentation evidence

Auto-generate, from the code and logs: the architecture diagram, the supervisor state diagram, the vision pipeline diagram, a latency and fps table, the parameter profile with rationale, a risk register (failure, cause, mitigation, test that proves it), the SITL campaign results, and plots from real flights. Map each artifact to the report sections that carry points (autonomy 15, computer vision 15, safety and risk 10, unique technology 10, architecture 20). Add a short list of what is unique: local-first Pi autonomy, read-back-verified missions, single-owner supervisor, honest georeferencing tiers, and the replay and after-action tooling.

---

## Final instructions for the agent

- Work through the phases in order. After each phase, print: what changed, how to run it, test results, the gate result, and the remaining risks.
- Ask me only about things that block progress, and batch your questions.
- Never claim something works on hardware unless a test on hardware proved it; say "verified in SITL only" when that is the case.
- If anything in this prompt conflicts with the official rulebook or later organizer announcements, follow the rulebook and tell me.
