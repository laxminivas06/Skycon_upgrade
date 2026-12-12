# SKYCON ADDC 2026 — Phase 0 Full Repository Audit & Refactor Plan

**Audit Scope:** Full read-only inspection of `backend/`, `frontend/`, `vision_brain/`, `drone_core.py`, `wsgi.py`, `requirements.txt`, `config/`, `scripts/`, and `systemd/`.  
**Purpose:** Establish a verified baseline before implementing Phases 1–10 of the SKYCON ADDC 2026 Autonomous Reconnaissance & Intelligence Recovery system.  
**Hardware Verification Note:** All findings below are **code-audited**; nothing in this audit claims hardware flight verification unless explicitly tested on physical hardware later.

---

## Executive Summary (Critical Architectural Findings)

1. **Four Disconnected Autonomy & Flight-Control Loops:**
   - **Loop A (Cloud Task 1 Executor):** `backend/main.py` + `cloud_db.py` → `cloud_sync.py` → `mavlink_multiplexer.py:execute_verified_mission()`.
   - **Loop B (Live Server Mission Engine):** `backend/mission_engine.py` (17-state FSM + ADDC 12-stage lifecycle, subscribed to `mavlink_mux` telemetry, firing `arm()`, `takeoff()`, `set_mode()`, `rtl()`, `emergency_rtl()`).
   - **Loop C (Edge Test FSM):** `backend/fsm.py` (`AutonomousEdgeMissionFSM` + `autopilot.py` + `vision.py`), test-only (`CONDITION_YAW 115`, legacy `DO_REPOSITION 192`, `LOITER`, `RTL`), assumes airborne, never checks RC pilot override.
   - **Loop D (Standalone Vision Nodes):** `backend/companion_vision_node.py` (Stage A passive / Stage B raw `BrakeController` `BRAKE 17` bypassing `mavlink_mux._tx_lock` on `/dev/ttyAMA0 @ 921600`, no 1 Hz companion heartbeat, HTTP POST to port `3000`) **and** `vision_brain/vision_brain.py` (separate PID `SET_POSITION_TARGET_LOCAL_NED` loop + `VisionEngine` + `SpiralPlanner` + `ObjectManager`).
2. **Air-Gapped Competition Blockers (Pi Runs Without Internet):**
   - `backend/server.py:176,178` unconditionally starts `network_manager` and `cloud_sync_service`. `network_manager.py:612-621` probes `8.8.8.8:53` every `3.0s`; when offline, it enters `RECONNECTING` and cycles Wi-Fi profiles via `nmcli`/`wpa_cli` (`L407-455`), risking disconnecting the local GCS hotspot!
   - **Critical Cross-Layer API Mismatch (`server.py` vs `frontend/src/services/mavlinkService.ts`):** `mavlinkService.ts` (`L922-1163`) polls `GET /api/mission/upload-status/<id>` and `GET /api/command/status/<cmd_id>` and calls `POST /api/command/rtl|land|disarm|set-mode` expecting queued `cmd_id` responses. Those endpoints **only exist in Flask `backend/main.py`**, NOT in FastAPI `backend/server.py` (which implements synchronous `/api/mission/upload` & `/api/mission/execute` and lacks `/api/mission/upload-status/<id>` and `/api/command/status/<id>`). Serving `frontend/dist` directly from the Pi without PythonAnywhere currently fails upload/execute status polling (`404`).
   - `frontend/src/services/apiClient.ts:96-106` calls `wakeUpBackend()` on module import, hitting `https://teamskycon.pythonanywhere.com/health`, and `VITE_API_BASE_URL` (`apiClient.ts:20`) mismatches `.env.example:7` (`VITE_CLOUD_API_BASE`).
   - `frontend/index.html:13-20` loads external Google Fonts, Material Symbols, `unpkg.com` Leaflet CSS, and `cdnjs.cloudflare.com` Leaflet Draw CSS; `MapPanel.tsx` / `TacticalLeafletMap.tsx` depend exclusively on internet tile servers (OSM/Esri/CartoDB/OpenTopoMap) and Nominatim geocoding.
3. **Safety & Rulebook Risks:**
   - **Bench Force-Arm Bug (`backend/main.py:235`):** When `not settings.ALLOW_PHYSICAL_ARMING and not force`, `drone_arm()` calls `mavlink_mux.arm_motors_verified(True, force=True)` — **force-arming** (`21196`) instead of refusing arm!
   - Force-arm (`21196`) / pre-arm bypass UI & API flags also appear in `backend/server.py:363,374`, `backend/mavlink_multiplexer.py:2162`, `PreflightValidationModal.tsx`, `TelemetryPanel.tsx`, `UnifiedDroneCoreView.tsx`, and `missionEngine.ts`.
   - `backend/mavlink_multiplexer.py:2361-2371` (`send_orbit`) still uses `MAV_CMD_DO_ORBIT` (`425`), and `backend/autopilot.py:165` still uses `MAV_CMD_DO_REPOSITION` (`192`).
   - Hardcoded conflicting defaults across the codebase: **3 cities** (`13.0827, 80.2707` Chennai; `12.9715987, 77.5945627` Bengaluru; `17.3850, 78.4867` Hyderabad), **3 baud/port combos** (`/dev/serial0 @ 57600`, `/dev/serial0 @ 115200`, `/dev/ttyAMA0 @ 921600`), **3 camera HFOVs** (`68.0°`, `70.0°`, `72.0°`), and **2 Earth radii** (`6371000.0` vs `6378137.0`).

---

## 1. Complete Module Map

### 1.1 Entrypoints & Top-Level Shims
| File | Key Symbols | Purpose | Status |
|---|---|---|---|
| `wsgi.py` | `application` | Imports `backend.main:app` for PythonAnywhere Flask WSGI | **Active (Cloud)** |
| `backend/server.py` | FastAPI `app`, `telemetry_broadcast_loop`, `raw_mavlink_broadcast_loop` | Primary RPi 4 Uvicorn server (port `8443`, WS `/ws`, systemd target) | **Active (Pi)** |
| `backend/main.py` | Flask `app`, 15 route groups | Cloud relay WSGI server (`cloud_db`), plus local fallback routes | **Active (Cloud)** |
| `drone_core.py` | `AutonomousEdgeMissionFSM`, `EdgeMissionConfig` | Top-level re-export shim for `backend/fsm.py` | **Secondary / Test-only** |
| `vision_brain/vision_brain.py` | `VisionBrainNode` | Standalone ADDC loop (`VisionEngine`, `ObjectManager`, `SpiralPlanner`, direct PID `SET_POSITION_TARGET_LOCAL_NED`) | **Standalone / Legacy** |
| `scripts/skycon-pi.service`, `systemd/skycon.service` | `ExecStart` | Launches `uvicorn backend.server:app --host 0.0.0.0 --port 8443` | **Active (Pi Deploy)** |
| `scripts/verify_pi_uart.py`, `scripts/load_params_to_pixhawk.py`, `scripts/diagnostic_engine.py` | Preflight & param tools | Bench UART verification, `.param` uploader, CLI diagnostics | **Active Utility** |

