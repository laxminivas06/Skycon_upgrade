# QRCandidateState

> God node · 185 connections · [backend\qr_detector.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/qr_detector.py#L42)

## Call Trace Diagram

```mermaid
sequenceDiagram
    participant P0 as QRCandidateState
    participant P1 as TestPhase4VisionPerception
    participant P2 as Georeferencer
    participant P3 as CompanionVisionNode
    participant P4 as Verifies canonical REST endpoints for camera, QR, timesync, and mapping.
    participant P5 as ================================================================================
    participant P6 as Verifies camera states and bounded drop-oldest buffer behavior.
    participant P7 as Verifies brightness, contrast, and Laplacian blur detection.
    participant P8 as Verifies corrupted or non-image payloads are safely rejected without crashing.
    participant P9 as Verifies strict validation of exactly two decimal digits (^\\d{2}$).
    participant P10 as Verifies temporal multi-frame confirmation requiring 3 frames.
    participant P11 as Verifies candidate expires if observations stall before confirmation.
    participant P12 as Verifies multi-clock mapping between phone capture, companion mono, and Pixhawk
    participant P13 as Verifies 3D ground projection, attitude compensation, and honest quality tiers.
    participant P14 as Verifies explicit separation of Layer A (Coverage), Layer B (Obstacles), and Lay
    participant P15 as Verifies candidate QR or disqualified payload does NOT trigger RTL.
    participant P16 as Dedicated mobile-first Drone Core entry point.
    participant P17 as TestMilestone2EdgeVisionAndGeoreferencing
    participant P18 as SKYCON Compatibility Shim: drone_core Redirects all legacy imports to the unifi
    participant P19 as Verifies full CompanionVisionNode processing loop with synthetic video and mock
    participant P20 as Gracefully halts all child threads, capture devices, and communication ports.
    participant P21 as _MockMavlinkConsts
    participant P22 as _MockMavutil
    participant P23 as Production Onboard Vision & Georeferencing Service (companion_vision_node.py) M
    participant P24 as Unified onboard companion computer service orchestrating edge vision,     dynam
    participant P25 as Starts MAVLink listener, video ingest pipeline, and processing loops.
    participant P26 as Connects to Pixhawk TELEM1 via pymavlink and starts background telemetry thread.
    participant P27 as Dispatches MAV_CMD_SET_MESSAGE_INTERVAL to request high-rate streaming.
    participant P28 as Continuously reads incoming MAVLink packets and feeds the sync buffer.
    participant P29 as Pushes baseline flight telemetry states into sync buffer for bench test executio
    participant P30 as Switches reconnaissance lifecycle stage (STAGE_A vs STAGE_B).
    participant P31 as Enables or disables automatic braking on detection.
    participant P32 as Returns comprehensive companion node health and status metrics.
    participant P33 as Processes a single video frame:         1. Time-synchronized telemetry lookup a
    participant P34 as Posts detection JSON to GCS backend REST endpoint with non-blocking timeout.
    participant P35 as Continuous production processing loop.
    participant P36 as Comprehensive Automated Verification Test Suite for Milestone 2 Edge Vision, Ge
    participant P37 as Vector 1: Target at exact optical center with nadir attitude gives zero displace
    participant P38 as Vector 2: Target at (829.77, 218.69) with yaw=0° gives dN=1.00m, dE=1.00m.
    participant P39 as Vector 3: Pitch=-10° with yaw=90° compensates for forward tilt.
    participant P40 as Verifies circular heading interpolation across North.
    participant P41 as Verifies atomic .tmp serialization and SHA-256 validation.
    participant P42 as AdversarialGeoreferencingTests
    participant P43 as .__init__()
    participant P44 as Verifies numerical stability when radial/tangential distortion coefficients are
    participant P45 as SKYCON System — Production Flask WSGI Application & Canonical REST API Hub Stan
    participant P46 as Standardized response envelope across all API endpoints.
    participant P47 as Atomically queues operator commands on SQLite WAL cloud backend for Pi retrieval
    participant P48 as Executes a Pixhawk-verified uploaded mission after strict server-side pre-flight
    participant P49 as Returns atomic execution state of a queued cloud command.
    participant P50 as Returns local MAVLink telemetry, or falls back to cloud-synced SQLite data.
    participant P51 as Streams MJPEG feed from mounted smartphone or synthetic test generator.
    participant P52 as Returns real-time Pixhawk upload status reported back by Raspberry Pi 4.
    participant P53 as Lightweight health probe endpoint for hosting containers & PythonAnywhere.
    participant P54 as Generates an exhaustive audit of Pi 4 hardware, power, UART, RC, camera, and net
    participant P55 as Exports timestamped hardware diagnostic report to disk.
    participant P56 as Returns the current status of outbound 4G/Cloud synchronization.
    participant P57 as Manually triggers an outbound synchronization cycle to PythonAnywhere cloud.
    participant P58 as Cloud receiver endpoint for PythonAnywhere GCS to ingest companion telemetry.
    participant P59 as Cloud receiver endpoint for RPi 4 companion to report Pixhawk mission upload con
    participant P60 as Cloud receiver endpoint for RPi 4 companion to report command execution results.
    participant P61 as Cloud receiver endpoint for PythonAnywhere GCS to ingest companion events.
    participant P62 as Returns network link health, active hotspot, and failover status.
    participant P63 as Lists configured mobile hotspot profiles with priorities (zero secrets).
    participant P64 as Configures or updates a mobile hotspot profile with priority.
    participant P65 as Deletes a configured hotspot profile.
    participant P66 as Triggers an immediate network probe and OS reconnection attempt.
    participant P67 as Validates an individual coordinate against geofence and safety invariants.
    participant P68 as Ingests versioned coordinate package, validates all coordinates independently on
    participant P69 as Returns the latest validated coordinate package.
    participant P70 as Returns real-time local cell coverage matrix and scan metrics.
    participant P71 as Resets local cell coverage tracker for a new sortie.
    participant P72 as Directly serve bundled JS/CSS Vite assets.
    participant P73 as Dedicated mobile-first Drone Core entry point.
    participant P74 as Standardized response envelope across all API endpoints.
    participant P75 as Queues operator commands on cloud backend for retrieval by companion agent.
    participant P76 as Returns local MAVLink telemetry, or falls back to cloud-synced companion data.
    participant P77 as Streams MJPEG feed from mounted smartphone or synthetic test generator.
    participant P78 as Returns real-time Pixhawk upload status reported back by Raspberry Pi 4.
    participant P79 as Lightweight health probe endpoint for hosting containers & PythonAnywhere.
    participant P80 as Generates an exhaustive audit of Pi 4 hardware, power, UART, RC, camera, and net
    participant P81 as Returns the current status of outbound 4G/Cloud synchronization.
    participant P82 as Manually triggers an outbound synchronization cycle to PythonAnywhere cloud.
    participant P83 as Cloud receiver endpoint for PythonAnywhere GCS to ingest companion telemetry.
    participant P84 as Cloud receiver endpoint for RPi 4 companion to report Pixhawk mission upload con
    participant P85 as Cloud receiver endpoint for PythonAnywhere GCS to ingest companion events.
    participant P86 as Returns network link health, active hotspot, and failover status.
    participant P87 as Lists configured mobile hotspot profiles with priorities (zero secrets).
    participant P88 as Configures or updates a mobile hotspot profile with priority.
    participant P89 as Triggers an immediate network probe and OS reconnection attempt.
    participant P90 as Triggers an immediate network probe and OS reconnection attempt.
    participant P91 as Validates an individual coordinate against geofence and safety invariants.
    participant P92 as Ingests versioned coordinate package, validates all coordinates independently on
    participant P93 as Returns real-time local cell coverage matrix and scan metrics.
    participant P94 as Returns real-time local cell coverage matrix and scan metrics.
    participant P95 as Resets local cell coverage tracker for a new sortie.
    participant P96 as Directly serve bundled JS/CSS Vite assets.
    participant P97 as Dedicated mobile-first Drone Core entry point.
    participant P98 as Standardized response envelope across all API endpoints.
    participant P99 as Queues operator commands on cloud backend for retrieval by companion agent.
    participant P100 as Returns local MAVLink telemetry, or falls back to cloud-synced companion data.
    participant P101 as Streams MJPEG feed from mounted smartphone or synthetic test generator.
    participant P102 as Returns real-time Pixhawk upload status reported back by Raspberry Pi 4.
    participant P103 as Lightweight health probe endpoint for hosting containers & PythonAnywhere.
    participant P104 as Generates an exhaustive audit of Pi 4 hardware, power, UART, RC, camera, and net
    participant P105 as Exports timestamped hardware diagnostic report to disk.
    participant P106 as Returns the current status of outbound 4G/Cloud synchronization.
    participant P107 as Manually triggers an outbound synchronization cycle to PythonAnywhere cloud.
    participant P108 as Cloud receiver endpoint for PythonAnywhere GCS to ingest companion telemetry.
    participant P109 as Cloud receiver endpoint for RPi 4 companion to report Pixhawk mission upload con
    participant P110 as Cloud receiver endpoint for PythonAnywhere GCS to ingest companion events.
    participant P111 as Returns network link health, active hotspot, and failover status.
    participant P112 as Lists configured mobile hotspot profiles with priorities (zero secrets).
    participant P113 as Configures or updates a mobile hotspot profile with priority.
    participant P114 as Deletes a configured hotspot profile.
    participant P115 as Validates an individual coordinate against geofence and safety invariants.
    participant P116 as Ingests versioned coordinate package, validates all coordinates independently on
    participant P117 as Returns the latest validated coordinate package.
    participant P118 as Resets local cell coverage tracker for a new sortie.
    participant P119 as Directly serve bundled JS/CSS Vite assets.
    participant P120 as Dedicated mobile-first Drone Core entry point.
    participant P121 as Returns local MAVLink telemetry, or falls back to cloud-synced companion data.
    participant P122 as Streams MJPEG feed from mounted smartphone or synthetic test generator.
    participant P123 as Lightweight health probe endpoint for hosting containers & PythonAnywhere.
    participant P124 as Generates an exhaustive audit of Pi 4 hardware, power, UART, RC, camera, and net
    participant P125 as Exports timestamped hardware diagnostic report to disk.
    participant P126 as Returns the current status of outbound 4G/Cloud synchronization.
    participant P127 as Manually triggers an outbound synchronization cycle to PythonAnywhere cloud.
    participant P128 as Cloud receiver endpoint for PythonAnywhere GCS to ingest companion telemetry.
    participant P129 as Cloud receiver endpoint for PythonAnywhere GCS to ingest companion events.
    participant P130 as Returns network link health, active hotspot, and failover status.
    participant P131 as Lists configured mobile hotspot profiles with priorities (zero secrets).
    participant P132 as Configures or updates a mobile hotspot profile with priority.
    participant P133 as Deletes a configured hotspot profile.
    participant P134 as Triggers an immediate network probe and OS reconnection attempt.
    participant P135 as Validates an individual coordinate against geofence and safety invariants.
    participant P136 as Ingests versioned coordinate package, validates all coordinates independently on
    participant P137 as Returns the latest validated coordinate package.
    participant P138 as Returns real-time local cell coverage matrix and scan metrics.
    participant P139 as Resets local cell coverage tracker for a new sortie.
    participant P140 as Directly serve bundled JS/CSS Vite assets.
    participant P141 as geomapping_project()
    participant P142 as .test_optical_distortion_undistortion_stability()
    participant P143 as .test_08_attitude_compensated_georeferencing()
    participant P144 as Adversarial Stress Test Suite: 3D Georeferencing Projection Math (georeferencing
    participant P145 as Mathematical oracle: assert absolutely no NaN or Inf in any scalar or tuple fiel
    participant P146 as Stress tests roll +/-22 deg (ANGLE_MAX), pitch +/-22 deg, compound 30 deg, altit
    participant P147 as Tests continuity when yaw transitions across True North (359.9 -> 0.1 deg) and n
    participant P148 as Verifies georeferencing behavior at equator, southern hemisphere, polar bounds,
    participant P149 as Verifies mathematical linearity of ground offsets with altitude and bilateral ro
    participant P150 as .setUp()
    participant P151 as .setUp()
    participant P152 as CameraIntrinsics3D
    participant P153 as CameraState
    participant P154 as GeorefHonestyLevel
    participant P155 as TimeSyncStatus
    participant P156 as HeatmapEngine
    participant P157 as SmartphoneStreamPipeline
    participant P158 as AutonomousEdgeMissionFSM
    participant P159 as GeoreferenceResult
    participant P160 as TelemetrySyncBuffer
    participant P161 as WeChatQRDetector
    participant P162 as MockAutopilot
    participant P163 as QRDetectionResult
    participant P164 as TelemetrySnapshot
    participant P165 as SmartphoneCameraConfig
    participant P166 as MissionState
    participant P167 as SpatialCell
    participant P168 as SpatialGrid
    participant P169 as LayerCTargetStatus
    participant P170 as LayerACoverageStatus
    participant P171 as LayerBObstacleStatus
    participant P172 as TimeSynchronizationService
    participant P173 as QRCandidateTracker
    participant P174 as StreamSourceType
    participant P175 as FrameQualityMetrics
    participant P176 as Resets local cell coverage tracker for a new sortie.
    participant P177 as SKYCON System — Unified Master Backend & Raspberry Pi 4 Companion Server Replac
    participant P178 as Thread-safe callback from MAVLinkMultiplexer when a valid MAVLink frame arrives.
    participant P179 as Broadcasts raw binary MAVLink frames to connected WebSockets.
    participant P180 as Broadcasts telemetry frames to connected WebSockets at 10 Hz.
    participant P181 as Health check endpoint for Render / Local watchdog.
    participant P182 as Returns Raspberry Pi 4 hardware metrics and telemetry status.
    participant P183 as Returns latest telemetry snapshot.
    participant P184 as Returns complete autopilot state and telemetry.
    participant P185 as Returns circular telemetry history buffer.
    participant P186 as RESET ALL: Completely clears previous mission session data in the backend:
    participant P187 as Synchronizes geofence limits with Pixhawk MAVLink parameters.
    participant P188 as Generates boundary-constrained reconnaissance path (boustrophedon / spiral).
    participant P189 as Validates candidate route against boundary geofence, altitude, and competition b
    participant P190 as Estimates flight duration and battery consumption for given waypoints or distanc
    participant P191 as Returns official ADDC 2026 competition stages and current progression.
    participant P192 as Returns detailed mission state, competition clock, and 4-digit code progress.
    participant P193 as Records Flight Marshal authorization before flight.
    participant P194 as Validates and uploads waypoint list to Pixhawk via MAVLink mission transfer prot
    participant P195 as Submits ground operative 2-digit puzzle solution to combine with aerial QR.
    participant P196 as Confirms physical intelligence cache unlocked by ground operative.
    participant P197 as Confirms intelligence package secured and triggers autonomous RTL.
    participant P198 as Operator abort triggering safe local RTL.
    participant P199 as Manually triggers an outbound synchronization cycle to PythonAnywhere cloud.
    participant P200 as MJPEG streaming endpoint for GCS live camera preview.
    participant P201 as Generates an exhaustive audit of Pi 4 hardware, power, UART, RC, camera, and net
    participant P202 as Exports timestamped hardware diagnostic report to disk.
    participant P203 as Returns the current status of outbound 4G/Cloud synchronization.
    participant P204 as Manually triggers an outbound synchronization cycle to PythonAnywhere cloud.
    participant P205 as Cloud receiver endpoint to ingest companion event and audit records.
    participant P206 as Returns authoritative Raspberry Pi mobile hotspot, internet, and cloud sync stat
    participant P207 as Returns combined wireless communication and mobile hotspot network diagnostics f
    participant P208 as Provisions mobile hotspot credentials securely onto Raspberry Pi 4.     Passphr
    participant P209 as Triggers an immediate network probe and OS reconnection attempt.
    participant P210 as Lists configured mobile hotspot profiles with priorities (zero secrets exposed).
    participant P211 as Configures or updates a mobile hotspot profile with priority.
    participant P212 as Deletes a configured hotspot profile.
    participant P213 as Validates an individual coordinate against geofence and safety invariants.
    participant P214 as Ingests versioned coordinate package, validates all coordinates independently on
    participant P215 as Returns the latest validated coordinate package.
    participant P216 as Returns real-time local cell coverage matrix and scan metrics (100% offline).
    participant P217 as Resets local cell coverage tracker for a new sortie.
    participant P218 as Synchronizes geofence limits with Pixhawk MAVLink parameters.
    participant P219 as Generates boundary-constrained reconnaissance path (boustrophedon / spiral).
    participant P220 as Validates candidate route against boundary geofence, altitude, and competition b
    participant P221 as Estimates flight duration and battery consumption for given waypoints or distanc
    participant P222 as Returns official ADDC 2026 competition stages and current progression.
    participant P223 as Returns detailed mission state, competition clock, and 4-digit code progress.
    participant P224 as Records Flight Marshal authorization before flight.
    participant P225 as Validates and uploads waypoint list to Pixhawk via MAVLink mission transfer prot
    participant P226 as Submits ground operative 2-digit puzzle solution to combine with aerial QR.
    participant P227 as Confirms physical intelligence cache unlocked by ground operative.
    participant P228 as Confirms intelligence package secured and triggers autonomous RTL.
    participant P229 as Operator abort triggering safe local RTL.
    participant P230 as Ingests live camera frames pushed from the mounted smartphone Drone Core interfa
    participant P231 as MJPEG streaming endpoint for GCS live camera preview.
    participant P232 as Generates an exhaustive audit of Pi 4 hardware, power, UART, RC, camera, and net
    participant P233 as Exports timestamped hardware diagnostic report to disk.
    participant P234 as Returns the current status of outbound 4G/Cloud synchronization.
    participant P235 as Cloud receiver endpoint to ingest companion event and audit records.
    participant P236 as Returns authoritative Raspberry Pi mobile hotspot, internet, and cloud sync stat
    participant P237 as Returns combined wireless communication and mobile hotspot network diagnostics f
    participant P238 as Provisions mobile hotspot credentials securely onto Raspberry Pi 4.     Passphr
    participant P239 as Triggers an immediate network probe and OS reconnection attempt.
    participant P240 as Lists configured mobile hotspot profiles with priorities (zero secrets exposed).
    participant P241 as Configures or updates a mobile hotspot profile with priority.
    participant P242 as Deletes a configured hotspot profile.
    participant P243 as Validates an individual coordinate against geofence and safety invariants.
    participant P244 as Ingests versioned coordinate package, validates all coordinates independently on
    participant P245 as Returns the latest validated coordinate package.
    participant P246 as Returns real-time local cell coverage matrix and scan metrics (100% offline).
    P0->>+ P1: uses
    P1-->>- P0: return
    P1->>+ P0: uses
    P0-->>- P1: return
    P1->>+ P2: uses
    P2-->>- P1: return
    P2->>+ P3: uses
    P3-->>- P2: return
    P2->>+ P1: uses
    P1-->>- P2: return
    P2->>+ P4: uses
    P4-->>- P2: return
    P2->>+ P5: uses
    P5-->>- P2: return
    P2->>+ P6: uses
    P6-->>- P2: return
    P2->>+ P7: uses
    P7-->>- P2: return
    P2->>+ P8: uses
    P8-->>- P2: return
    P2->>+ P9: uses
    P9-->>- P2: return
    P2->>+ P10: uses
    P10-->>- P2: return
    P2->>+ P11: uses
    P11-->>- P2: return
    P2->>+ P12: uses
    P12-->>- P2: return
    P2->>+ P13: uses
    P13-->>- P2: return
    P2->>+ P14: uses
    P14-->>- P2: return
    P2->>+ P15: uses
    P15-->>- P2: return
    P2->>+ P16: uses
    P16-->>- P2: return
    P2->>+ P17: uses
    P17-->>- P2: return
    P2->>+ P18: uses
    P18-->>- P2: return
    P2->>+ P19: uses
    P19-->>- P2: return
    P2->>+ P20: uses
    P20-->>- P2: return
    P2->>+ P21: uses
    P21-->>- P2: return
    P2->>+ P22: uses
    P22-->>- P2: return
    P2->>+ P23: uses
    P23-->>- P2: return
    P2->>+ P24: uses
    P24-->>- P2: return
    P2->>+ P25: uses
    P25-->>- P2: return
    P2->>+ P26: uses
    P26-->>- P2: return
    P2->>+ P27: uses
    P27-->>- P2: return
    P2->>+ P28: uses
    P28-->>- P2: return
    P2->>+ P29: uses
    P29-->>- P2: return
    P2->>+ P30: uses
    P30-->>- P2: return
    P2->>+ P31: uses
    P31-->>- P2: return
    P2->>+ P32: uses
    P32-->>- P2: return
    P2->>+ P33: uses
    P33-->>- P2: return
    P2->>+ P34: uses
    P34-->>- P2: return
    P2->>+ P35: uses
    P35-->>- P2: return
    P2->>+ P36: uses
    P36-->>- P2: return
    P2->>+ P37: uses
    P37-->>- P2: return
    P2->>+ P38: uses
    P38-->>- P2: return
    P2->>+ P39: uses
    P39-->>- P2: return
    P2->>+ P40: uses
    P40-->>- P2: return
    P2->>+ P41: uses
    P41-->>- P2: return
    P2->>+ P42: uses
    P42-->>- P2: return
    P2->>+ P43: calls
    P43-->>- P2: return
    P2->>+ P44: uses
    P44-->>- P2: return
    P2->>+ P45: uses
    P45-->>- P2: return
    P2->>+ P46: uses
    P46-->>- P2: return
    P2->>+ P47: uses
    P47-->>- P2: return
    P2->>+ P48: uses
    P48-->>- P2: return
    P2->>+ P49: uses
    P49-->>- P2: return
    P2->>+ P50: uses
    P50-->>- P2: return
    P2->>+ P51: uses
    P51-->>- P2: return
    P2->>+ P52: uses
    P52-->>- P2: return
    P2->>+ P53: uses
    P53-->>- P2: return
    P2->>+ P54: uses
    P54-->>- P2: return
    P2->>+ P55: uses
    P55-->>- P2: return
    P2->>+ P56: uses
    P56-->>- P2: return
    P2->>+ P57: uses
    P57-->>- P2: return
    P2->>+ P58: uses
    P58-->>- P2: return
    P2->>+ P59: uses
    P59-->>- P2: return
    P2->>+ P60: uses
    P60-->>- P2: return
    P2->>+ P61: uses
    P61-->>- P2: return
    P2->>+ P62: uses
    P62-->>- P2: return
    P2->>+ P63: uses
    P63-->>- P2: return
    P2->>+ P64: uses
    P64-->>- P2: return
    P2->>+ P65: uses
    P65-->>- P2: return
    P2->>+ P66: uses
    P66-->>- P2: return
    P2->>+ P67: uses
    P67-->>- P2: return
    P2->>+ P68: uses
    P68-->>- P2: return
    P2->>+ P69: uses
    P69-->>- P2: return
    P2->>+ P70: uses
    P70-->>- P2: return
    P2->>+ P71: uses
    P71-->>- P2: return
    P2->>+ P72: uses
    P72-->>- P2: return
    P2->>+ P73: uses
    P73-->>- P2: return
    P2->>+ P74: uses
    P74-->>- P2: return
    P2->>+ P75: uses
    P75-->>- P2: return
    P2->>+ P76: uses
    P76-->>- P2: return
    P2->>+ P77: uses
    P77-->>- P2: return
    P2->>+ P78: uses
    P78-->>- P2: return
    P2->>+ P79: uses
    P79-->>- P2: return
    P2->>+ P80: uses
    P80-->>- P2: return
    P2->>+ P81: uses
    P81-->>- P2: return
    P2->>+ P82: uses
    P82-->>- P2: return
    P2->>+ P83: uses
    P83-->>- P2: return
    P2->>+ P84: uses
    P84-->>- P2: return
    P2->>+ P85: uses
    P85-->>- P2: return
    P2->>+ P86: uses
    P86-->>- P2: return
    P2->>+ P87: uses
    P87-->>- P2: return
    P2->>+ P88: uses
    P88-->>- P2: return
    P2->>+ P89: uses
    P89-->>- P2: return
    P2->>+ P90: uses
    P90-->>- P2: return
    P2->>+ P91: uses
    P91-->>- P2: return
    P2->>+ P92: uses
    P92-->>- P2: return
    P2->>+ P93: uses
    P93-->>- P2: return
    P2->>+ P94: uses
    P94-->>- P2: return
    P2->>+ P95: uses
    P95-->>- P2: return
    P2->>+ P96: uses
    P96-->>- P2: return
    P2->>+ P97: uses
    P97-->>- P2: return
    P2->>+ P98: uses
    P98-->>- P2: return
    P2->>+ P99: uses
    P99-->>- P2: return
    P2->>+ P100: uses
    P100-->>- P2: return
    P2->>+ P101: uses
    P101-->>- P2: return
    P2->>+ P102: uses
    P102-->>- P2: return
    P2->>+ P103: uses
    P103-->>- P2: return
    P2->>+ P104: uses
    P104-->>- P2: return
    P2->>+ P105: uses
    P105-->>- P2: return
    P2->>+ P106: uses
    P106-->>- P2: return
    P2->>+ P107: uses
    P107-->>- P2: return
    P2->>+ P108: uses
    P108-->>- P2: return
    P2->>+ P109: uses
    P109-->>- P2: return
    P2->>+ P110: uses
    P110-->>- P2: return
    P2->>+ P111: uses
    P111-->>- P2: return
    P2->>+ P112: uses
    P112-->>- P2: return
    P2->>+ P113: uses
    P113-->>- P2: return
    P2->>+ P114: uses
    P114-->>- P2: return
    P2->>+ P115: uses
    P115-->>- P2: return
    P2->>+ P116: uses
    P116-->>- P2: return
    P2->>+ P117: uses
    P117-->>- P2: return
    P2->>+ P118: uses
    P118-->>- P2: return
    P2->>+ P119: uses
    P119-->>- P2: return
    P2->>+ P120: uses
    P120-->>- P2: return
    P2->>+ P121: uses
    P121-->>- P2: return
    P2->>+ P122: uses
    P122-->>- P2: return
    P2->>+ P123: uses
    P123-->>- P2: return
    P2->>+ P124: uses
    P124-->>- P2: return
    P2->>+ P125: uses
    P125-->>- P2: return
    P2->>+ P126: uses
    P126-->>- P2: return
    P2->>+ P127: uses
    P127-->>- P2: return
    P2->>+ P128: uses
    P128-->>- P2: return
    P2->>+ P129: uses
    P129-->>- P2: return
    P2->>+ P130: uses
    P130-->>- P2: return
    P2->>+ P131: uses
    P131-->>- P2: return
    P2->>+ P132: uses
    P132-->>- P2: return
    P2->>+ P133: uses
    P133-->>- P2: return
    P2->>+ P134: uses
    P134-->>- P2: return
    P2->>+ P135: uses
    P135-->>- P2: return
    P2->>+ P136: uses
    P136-->>- P2: return
    P2->>+ P137: uses
    P137-->>- P2: return
    P2->>+ P138: uses
    P138-->>- P2: return
    P2->>+ P139: uses
    P139-->>- P2: return
    P2->>+ P140: uses
    P140-->>- P2: return
    P2->>+ P141: calls
    P141-->>- P2: return
    P2->>+ P142: calls
    P142-->>- P2: return
    P2->>+ P143: calls
    P143-->>- P2: return
    P2->>+ P144: uses
    P144-->>- P2: return
    P2->>+ P145: uses
    P145-->>- P2: return
    P2->>+ P146: uses
    P146-->>- P2: return
    P2->>+ P147: uses
    P147-->>- P2: return
    P2->>+ P148: uses
    P148-->>- P2: return
    P2->>+ P149: uses
    P149-->>- P2: return
    P2->>+ P150: calls
    P150-->>- P2: return
    P2->>+ P151: calls
    P151-->>- P2: return
    P1->>+ P152: uses
    P152-->>- P1: return
    P1->>+ P153: uses
    P153-->>- P1: return
    P1->>+ P154: uses
    P154-->>- P1: return
    P1->>+ P155: uses
    P155-->>- P1: return
    P1->>+ P156: uses
    P156-->>- P1: return
    P1->>+ P157: uses
    P157-->>- P1: return
    P1->>+ P158: uses
    P158-->>- P1: return
    P1->>+ P159: uses
    P159-->>- P1: return
    P1->>+ P160: uses
    P160-->>- P1: return
    P1->>+ P161: uses
    P161-->>- P1: return
    P1->>+ P162: uses
    P162-->>- P1: return
    P1->>+ P163: uses
    P163-->>- P1: return
    P1->>+ P164: uses
    P164-->>- P1: return
    P1->>+ P165: uses
    P165-->>- P1: return
    P1->>+ P166: uses
    P166-->>- P1: return
    P1->>+ P167: uses
    P167-->>- P1: return
    P1->>+ P168: uses
    P168-->>- P1: return
    P1->>+ P169: uses
    P169-->>- P1: return
    P1->>+ P170: uses
    P170-->>- P1: return
    P1->>+ P171: uses
    P171-->>- P1: return
    P1->>+ P172: uses
    P172-->>- P1: return
    P1->>+ P173: uses
    P173-->>- P1: return
    P1->>+ P174: uses
    P174-->>- P1: return
    P1->>+ P175: uses
    P175-->>- P1: return
    P0->>+ P4: uses
    P4-->>- P0: return
    P0->>+ P5: uses
    P5-->>- P0: return
    P0->>+ P6: uses
    P6-->>- P0: return
    P0->>+ P7: uses
    P7-->>- P0: return
    P0->>+ P8: uses
    P8-->>- P0: return
    P0->>+ P9: uses
    P9-->>- P0: return
    P0->>+ P10: uses
    P10-->>- P0: return
    P0->>+ P11: uses
    P11-->>- P0: return
    P0->>+ P12: uses
    P12-->>- P0: return
    P0->>+ P13: uses
    P13-->>- P0: return
    P0->>+ P14: uses
    P14-->>- P0: return
    P0->>+ P15: uses
    P15-->>- P0: return
    P0->>+ P16: uses
    P16-->>- P0: return
    P0->>+ P176: uses
    P176-->>- P0: return
    P0->>+ P45: uses
    P45-->>- P0: return
    P0->>+ P46: uses
    P46-->>- P0: return
    P0->>+ P47: uses
    P47-->>- P0: return
    P0->>+ P48: uses
    P48-->>- P0: return
    P0->>+ P49: uses
    P49-->>- P0: return
    P0->>+ P50: uses
    P50-->>- P0: return
    P0->>+ P51: uses
    P51-->>- P0: return
    P0->>+ P52: uses
    P52-->>- P0: return
    P0->>+ P53: uses
    P53-->>- P0: return
    P0->>+ P54: uses
    P54-->>- P0: return
    P0->>+ P55: uses
    P55-->>- P0: return
    P0->>+ P56: uses
    P56-->>- P0: return
    P0->>+ P57: uses
    P57-->>- P0: return
    P0->>+ P58: uses
    P58-->>- P0: return
    P0->>+ P59: uses
    P59-->>- P0: return
    P0->>+ P60: uses
    P60-->>- P0: return
    P0->>+ P61: uses
    P61-->>- P0: return
    P0->>+ P62: uses
    P62-->>- P0: return
    P0->>+ P63: uses
    P63-->>- P0: return
    P0->>+ P64: uses
    P64-->>- P0: return
    P0->>+ P65: uses
    P65-->>- P0: return
    P0->>+ P66: uses
    P66-->>- P0: return
    P0->>+ P67: uses
    P67-->>- P0: return
    P0->>+ P68: uses
    P68-->>- P0: return
    P0->>+ P69: uses
    P69-->>- P0: return
    P0->>+ P70: uses
    P70-->>- P0: return
    P0->>+ P71: uses
    P71-->>- P0: return
    P0->>+ P72: uses
    P72-->>- P0: return
    P0->>+ P73: uses
    P73-->>- P0: return
    P0->>+ P177: uses
    P177-->>- P0: return
    P0->>+ P178: uses
    P178-->>- P0: return
    P0->>+ P179: uses
    P179-->>- P0: return
    P0->>+ P180: uses
    P180-->>- P0: return
    P0->>+ P181: uses
    P181-->>- P0: return
    P0->>+ P182: uses
    P182-->>- P0: return
    P0->>+ P183: uses
    P183-->>- P0: return
    P0->>+ P184: uses
    P184-->>- P0: return
    P0->>+ P185: uses
    P185-->>- P0: return
    P0->>+ P186: uses
    P186-->>- P0: return
    P0->>+ P187: uses
    P187-->>- P0: return
    P0->>+ P188: uses
    P188-->>- P0: return
    P0->>+ P189: uses
    P189-->>- P0: return
    P0->>+ P190: uses
    P190-->>- P0: return
    P0->>+ P191: uses
    P191-->>- P0: return
    P0->>+ P192: uses
    P192-->>- P0: return
    P0->>+ P193: uses
    P193-->>- P0: return
    P0->>+ P194: uses
    P194-->>- P0: return
    P0->>+ P195: uses
    P195-->>- P0: return
    P0->>+ P196: uses
    P196-->>- P0: return
    P0->>+ P197: uses
    P197-->>- P0: return
    P0->>+ P198: uses
    P198-->>- P0: return
    P0->>+ P199: uses
    P199-->>- P0: return
    P0->>+ P200: uses
    P200-->>- P0: return
    P0->>+ P201: uses
    P201-->>- P0: return
    P0->>+ P202: uses
    P202-->>- P0: return
    P0->>+ P203: uses
    P203-->>- P0: return
    P0->>+ P204: uses
    P204-->>- P0: return
    P0->>+ P205: uses
    P205-->>- P0: return
    P0->>+ P206: uses
    P206-->>- P0: return
    P0->>+ P207: uses
    P207-->>- P0: return
    P0->>+ P208: uses
    P208-->>- P0: return
    P0->>+ P209: uses
    P209-->>- P0: return
    P0->>+ P210: uses
    P210-->>- P0: return
    P0->>+ P211: uses
    P211-->>- P0: return
    P0->>+ P212: uses
    P212-->>- P0: return
    P0->>+ P213: uses
    P213-->>- P0: return
    P0->>+ P214: uses
    P214-->>- P0: return
    P0->>+ P215: uses
    P215-->>- P0: return
    P0->>+ P216: uses
    P216-->>- P0: return
    P0->>+ P217: uses
    P217-->>- P0: return
    P0->>+ P74: uses
    P74-->>- P0: return
    P0->>+ P75: uses
    P75-->>- P0: return
    P0->>+ P76: uses
    P76-->>- P0: return
    P0->>+ P77: uses
    P77-->>- P0: return
    P0->>+ P78: uses
    P78-->>- P0: return
    P0->>+ P79: uses
    P79-->>- P0: return
    P0->>+ P80: uses
    P80-->>- P0: return
    P0->>+ P81: uses
    P81-->>- P0: return
    P0->>+ P82: uses
    P82-->>- P0: return
    P0->>+ P83: uses
    P83-->>- P0: return
    P0->>+ P84: uses
    P84-->>- P0: return
    P0->>+ P85: uses
    P85-->>- P0: return
    P0->>+ P86: uses
    P86-->>- P0: return
    P0->>+ P87: uses
    P87-->>- P0: return
    P0->>+ P88: uses
    P88-->>- P0: return
    P0->>+ P89: uses
    P89-->>- P0: return
    P0->>+ P90: uses
    P90-->>- P0: return
    P0->>+ P91: uses
    P91-->>- P0: return
    P0->>+ P92: uses
    P92-->>- P0: return
    P0->>+ P93: uses
    P93-->>- P0: return
    P0->>+ P94: uses
    P94-->>- P0: return
    P0->>+ P95: uses
    P95-->>- P0: return
    P0->>+ P96: uses
    P96-->>- P0: return
    P0->>+ P97: uses
    P97-->>- P0: return
    P0->>+ P98: uses
    P98-->>- P0: return
    P0->>+ P99: uses
    P99-->>- P0: return
    P0->>+ P100: uses
    P100-->>- P0: return
    P0->>+ P101: uses
    P101-->>- P0: return
    P0->>+ P102: uses
    P102-->>- P0: return
    P0->>+ P103: uses
    P103-->>- P0: return
    P0->>+ P104: uses
    P104-->>- P0: return
    P0->>+ P105: uses
    P105-->>- P0: return
    P0->>+ P106: uses
    P106-->>- P0: return
    P0->>+ P107: uses
    P107-->>- P0: return
    P0->>+ P108: uses
    P108-->>- P0: return
    P0->>+ P109: uses
    P109-->>- P0: return
    P0->>+ P110: uses
    P110-->>- P0: return
    P0->>+ P111: uses
    P111-->>- P0: return
    P0->>+ P112: uses
    P112-->>- P0: return
    P0->>+ P113: uses
    P113-->>- P0: return
    P0->>+ P114: uses
    P114-->>- P0: return
    P0->>+ P115: uses
    P115-->>- P0: return
    P0->>+ P116: uses
    P116-->>- P0: return
    P0->>+ P117: uses
    P117-->>- P0: return
    P0->>+ P118: uses
    P118-->>- P0: return
    P0->>+ P119: uses
    P119-->>- P0: return
    P0->>+ P120: uses
    P120-->>- P0: return
    P0->>+ P121: uses
    P121-->>- P0: return
    P0->>+ P122: uses
    P122-->>- P0: return
    P0->>+ P123: uses
    P123-->>- P0: return
    P0->>+ P124: uses
    P124-->>- P0: return
    P0->>+ P125: uses
    P125-->>- P0: return
    P0->>+ P126: uses
    P126-->>- P0: return
    P0->>+ P127: uses
    P127-->>- P0: return
    P0->>+ P128: uses
    P128-->>- P0: return
    P0->>+ P129: uses
    P129-->>- P0: return
    P0->>+ P130: uses
    P130-->>- P0: return
    P0->>+ P131: uses
    P131-->>- P0: return
    P0->>+ P132: uses
    P132-->>- P0: return
    P0->>+ P133: uses
    P133-->>- P0: return
    P0->>+ P134: uses
    P134-->>- P0: return
    P0->>+ P135: uses
    P135-->>- P0: return
    P0->>+ P136: uses
    P136-->>- P0: return
    P0->>+ P137: uses
    P137-->>- P0: return
    P0->>+ P138: uses
    P138-->>- P0: return
    P0->>+ P139: uses
    P139-->>- P0: return
    P0->>+ P140: uses
    P140-->>- P0: return
    P0->>+ P218: uses
    P218-->>- P0: return
    P0->>+ P219: uses
    P219-->>- P0: return
    P0->>+ P220: uses
    P220-->>- P0: return
    P0->>+ P221: uses
    P221-->>- P0: return
    P0->>+ P222: uses
    P222-->>- P0: return
    P0->>+ P223: uses
    P223-->>- P0: return
    P0->>+ P224: uses
    P224-->>- P0: return
    P0->>+ P225: uses
    P225-->>- P0: return
    P0->>+ P226: uses
    P226-->>- P0: return
    P0->>+ P227: uses
    P227-->>- P0: return
    P0->>+ P228: uses
    P228-->>- P0: return
    P0->>+ P229: uses
    P229-->>- P0: return
    P0->>+ P230: uses
    P230-->>- P0: return
    P0->>+ P231: uses
    P231-->>- P0: return
    P0->>+ P232: uses
    P232-->>- P0: return
    P0->>+ P233: uses
    P233-->>- P0: return
    P0->>+ P234: uses
    P234-->>- P0: return
    P0->>+ P235: uses
    P235-->>- P0: return
    P0->>+ P236: uses
    P236-->>- P0: return
    P0->>+ P237: uses
    P237-->>- P0: return
    P0->>+ P238: uses
    P238-->>- P0: return
    P0->>+ P239: uses
    P239-->>- P0: return
    P0->>+ P240: uses
    P240-->>- P0: return
    P0->>+ P241: uses
    P241-->>- P0: return
    P0->>+ P242: uses
    P242-->>- P0: return
    P0->>+ P243: uses
    P243-->>- P0: return
    P0->>+ P244: uses
    P244-->>- P0: return
    P0->>+ P245: uses
    P245-->>- P0: return
    P0->>+ P246: uses
    P246-->>- P0: return
```

## Connections by Relation

### contains
- [[qr_detector.py]] `EXTRACTED`

### inherits
- [[str]] `EXTRACTED`
- [[Enum]] `EXTRACTED`

### rationale_for
- [[Authoritative candidate verification states.]] `EXTRACTED`

### uses
- [[TestPhase4VisionPerception]] `INFERRED`
- [[Verifies canonical REST endpoints for camera, QR, timesync, and mapping.]] `INFERRED`
- [[================================================================================]] `INFERRED`
- [[Verifies camera states and bounded drop-oldest buffer behavior.]] `INFERRED`
- [[Verifies brightness, contrast, and Laplacian blur detection.]] `INFERRED`
- [[Verifies corrupted or non-image payloads are safely rejected without crashing.]] `INFERRED`
- [[Verifies strict validation of exactly two decimal digits (^\\d{2}$).]] `INFERRED`
- [[Verifies temporal multi-frame confirmation requiring 3 frames.]] `INFERRED`
- [[Verifies candidate expires if observations stall before confirmation.]] `INFERRED`
- [[Verifies multi-clock mapping between phone capture, companion mono, and Pixhawk]] `INFERRED`
- [[Verifies 3D ground projection, attitude compensation, and honest quality tiers.]] `INFERRED`
- [[Verifies explicit separation of Layer A (Coverage), Layer B (Obstacles), and Lay]] `INFERRED`
- [[Verifies candidate QR or disqualified payload does NOT trigger RTL.]] `INFERRED`
- [[Dedicated mobile-first Drone Core entry point.]] `INFERRED`
- [[Resets local cell coverage tracker for a new sortie.]] `INFERRED`
- [[SKYCON System — Production Flask WSGI Application & Canonical REST API Hub Stan]] `INFERRED`
- [[Standardized response envelope across all API endpoints.]] `INFERRED`
- [[Atomically queues operator commands on SQLite WAL cloud backend for Pi retrieval]] `INFERRED`
- [[Executes a Pixhawk-verified uploaded mission after strict server-side pre-flight]] `INFERRED`
- [[Returns atomic execution state of a queued cloud command.]] `INFERRED`

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*