### 1.2 Backend Modules (`backend/*.py`)
| Module | Key Symbols | Status & Callers | Notes |
|---|---|---|---|
| `backend/__init__.py` | `sys.modules` aliases (`backend.intelligence`, `backend.storage`, `backend.communication`, `backend.reconnaissance`, `backend.app`, `backend.drone`) | **Active Init** | Eagerly imports 32 modules + `main` & `server`, instantiating singletons on import |
| `backend/mavlink_multiplexer.py` | `MavlinkMultiplexer`, `mavlink_mux` | **Active (Primary)** | Official `pymavlink` v2 single-reader `_rx_loop`, `_tx_lock`, EEPROM upload/readback, `execute_verified_mission`, mock sim |
| `backend/mission_engine.py` | `MissionEngine`, `mission_engine` | **Active (Primary)** | 17-state FSM, ADDC 12-stage lifecycle, geofence watchdog (`_on_telemetry_update`), inline `spatial_grid` |
| `backend/cloud_db.py` | `CloudRelayDB`, `cloud_db` | **Active (Cloud WSGI)** | SQLite WAL (`data/skycon_cloud.db`) atomic queue for `main.py` |
| `backend/cloud_sync.py` | `CloudSyncService`, `cloud_sync_service` | **Active (`server.py:178`)** | 4 Hz outbound HTTP sync + preemptive safety lane + mission worker |
| `backend/route_validator.py` | `RouteValidator`, `route_validator`, `normalize_mission` | **Active (Primary)** | Plan validation, polygon checks, ArduPilot mission table normalization |
| `backend/coverage_planner.py` | `CoveragePlanner` | **Active (`main.py`/`server.py`)** | Boustrophedon/spiral coverage path generator |
| `backend/coverage_tracker.py` | `CoverageTracker`, `coverage_tracker` | **Active (`server.py:137`)** | 2.0m × 2.0m offline optical footprint matrix |
| `backend/qr_detector.py` | `WeChatQRDetector`, `QRCandidateTracker`, `validate_strict_two_digit`, `qr_detector_service` | **Active (Primary)** | 4-stage `WeChatQRCode` + `QRCodeDetector` fallback, `cornerSubPix`, `^\d{2}$` |
| `backend/stream_capture.py` | `SmartphoneStreamPipeline`, `smartphone_stream`, `evaluate_frame_quality` | **Active (Primary)** | HTTP/RTSP/V4L2/Push/Synthetic capture, 1-slot buffer, stall watchdog |
| `backend/georeferencing.py` | `Georeferencer`, `georeferencer_service`, `GeorefHonestyLevel` | **Active (`main.py`, `companion_vision_node.py`)** | 3D attitude-compensated ray-ground intersection + WGS-84 curvature |
| `backend/heatmap_engine.py` | `HeatmapEngine`, `heatmap_engine` | **Partially Active / API-Drifted** | Used in `main.py`; `companion_vision_node` & `observation_manager` call missing methods on it |
| `backend/target_manager.py` | `TargetManager`, `TargetRecord` | **Dead at Runtime** | Instantiated inside `HeatmapEngine.target_manager` (`L62`), never called |
| `backend/coordinate_package.py` | `CoordinatePackageManager`, `coordinate_package_manager` | **Active (`main.py`/`server.py`)** | SHA-256 coordinate package signing + `coordinate_validator` |
| `backend/coordinate_validator.py` | `CoordinateValidator`, `coordinate_validator` | **Active (`coordinate_package.py`)** | 10-point single-target safety validator |
| `backend/network_manager.py` | `NetworkManager`, `network_manager` | **Active (`server.py:176`)** | Multi-hotspot failover (`nmcli`/`wpa_cli`); **air-gapped blocker (`8.8.8.8:53` probe)** |
| `backend/hardware_verification.py` | `hardware_verification_service` | **Active (`main.py`/`server.py`)** | RPi thermals/throttling, Pixhawk, RC, camera, network audit |
| `backend/system_health.py` | `system_health_service` | **Active (`main.py` only)** | `server.py` re-implements `/api/system/health` inline |
| `backend/telemetry_sync.py` | `TelemetrySyncBuffer`, `TimeSynchronizationService`, `telemetry_sync` | **Secondary (`main.py`, `companion_vision_node.py`)** | SLERP telemetry buffer; unused by `server.py` |
| `backend/simple_json_store.py` | `SimpleJsonStore`, `json_store` | **Active (Primary Local Store)** | Atomic `.tmp` + `os.replace` JSON store with `.bak` healing |
| `backend/settings.py` | `Settings`, `settings` | **Active (Runtime Config)** | `.env` loader (`PORT=8443`, `ALLOW_PHYSICAL_ARMING=False`, `MAVLINK_PORT=/dev/serial0`) |
| `backend/auth_service.py` | `AuthService`, `auth_service` | **Active (`main.py` only)** | PBKDF2-SHA256 tokens; not enforced (`REQUIRE_AUTH=False`) |
| `backend/logging_config.py` | `setup_logging` | **Active (`main.py:61` only)** | `server.py` uses `logging.basicConfig()` |
| `backend/fsm.py` | `AutonomousEdgeMissionFSM`, `MissionState` | **Test-Only / Secondary** | 8-state edge FSM; not wired to `main.py` or `server.py` |
| `backend/companion_vision_node.py` | `CompanionVisionNode` | **Standalone CLI / Test-Only** | Stage A/B node; not called by `main.py` or `server.py` |
| `backend/autopilot.py` | `AutopilotInterface`, `MockAutopilot`, `MavlinkAutopilot` | **Secondary (`fsm.py`, `drone_core.py`)** | Wraps `mavlink_mux`; uses legacy `DO_REPOSITION` (192) |
| `backend/brake_controller.py` | `BrakeController` | **Secondary (`companion_vision_node.py`)** | Raw `BRAKE` (17) / zero-vel NED / RTL bypassing `mavlink_mux._tx_lock` |
| `backend/vision.py` | `OnboardVisionEngine` | **Secondary (`fsm.py` only)** | Thread-queue box + 3-pass `QRCodeDetector`; duplicated by `qr_detector.py` |
| `backend/v4l2_capture.py` | `V4L2CapturePipeline`, `V4L2Config`, `CapturedFrame` | **Companion-Only / Duplicated** | Linux V4L2 shutter clamp (`exposure_absolute=19`); `stream_capture.py` monkey-patches `CapturedFrame` |
| `backend/localization.py` | `PinholeTargetResolver` | **Secondary (`fsm.py`, `vision_brain.py`)** | Superseded by 3D `georeferencing.py` |
| `backend/persistence.py` | `LocalPersistenceManager` | **Secondary (`fsm.py`, `companion_vision_node.py`)** | SQLite `mission_telemetry.db` + `decoded_payloads.json` |
| `backend/config.py` & `backend/drone_config.py` | `CameraIntrinsics`, `EdgeMissionConfig` | **Secondary / Exact Duplicates** | Byte-for-byte identical 70-line files (`SHA256: 717F9E...EC01E`) |
| `backend/vision_engine.py` | `VisionEngine`, `PinholeProjector` | **Dead in `backend/`** | Used only by `vision_brain/vision_brain.py` |
| `backend/object_manager.py` | `ObjectInspectionManager` | **Dead in `backend/`** | Used only by `vision_brain/vision_brain.py` (with signature bug at `vision_brain.py:509`) |
| `backend/spiral_planner.py` | `SpiralSearchPlanner` / `SpiralPlanner` | **Dead in `backend/`** | Used only by `vision_brain/vision_brain.py` |
| `backend/diagnostic_engine.py` | `S500DiagnosticEngine` | **Secondary / Duplicated CLI** | Near-duplicate of `scripts/diagnostic_engine.py`; references deleted `server.js` |
| `backend/geo_math.py` | `haversine_distance_m`, `point_in_polygon_test` | **Dead / Duplicated** | Imported only in `__init__.py`; copied inline into `mission_engine.py:85-118` |
| `backend/observation_manager.py` | `ObservationManager`, `ReconStage` | **Dead / Broken** | Calls nonexistent methods on `HeatmapEngine` & `CoverageTracker` |
| `backend/mission_repository.py` | `MissionRepository` | **Dead** | `data/missions.db`; imported only in `__init__.py` |
| `backend/intelligence_repository.py` | `IntelligenceRepository` | **Dead** | `data/spatial_intel.db`; imported only in `__init__.py` |
| `backend/communication_monitor.py` | `CommunicationMonitor` | **Dead** | Imported only in `__init__.py` |
| `backend/acknowledgement_manager.py` | `AcknowledgementManager` | **Dead** | Imported only in `__init__.py` & dead `packet_manager.py` |
| `backend/packet_manager.py` | `PacketManager` | **Dead** | Imported only in `__init__.py` |
| `backend/packet_protocol.py` | `SkyconPacket` | **Dead** | Custom `"SK"` CRC-16 protocol; unused |
| `backend/synchronization_service.py` | `SynchronizationService` | **Dead** | Imported only in `__init__.py` |

### 1.3 Frontend Modules (`frontend/src/`)
- **Mounted Entry (`src/main.tsx` → `src/App.tsx`):**
  - `GROUND_STATION` (`App.tsx:166-179`): `GlobalErrorHUD`, `QrAlertHUD`, `DashboardPage` → `Header`, `TelemetryPanel`, `MapPanel` (`TacticalLeafletMap`, `GeofenceControlModal`), `FlightParams`, `ManualMissionControlCard`, `WaypointManager`, `AutonomousMissionControlCard`, plus modals (`PreflightValidationModal`, `AutonomousMissionConfigModal` → `MissionMapDrawer`/`LoiterTestPanel`/`CircleTestPanel`, `MissionHistoryModal`, `SerialDiagnosticsModal`, `ComprehensiveDiagnosticDashboard`, `AIChatPanel`, `UnifiedCameraIntelligenceModal`).
  - `DRONE` (`App.tsx:233-248`): `UnifiedDroneCoreView` (uses `targetDetectionEngine`, `reconDetectionService`, `qrDecoderService`, `geofenceService`).
  - `RUNNER` (`App.tsx:182-225`): `RunnerDashboard` → `AckProtocolCard`.
  - `ERROR_MONITOR` (`App.tsx:228-230`): `ErrorMonitorPanel`.
  - `TESTBENCH` (hidden, no login card in `LoginScreen.tsx`): `MultiRoleSimBench` → legacy `GroundStationDashboard`, `DroneDashboard`, `RunnerDashboard`.
- **Half-Dead (Imported but Never Rendered in Active JSX):**
  - `App.tsx:12,14-16`: `GroundStationDashboard`, `DroneDashboard`, `PhoneDroneDashboard`, `PhoneCameraNode`.
  - `DashboardPage.tsx:36,42-43,52`: `FlightOperationsCard`, `QrVisionTelemetryCard` (contains fake hardcoded `fps: 29.8`, `conf: 99`), `GeofencePanel`, `SimpleConnectionIndicators`.
- **Completely Orphaned (Zero Static Import Path from `main.tsx`):**
  - `features/dashboard/` (9 files): `CameraFeed.tsx`, `FlightLogsDeck.tsx`, `instruments/InstrumentColumn.tsx`, `MissionPatterns.tsx`, `MissionStatus.tsx`, `ReconDetectionPanel.tsx`, `Sidebar.tsx`, `StatRow.tsx`, `TelemetryLog.tsx`.
  - `components/` (24 files): `ModeSelector.tsx`, `Manual/ManualControlDashboard.tsx`, `Mission/LawnmowerGridUploader.tsx`, `common/BatteryMonitorCard.tsx`, `common/ModeSelectorBar.tsx`, `Drone/{CameraVisionHUD,PixhawkMonitor,QRResultCard}.tsx`, and 16 files in `components/GroundStation/*` (including `GoogleMapGroundStation.tsx` which uses Leaflet, `TacticalMap.tsx`, `CollapsibleEventLog.tsx`, etc.).
  - `services/` & `ui/`: `customRouteService.ts`, `lawnmowerGridService.ts`, `spiralPlanner.ts`, `types/transport.ts`, `ui/IconButton.tsx`, `ui/StatTile.tsx`.
  - *Side-effect hazard:* `DashboardPage.tsx:32,389` imports `phoneDroneMissionService.ts` solely to call `.reset()`, which instantiates its singleton and starts a 10 Hz containment interval + telemetry listener in the background.

---

## 2. Every Place That Sends a MAVLink Command

| File | Symbol / Method | Line(s) | MAVLink Command / Message Sent |
|---|---|---|---|
| `backend/mavlink_multiplexer.py` | `_connection_manager_loop`, `send_heartbeat` | `497, 546, 981-988` | `HEARTBEAT` (`MAV_TYPE_GCS`, `MAV_STATE_ACTIVE`) |
| `backend/mavlink_multiplexer.py` | `send_packet` | `962` | Raw `master.write(packet)` |
| `backend/mavlink_multiplexer.py` | `_request_telemetry_streams` | `1007-1033` | `MAV_CMD_SET_MESSAGE_INTERVAL` (`511`) + `request_data_stream_send` |
| `backend/mavlink_multiplexer.py` | `execute_command_and_wait_ack` | `1070-1083` | `COMMAND_LONG` |
| `backend/mavlink_multiplexer.py` | `set_parameter` | `1117-1124` | `PARAM_SET` |
| `backend/mavlink_multiplexer.py` | `upload_mission_verified`, `_readback_*` | `1464-1721` | `MISSION_CLEAR_ALL`, `MISSION_COUNT`, `MISSION_ITEM_INT`, `MISSION_ACK`, `MISSION_REQUEST_LIST`, `MISSION_REQUEST_INT` |
| `backend/mavlink_multiplexer.py` | `execute_verified_mission` | `1851-1959` | `MAV_CMD_COMPONENT_ARM_DISARM` (`400`, no force), `MAV_CMD_NAV_TAKEOFF` (`22`), `400` disarm on reject, `MISSION_SET_CURRENT` (`first_wp_seq`) |
| `backend/mavlink_multiplexer.py` | `set_current_mission_item`, `clear_mission`, `start_mission` | `2017, 2421, 2435-2439` | `MISSION_SET_CURRENT`, `MISSION_CLEAR_ALL`, `MAV_CMD_MISSION_START` (`300`) |
| `backend/mavlink_multiplexer.py` | `arm`/`arm_motors_verified` | `2113-2187` | `COMMAND_LONG` `400` (`p2=21196.0` if `force and not arm_state`) |
| `backend/mavlink_multiplexer.py` | `takeoff`/`takeoff_verified` | `2189-2253` | `COMMAND_LONG` `22` (`MAV_CMD_NAV_TAKEOFF`) |
| `backend/mavlink_multiplexer.py` | `reposition` | `2325-2343` | `SET_POSITION_TARGET_GLOBAL_INT` (`86`, `frame=6`, `type_mask=0x0DF8`) |
| `backend/mavlink_multiplexer.py` | `send_orbit` | `2361-2371` | `COMMAND_LONG` `425` (`MAV_CMD_DO_ORBIT`) |
| `backend/mavlink_multiplexer.py` | `change_altitude`, `set_yaw` | `2381, 2395-2402` | `MAV_CMD_DO_CHANGE_ALTITUDE` (`186`), `MAV_CMD_CONDITION_YAW` (`115`) |
| `backend/mavlink_multiplexer.py` | `set_mode` / `set_mode_verified` | `2072` | `COMMAND_LONG` `MAV_CMD_DO_SET_MODE` (`176`) |
| `backend/brake_controller.py` | `trigger_instant_brake`, `trigger_zero_velocity_hold`, `trigger_rtl` | `115-130, 165-185, 198-202` | **Direct pymavlink (bypasses `mavlink_mux._tx_lock`):** `SET_MODE` (`11`), `DO_SET_MODE` (`176`), `SET_POSITION_TARGET_LOCAL_NED` (`84`, `frame=8`) |
| `backend/companion_vision_node.py` | `_request_message_interval` | `232-247` | **Direct pymavlink:** `MAV_CMD_SET_MESSAGE_INTERVAL` (`511`) |
| `backend/autopilot.py` | `MavlinkAutopilot` (`command_yaw`, `fly_to_position`, `command_rtl`) | `141, 165, 171` | Via `mux`: `115` (`CONDITION_YAW`), **`192` (`DO_REPOSITION`)**, `rtl_verified()` |
| `backend/diagnostic_engine.py` | `S500DiagnosticEngine` | `229, 303` | `request_data_stream_send`, `param_request_read_send` |
| `vision_brain/vision_brain.py` | `set_mode`, `send_velocity_body`, `send_reposition_global` | `312, 334, 357` | **Direct pymavlink:** `set_mode_send`, `SET_POSITION_TARGET_LOCAL_NED`, `SET_POSITION_TARGET_GLOBAL_INT` |
| `backend/main.py` | REST handlers (`drone_*`, `flask_*`, `missions_*`, `mavlink_set_parameter`) | `223-719, 916, 1434-1463, 1631, 1745` | Dispatches to `cloud_db` (when disconnected) or `mavlink_mux` / `mission_engine` (note `L235` bench force-arm!) |
| `backend/server.py` | WS `/ws`, REST `/api/command/*`, `/api/mission/*`, `abort_mission`, `confirm_package_retrieval` | `210-231, 363-510, 602, 768, 784, 817, 827` | Dispatches directly to `mavlink_mux` / `mission_engine`; WS `L210` sends raw bytes |
| `backend/cloud_sync.py` | `_execute_safety_command`, `_execute_mission_command` | `364-545` | Executes claimed cloud commands via `mavlink_mux` |
| `backend/mission_engine.py` | `start_mission`, `trigger_emergency_rtl`, `upload_mission_to_pixhawk`, `handle_qr_detected`, `confirm_package_retrieval`, `_on_telemetry_update` | `456-476, 613, 655, 760, 789, 801` | Calls `mavlink_mux.arm()`, `takeoff()`, `upload_mission()`, `rtl()`, `emergency_rtl()` |

---

## 3. Every Place That Changes or Requests Flight Mode

### Backend Mode-Change Sites
- `backend/mavlink_multiplexer.py`: `set_mode`/`set_mode_verified` (`L2029-2111`, `MAV_CMD_DO_SET_MODE` 176), `execute_verified_mission` (`L1781, 1792, 1843, 1987` → `GUIDED`/`AUTO`), `takeoff_verified` (`L2208` → `GUIDED`), `land*`/`command_land` (`L2255-2296` → `LAND`), `rtl*`/`emergency_rtl*`/`command_rtl` (`L2255-2296` → `RTL`), `command_brake` (`L2302` → `BRAKE`), `reposition` (`L2314` → `GUIDED`), `send_orbit` (`L2358` → `GUIDED`), `start_mission` (`L2432, 2437` → `GUIDED`/`AUTO`).
- `backend/mission_engine.py`: `start_mission` (`L457` → `GUIDED`), `trigger_emergency_rtl` (`L476` → `RTL`), `handle_qr_detected` (`L655` → `RTL`), `confirm_package_retrieval` (`L760` → `RTL`), `_on_telemetry_update` (`L789, 801` → `RTL`).
- `backend/main.py`: `drone_mode` (`L282-322`, default `GUIDED`), `drone_land` (`L348-376`), `drone_rtl` (`L381-409`), `drone_emergency_rtl` (`L414-450`), `legacy_generic_command` (`L716-718`), `missions_start` (`L1440` → `GUIDED`), `missions_pause` (`L1449, 1451` → `LOITER`), `missions_abort` (`L1460-1463` → `RTL`).
- `backend/server.py`: `websocket_endpoint` (`L225, 229, 231` → `LOITER`/`RTL`), `command_mode` (`L384-391`, sets `local_mission_abort_event` for `RTL/LAND/LOITER/BRAKE/STABILIZE/ALT_HOLD`), `command_land` (`L407`), `command_rtl` (`L416`), `command_emergency_rtl` (`L425`), `generic_command` (`L508-510`), `abort_mission` (`L827`).
- `backend/cloud_sync.py`: `L364` (`RTL`), `L370` (`LAND`), `L385-386` (`SET_MODE`, default `LOITER`), `L392` (`BRAKE`), `L468/508/514/523/545` (`GUIDED`/`AUTO`).
- `backend/autopilot.py`: `MockAutopilot.command_rtl` (`L103`), `MavlinkAutopilot.hold_position` (`L152` → `LOITER`), `command_rtl` (`L171` → `RTL`).
- `backend/brake_controller.py`: `trigger_instant_brake` (`L115-130` → `BRAKE 17`), `trigger_zero_velocity_hold` (`L165-169` → `GUIDED 4`), `trigger_rtl` (`L198-202` → `RTL 6`).
- `backend/fsm.py`: `hold_position` (`L241, 319, 331` → `LOITER`), `_handle_successful_decode`/`_trigger_failsafe_rtl` (`L390, 396` → `RTL`).
- `vision_brain/vision_brain.py`: `set_mode` (`L298-318`), called at `L488, 493, 518, 541, 579, 639, 658` (`GUIDED`, `AUTO`, `RTL`).

### Frontend Mode-Change & Flight-Command Call Sites
- `frontend/src/services/mavlinkService.ts`: All REST calls go through `requestJson`: `/api/mission/upload` (`L922`), `/api/mission/execute` (`L1036`), `/api/command/rtl` (`L1120`), `/api/command/land` (`L1128`), `/api/command/disarm` (`L1136`), `/api/command/set-mode` (`L1144`), `/api/mission/clear` (`L1157`), `/api/command/arm` (`L1369`), `/api/command/takeoff` (`L1385`), `/api/command/altitude` (`L1399`), `/api/command/reposition` (`L1412`), `/api/mission/set-current` (`L1436`), `/api/mission/start-px` (`L1444`), `/api/command/yaw` (`L1464`).
- Active UI callers: `DashboardPage.tsx` (`L429-674, 837-846, 971, 1178, 1248-1362`), `TelemetryPanel.tsx` (`L82, 117`), `MapPanel.tsx` (`L1634, 1648`), `ManualMissionControlCard.tsx` (`L742, 759`), `AutonomousMissionControlCard.tsx` (`L507-623`), `FlightParams.tsx` (`L151`), `WaypointManager.tsx` (`L184`), `FlightModeSelector.tsx` (`L212`), `UnifiedDroneCoreView.tsx` (`L441, 451`), `AutonomousMissionConfigModal.tsx` (`L238, 259`).
- Active Service callers: `groundStationMissionService.ts`, `missionEngine.ts` (legacy `AUTO`/`LOITER`/`RTL`/`ARM`/`TAKEOFF`), `geofenceService.ts` (`L693-699`), `circleTestService.ts`, `loiterTestService.ts` (imperative `GUIDED` → `ARM` → `TAKEOFF` → `LOITER` → `LAND` → `DISARM`), `reconDetectionService.ts` (`L488, 495, 596`).

---

## 4. Every Cloud & External-Internet Dependency (Air-Gap Blockers)

1. **`backend/network_manager.py` (Started in `server.py:176`):**
   - `L75-76, 612-621`: TCP socket probe to `8.8.8.8:53` (`timeout=1.2s`) every `3.0s`. Offline failure puts network into `RECONNECTING` and triggers `_trigger_multi_hotspot_failover()` (`L407-455`) cycling `nmcli`/`wpa_cli` profiles.
   - `L596-597`: UDP `connect(("8.8.8.8", 80))` to determine local IP.
2. **`backend/cloud_sync.py` (Started in `server.py:178`):**
   - Hardcodes `https://teamskycon.pythonanywhere.com` (`L64, 111`), API key `"saeindia_cloud_key_2026"` (`L70`). Posts 4 Hz telemetry (`/api/sync/telemetry`) and spools up to 500 records when offline.
3. **`backend/main.py` HTTP `503` / `409` Cloud Relay Gate:**
   - `L581-655` `/api/mission/execute` returns **HTTP 503** if `cloud_db` telemetry is missing or stale (`> 5.0s`) and **HTTP 409** if `cloud_db` upload is not `VERIFIED`.
4. **`backend/server.py` Missing Cloud-Contract Endpoints (Local Pi GCS Breakage):**
   - `server.py` lacks `GET /api/mission/upload-status/<id>` and `GET /api/command/status/<id>`, and its `/api/sync/telemetry` & `/api/sync/events` (`L1035-1059`) are `json_store` stubs. Meanwhile `frontend/src/services/mavlinkService.ts` polls those missing endpoints (`404` when served locally from Pi).
5. **`backend/hardware_verification.py:376`:** Probes `("8.8.8.8", 53)` (`timeout=1.0s`) and marks network `WARNING` if offline.
6. **`backend/companion_vision_node.py:100, 520-536`:** Async HTTP POST to `"http://localhost:3000/api/recon/detections"` (wrong port; server runs on `8443`).
7. **`frontend/src/services/apiClient.ts`:**
   - `L13, 36-93`: Hardcodes `https://teamskycon.pythonanywhere.com` fallback on `502`/`504`/non-JSON `503`.
   - `L20`: Reads `VITE_API_BASE_URL` while `.env.example:7` & `vite-env.d.ts:6` define `VITE_CLOUD_API_BASE`.
   - `L96-106`: `wakeUpBackend()` fires `fetch('https://teamskycon.pythonanywhere.com/health')` unconditionally at module load.
8. **`frontend/index.html:13-20`:** External `<link>` tags to `fonts.googleapis.com`, `fonts.gstatic.com`, `unpkg.com/leaflet@1.9.4`, `cdnjs.cloudflare.com/ajax/libs/leaflet.draw/1.0.4`.
9. **Frontend Maps & WebRTC:**
   - `MapPanel.tsx:51-57, 1239`, `TacticalLeafletMap.tsx:82-86`, `GoogleMapGroundStation.tsx:258, 317-338, 799`: Online tiles (OSM, Esri, OpenTopoMap, CartoDB) + Nominatim geocoding (`nominatim.openstreetmap.org`) with zero offline tile/grid fallback.
   - `RunnerDashboard.tsx:558`: `https://www.google.com/maps/dir/...` link.
   - `droneCameraStreamService.ts:346-349, 585-588`: `stun:stun.l.google.com:19302` / `stun1.l.google.com:19302`.

---

## 5. Hardcoded Thresholds & Conflicting Defaults

| Category | Parameter / Value | Conflicting Locations |
|---|---|---|
| **Serial Port & Baud** | `/dev/serial0 @ 115200` vs `/dev/serial0 @ 57600` vs `/dev/ttyAMA0 @ 921600` | `settings.py:41-42`, `mavlink_multiplexer.py:155-156`, `scripts/skycon-pi.service:15-16`, `simple_json_store.py:111-112`, `companion_vision_node.py:98-99`, `vision_brain.py:139-140` |
| **Fallback GPS Coords** | **Chennai** (`13.0827, 80.2707`) vs **Bengaluru** (`12.9715987, 77.5945627`) vs **Hyderabad** (`17.3850, 78.4867`) | Backend uses Chennai (8+ files) & Bengaluru (`autopilot.py`); Frontend uses Hyderabad (`useDashboardTelemetry`, `MapPanel`, `ManualMissionControlCard`, `visionService`), Bengaluru (`missionEngine`, `geofenceService`, `searchEngine`), Chennai (`TacticalLeafletMap`, `AutonomousMissionControlCard`) |
| **Camera Intrinsics** | `1280×720`, HFOV `68.0°`, VFOV `54.0°` vs `70.0°×52.0°` vs `72.0°×54.0°` | Backend (`config.py`, `georeferencing.py`, `coverage_planner.py`, `heatmap_engine.py`: `68/54`); Frontend (`BaseSearchAlgorithm.ts`: `70/52`, `targetDetectionEngine.ts`: `72/54`) |
| **Earth Radius** | `6378137.0` m vs `6371000.0` m | `route_validator.py`, `georeferencing.py`, `coverage_planner.py`, `localization.py` (`6378137`) vs `mission_engine.py`, `geo_math.py`, `target_manager.py`, `object_manager.py` (`6371000`) |
| **QR Regex** | Strict `^\d{2}$` vs loose `\b(\d{2})\b` vs fallback `"42"` / `"27"` | `qr_detector.py:94` / `settings.py:64` (`^\d{2}$`) vs `vision_engine.py:170,504` (`\b(\d{2})\b` + `"42"`), `qrDecoderService.ts:54` (`(?:^|\D)(\d{2})(?:\D|$)`), `visionService.ts:49` (`"27"`), `phoneDroneMissionService.ts:728` (`"42"`) |
| **Mission Timer** | `300s` vs `240s` vs `600s` | `mission_engine.py:130` (`300s`), `settings.py:60` (`300s`), `object_manager.py:71` (`300s`, RTL reserve `<60s`), `missionEngine.ts:108-157` (rewrites `300`/`180` to `240s`), `DashboardPage.tsx:558` (`600s`) |
| **Altitudes & Speeds** | Takeoff/Search `5m` / `7m` / `10m` / `12m`; Decode `2.0–3.5m`; Max `25.0m`; Min `2.0m` / `5.0m` | `config.py` (`10/5/3.5`), `route_validator.py` (`min=2.0, max=25.0`), `coordinate_validator.py` (`min=5.0, max=25.0`), `mission_engine.py` (`10m` / `12m` / `25m`), `S500_ESSENTIAL_UNIVERSAL.param` (`RTL_ALT=500`, `WPNAV_SPEED=400`), `S500_AUTONOMOUS_PIXHAWK_TUNING.param` (`RTL_ALT=1500`, `WPNAV_SPEED=400`) |
| **Battery & GPS Gates** | `BATT_LOW_VOLT=10.5V` vs `14.0V` (`15.2V` sim) vs `20%`/`25%`; Sats `>=4` / `>=6` / `>=8` / `>=10` | `mavlink_multiplexer.py:1830,2450` (`>=10 sats`, `V>=14.0 or >=25%`), `PreflightValidationModal.tsx` (`>=4`/`>=6`, `<10.5V`), `S500_AUTONOMOUS_PIXHAWK_TUNING.param` (`10.5V`), `vision_brain.py:491` (`<10.5V`) |
| **Credentials / Keys** | Hardcoded secrets in source | `settings.py:32` (`saeindia_skycon_secret_2026`), `cloud_sync.py:70` (`saeindia_cloud_key_2026`), `auth_service.py:21-26`, `authService.ts:16-48` (`gcs2026`, `drone2026`, `runner2026`, etc.), `droneCameraStreamService.ts:48` |

---

## 6. Dead & Duplicated Code Summary

- **Backend Dead Modules (Safe to Archive/Remove after Phase 3):** `geo_math.py`, `observation_manager.py`, `mission_repository.py`, `intelligence_repository.py`, `communication_monitor.py`, `acknowledgement_manager.py`, `packet_manager.py`, `packet_protocol.py`, `synchronization_service.py`, plus `target_manager.py` (uncalled at runtime), `vision_engine.py` / `object_manager.py` / `spiral_planner.py` (only used by standalone `vision_brain/`), and `drone_config.py` (exact duplicate of `config.py`).
- **Backend Duplicated Subsystems:**
  - **4 vision/QR pipelines:** `qr_detector.py`, `vision.py`, `vision_engine.py`, `vision_brain.py`.
  - **2 capture pipelines:** `stream_capture.py` + `v4l2_capture.py` (plus attribute monkey-patching on `CapturedFrame`).
  - **3 georeferencers:** `georeferencing.py` (3D WGS-84), `localization.py` (2-axis gimbal), `vision_engine.py:PinholeProjector` (nadir).
  - **4 spatial/target registries:** `target_manager.py`, `object_manager.py`, `vision_engine.py`, `heatmap_engine.py` (+ `mission_engine.py:spatial_grid` & `coverage_tracker.py`).
  - **2 diagnostic engines:** `backend/diagnostic_engine.py` vs `scripts/diagnostic_engine.py`.
- **Frontend Dead / Duplicated Modules:**
  - **6 mission controllers:** `groundStationMissionService.ts`, `missionEngine.ts`, `circleTestService.ts`, `loiterTestService.ts`, `customRouteService.ts` (dead), `phoneDroneMissionService.ts` (UI dead, background timer active!), `autonomousEdgeDroneCoreService.ts` (hidden testbench only), plus 3 planners (`searchEngine/*`, `lawnmowerGridService.ts`, `spiralPlanner.ts`).
  - **5 vision services:** `qrDecoderService.ts`, `targetDetectionEngine.ts`, `reconDetectionService.ts`, `visionService.ts`, `boxDetectionService.ts`, plus `evidenceUploadService.ts`.
  - **33+ unreachable UI files** + **8 half-dead imported-but-unrendered components** in `App.tsx` and `DashboardPage.tsx`, plus no-op stub methods in `mavlinkService.ts:1322-1507` (`scanUsbDevices`, `switchToSimulationMode`, `commandOrbit`, `setPixhawkParameter`, etc.).

---

## 7. Deep Comparison: `backend/fsm.py` vs Stage A / Stage B in `backend/companion_vision_node.py`

*(Plus comparison notes with `vision_brain/vision_brain.py` and `backend/mission_engine.py`.)*

| Dimension | `AutonomousEdgeMissionFSM` (`backend/fsm.py`) | `CompanionVisionNode` (`backend/companion_vision_node.py`) |
|---|---|---|
| **Execution Model** | Async `await tick(frame)` (`L164-195`); states `STANDBY → TAKEOFF_ARRIVAL → SEARCHING → TARGET_DETECTED → APPROACHING → DECODING → RTL` (+ `ABORTED`). `start()` (`L142-151`) jumps straight to `SEARCHING` without commanding takeoff. | Synchronous blocking `run_main_loop()` (`L538-552`) calling `process_frame(frame_packet)` (`L366-523`). Does **not** run a navigation/search state machine; assumes external autopilot (e.g., `AUTO` mission). |
| **Stage A vs Stage B** | Does not have Stage A / Stage B; owns search yaw, approach, and decode transitions itself. | `self.recon_stage`: **`"STAGE_A"`** (when `auto_brake=False`) is **100% passive** (`L467-471`: logs QR + georeferences + HTTP POST, sends **zero MAVLink commands**). **`"STAGE_B"`** (or `auto_brake=True`) triggers `BrakeController.trigger_instant_brake()` (`L472-477`) on first non-deduped verified QR. |
| **MAVLink Commands Issued** | Via `AutopilotInterface` (`backend/autopilot.py` → `mavlink_mux`):<br>• `SEARCHING` (`L210`): `MAV_CMD_CONDITION_YAW` (`115`)<br>• `TARGET_DETECTED`/`APPROACHING`/`DECODING` (`L241, 319, 331`): `MAV_CMD_DO_SET_MODE` (`176`) → `LOITER (5)`<br>• `TARGET_DETECTED`/`APPROACHING` (`L261, 303`): **`MAV_CMD_DO_REPOSITION` (`192`)**<br>• Decode success / timeout / exception (`L390, 396, 195`): `MAV_CMD_DO_SET_MODE` (`176`) → `RTL (6)` | Direct `pymavlink` (bypasses `mavlink_mux._tx_lock`):<br>• Startup (`L224-247`): `MAV_CMD_SET_MESSAGE_INTERVAL` (`511`) for msg `30` (20 Hz) & `33` (10 Hz)<br>• Stage A (`L467-471`): **None**<br>• Stage B (`L472-477` → `brake_controller.py:115-130`): sends BOTH `SET_MODE` (`#11`) AND `DO_SET_MODE` (`#176`) ×5 retries for **`BRAKE (17)`**. *(Note: `trigger_zero_velocity_hold` & `trigger_rtl` in `brake_controller.py:155-206` are never called.)* |
| **Flight Modes Requested** | `LOITER (5)`, `RTL (6)` (implicit `GUIDED` expectation for `DO_REPOSITION`) | **None** in Stage A; **`BRAKE (17)`** in Stage B |
| **RC Override Handling** | **None** — continues ticking and commanding `DO_REPOSITION`/`CONDITION_YAW` even if pilot switches RC mode! | N/A in Stage A (passive); Stage B fires `BRAKE` once per 5s dedup window regardless of pilot RC switch. |
| **Telemetry & Camera** | Reads un-interpolated `autopilot.get_telemetry()`; caller must supply `frame`. | Owns `V4L2CapturePipeline`/`SmartphoneStreamPipeline`; interpolates `TelemetrySyncBuffer` (`L382`) at frame monotonic timestamp `t_frame`. |
| **Vision & Persistence** | `OnboardVisionEngine` (`vision.py`: 3-pass `QRCodeDetector`) + `PinholeTargetResolver` (`localization.py`); saves to `LocalPersistenceManager`. | `WeChatQRDetector` (`qr_detector.py:402`, bypassing `QRCandidateTracker`) + 3D `Georeferencer`; saves to `LocalPersistenceManager` + `http://localhost:3000/api/recon/detections` + broken `HeatmapEngine` calls (`L392, 444-462` caught silently). |
| **Comparison w/ `vision_brain.py`** | Separate standalone loop (`vision_brain/vision_brain.py`) using `VisionEngine` + `ObjectManager` + `SpiralPlanner` + direct `SET_POSITION_TARGET_LOCAL_NED` PID visual servoing (`L334`) + `GUIDED`/`AUTO`/`RTL` (`L298-318`), also bypassing `mavlink_mux`. | — |

**Conclusion:** Neither `fsm.py`, `companion_vision_node.py`, nor `vision_brain.py` can be left as competing command owners. **Phase 3 (`backend/supervisor.py`)** must become the **single owner** of all flight modes and setpoints (routing exclusively through `mavlink_mux`), absorbing `mission_engine.py`'s safety/lifecycle, `fsm.py`'s search/approach/decode transitions, and `companion_vision_node.py`'s `TelemetrySyncBuffer` + `V4L2`/`WeChatQRDetector` + 3D `Georeferencer` architecture.

---

## 8. Concrete Ordered Refactor Plan (Phases 1–10)

1. **Phase 1 — Foundation (`config/arena.yaml`, Blackbox Logger, Robust MAVLink + `--sim`, Monotonic Time):**
   - Create `config/arena.yaml` schema + loader (`backend/arena_config.py`) + CLI print/validate tool. Remove duplicate `drone_config.py` and unify conflicting hardcoded coordinates/FOVs/ports/bauds into `arena.yaml` + `settings.py`.
   - Build per-run blackbox logger (`backend/blackbox.py`): raw `.tlog`, 10 Hz `telemetry.csv`, `events.jsonl`, annotated frames/evidence, `1.0s` disk flush.
   - Harden `mavlink_multiplexer.py`: ensure 1 Hz companion heartbeat, message rate stats, auto-reconnect `<= 5s`, and `--sim` SITL mode (`udp:127.0.0.1:14550`). Wire `TelemetrySyncBuffer` directly to `mavlink_mux` RX callbacks.
2. **Phase 2 — Pixhawk & Pi Parameter Profile + Bring-Up Tooling:**
   - Create `params/skycon_competition.parm` + indoor flow variant, `tools/apply_params.py`, `tools/verify_params.py`, `docs/BENCH_BRINGUP.md`.
   - Fix Pi UART config (`TELEM2` MAVLink 2, agreed high baud e.g. `921600`, stream rates, udev/systemd), keep ArduPilot pre-arm checks enabled, and **remove bench force-arm bug in `backend/main.py:235`**.
3. **Phase 3 — Single Mission Supervisor (`backend/supervisor.py`):**
   - Implement `PREP → WAIT_START → TAKEOFF → SEARCH → CANDIDATE_APPROACH → DECODE → REPORT → RETURN_LAND` + `MANUAL_ABORT` / `SAFETY_RTL` / `HARD_RTL` (< 200 ms safety preemption).
   - Wire `server.py` and `mavlink_mux` so **only** `supervisor.py` issues flight modes/setpoints; disable competing loops (`fsm.py`, `companion_vision_node.py`, `vision_brain.py`) and strip `DO_ORBIT (425)` / `DO_REPOSITION (192)` / `force=True` (`21196`).
4. **Phase 4 — Coverage Search Planner (`backend/coverage_planner.py`):**
   - Upgrade lawnmower planner with camera footprint + 20–30% overlap, `>= 4 px/module` QR GSD check (auto-adjust alt/spacing with warning), boundary/geofence safety margin, time budget check (`< 2.5 min`), and UI map preview + downloadable `.waypoints` file.
5. **Phase 5 — Unified Vision, Visual Servoing & QR Pipeline:**
   - Merge `v4l2_capture.py` + `stream_capture.py` into one bounded drop-oldest capture thread with locked shutter/WB/exposure; consolidate on `qr_detector.py` (`WeChatQRCode` + fallback) + cheap candidate generator + full-res ROI decode + tolerant 2-digit parser + body-frame `GUIDED` PD visual servoing (`SET_POSITION_TARGET_LOCAL_NED`).
   - Add thermal throttling monitor + `tools/vision_eval.py` with synthetic clutter/blur/angle benchmark (`>= 95%` decode, `>= 10 fps` candidate / `>= 5 fps` decode).
6. **Phase 6 — Local-First GCS Web App & Offline Pi Hosting:**
   - Fix `network_manager.py` so air-gapped Pi hotspot mode **never** probes `8.8.8.8:53` or tears down `wlan0` AP.
   - Align `backend/server.py` local REST/WS endpoints with `frontend/` (removing PythonAnywhere HTTP `409` dependency from flight path; keeping `cloud_sync` as optional background mirror).
   - Self-host Leaflet/Draw CSS & fonts (zero CDN dependency in `frontend/index.html`), add offline local grid/cached tile fallback, fix `wakeUpBackend()` & `VITE_CLOUD_API_BASE`, archive dead frontend files, and build the competition screens (Prep checklist + 2m/5m timers, live map + coverage heatmap + video overlay, 4-digit combiner + swap toggle, big red `ABORT`/`RTL`, After-Action HTML/PDF report, Replay mode).
7. **Phase 7 — Landing, Safety & Endurance Monitors:**
   - Optional precision landing target alignment, battery/fence/link/EKF/Pi-temp/disk/camera-age monitors, dynamic return-time margin manager, camera-loss safe RTL, and RC mode mismatch banner.
8. **Phase 8 — SITL Simulation, Replay & Fault-Injection Campaign:**
   - SITL + lightweight top-down simulated camera world, `tools/run_campaign.py` (50 randomized rounds, `>= 90%` success, 0 unsafe outcomes), and fault-injection suite.
9. **Phase 9 — Hardware Integration & Field Test Plan:**
   - Author `docs/FIELD_TEST_PLAN.md` (props-off bench → low hover → waypoint square → offline mock arena 10 timed runs → dress rehearsal + 1-page competition checklist).
10. **Phase 10 — Technical Design Report Evidence:**
    - Auto-generate architecture/state/vision Mermaid diagrams, latency/fps tables, parameter rationale, risk register, SITL campaign stats, and flight plots mapped to ADDC 2026 scoring sections.

---

## 9. Batched Questions for User Before Phase 1

Please confirm the bracketed `[ARENA_W]` / organizer values and hardware details (if unknown yet, confirm whether I should put clearly marked `# CONFIRM WITH ORGANIZERS` defaults in `config/arena.yaml`):

1. **Arena & Rulebook Parameters (`config/arena.yaml`):**
   - `[ARENA_W]` and `[ARENA_L]` (recon area width & length in meters)?
   - `[MAX_ALT]` (maximum allowed altitude ceiling in meters)?
   - `[QR_SIZE]` (physical QR code side length in meters, e.g. `0.20` m or `0.30` m)?
   - `[LZ_R]` (finish/landing zone radius in meters)?
   - `arena_mode`: outdoor GPS (`outdoor_gps`) or indoor optical-flow (`indoor_flow`)?
2. **Hardware & Firmware Specs:**
   - **ArduCopter firmware version** on the Pixhawk 2.4.8 (e.g., `4.5.x` or `4.4.x`)?
   - **LiPo battery cell count** (`3S` or `4S`) and capacity (`mAh`) so Phase 2 voltage failsafes (`10.5V` vs `14.0V`) match hardware?
   - **Pi Camera hardware & `[FOV]`**: exact camera model (Pi Cam v2/v3, USB UVC webcam, or phone stream) and horizontal FOV (`68°` vs `72°`)?
   - **Pi–Pixhawk UART setup**: confirm `TELEM2` on `/dev/serial0` and whether you want us to keep `57600` initially and raise to `921600` in Phase 2.
