# CoveragePlanner

> God node · 224 connections · [backend\coverage_planner.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/coverage_planner.py#L100)

## Call Trace Diagram

```mermaid
sequenceDiagram
    participant P0 as CoveragePlanner
    participant P1 as Dedicated mobile-first Drone Core entry point.
    participant P2 as QRCandidateState
    participant P3 as TestPhase4VisionPerception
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
    participant P16 as Resets local cell coverage tracker for a new sortie.
    participant P17 as SKYCON System — Production Flask WSGI Application & Canonical REST API Hub Stan
    participant P18 as Standardized response envelope across all API endpoints.
    participant P19 as Atomically queues operator commands on SQLite WAL cloud backend for Pi retrieval
    participant P20 as Executes a Pixhawk-verified uploaded mission after strict server-side pre-flight
    participant P21 as Returns atomic execution state of a queued cloud command.
    participant P22 as Returns local MAVLink telemetry, or falls back to cloud-synced SQLite data.
    participant P23 as Streams MJPEG feed from mounted smartphone or synthetic test generator.
    participant P24 as Returns real-time Pixhawk upload status reported back by Raspberry Pi 4.
    participant P25 as Lightweight health probe endpoint for hosting containers & PythonAnywhere.
    participant P26 as Generates an exhaustive audit of Pi 4 hardware, power, UART, RC, camera, and net
    participant P27 as Exports timestamped hardware diagnostic report to disk.
    participant P28 as Returns the current status of outbound 4G/Cloud synchronization.
    participant P29 as Manually triggers an outbound synchronization cycle to PythonAnywhere cloud.
    participant P30 as Cloud receiver endpoint for PythonAnywhere GCS to ingest companion telemetry.
    participant P31 as Cloud receiver endpoint for RPi 4 companion to report Pixhawk mission upload con
    participant P32 as Cloud receiver endpoint for RPi 4 companion to report command execution results.
    participant P33 as Cloud receiver endpoint for PythonAnywhere GCS to ingest companion events.
    participant P34 as Returns network link health, active hotspot, and failover status.
    participant P35 as Lists configured mobile hotspot profiles with priorities (zero secrets).
    participant P36 as Configures or updates a mobile hotspot profile with priority.
    participant P37 as Deletes a configured hotspot profile.
    participant P38 as Triggers an immediate network probe and OS reconnection attempt.
    participant P39 as Validates an individual coordinate against geofence and safety invariants.
    participant P40 as Ingests versioned coordinate package, validates all coordinates independently on
    participant P41 as Returns the latest validated coordinate package.
    participant P42 as Returns real-time local cell coverage matrix and scan metrics.
    participant P43 as Resets local cell coverage tracker for a new sortie.
    participant P44 as Directly serve bundled JS/CSS Vite assets.
    participant P45 as Dedicated mobile-first Drone Core entry point.
    participant P46 as SKYCON System — Unified Master Backend & Raspberry Pi 4 Companion Server Replac
    participant P47 as Thread-safe callback from MAVLinkMultiplexer when a valid MAVLink frame arrives.
    participant P48 as Broadcasts raw binary MAVLink frames to connected WebSockets.
    participant P49 as Broadcasts telemetry frames to connected WebSockets at 10 Hz.
    participant P50 as Health check endpoint for Render / Local watchdog.
    participant P51 as Returns Raspberry Pi 4 hardware metrics and telemetry status.
    participant P52 as Returns latest telemetry snapshot.
    participant P53 as Returns complete autopilot state and telemetry.
    participant P54 as Returns circular telemetry history buffer.
    participant P55 as RESET ALL: Completely clears previous mission session data in the backend:
    participant P56 as Synchronizes geofence limits with Pixhawk MAVLink parameters.
    participant P57 as Generates boundary-constrained reconnaissance path (boustrophedon / spiral).
    participant P58 as Validates candidate route against boundary geofence, altitude, and competition b
    participant P59 as Estimates flight duration and battery consumption for given waypoints or distanc
    participant P60 as Returns official ADDC 2026 competition stages and current progression.
    participant P61 as Returns detailed mission state, competition clock, and 4-digit code progress.
    participant P62 as Records Flight Marshal authorization before flight.
    participant P63 as Validates and uploads waypoint list to Pixhawk via MAVLink mission transfer prot
    participant P64 as Submits ground operative 2-digit puzzle solution to combine with aerial QR.
    participant P65 as Confirms physical intelligence cache unlocked by ground operative.
    participant P66 as Confirms intelligence package secured and triggers autonomous RTL.
    participant P67 as Operator abort triggering safe local RTL.
    participant P68 as Manually triggers an outbound synchronization cycle to PythonAnywhere cloud.
    participant P69 as MJPEG streaming endpoint for GCS live camera preview.
    participant P70 as Generates an exhaustive audit of Pi 4 hardware, power, UART, RC, camera, and net
    participant P71 as Exports timestamped hardware diagnostic report to disk.
    participant P72 as Returns the current status of outbound 4G/Cloud synchronization.
    participant P73 as Manually triggers an outbound synchronization cycle to PythonAnywhere cloud.
    participant P74 as Cloud receiver endpoint to ingest companion event and audit records.
    participant P75 as Returns authoritative Raspberry Pi mobile hotspot, internet, and cloud sync stat
    participant P76 as Returns combined wireless communication and mobile hotspot network diagnostics f
    participant P77 as Provisions mobile hotspot credentials securely onto Raspberry Pi 4.     Passphr
    participant P78 as Triggers an immediate network probe and OS reconnection attempt.
    participant P79 as Lists configured mobile hotspot profiles with priorities (zero secrets exposed).
    participant P80 as Configures or updates a mobile hotspot profile with priority.
    participant P81 as Deletes a configured hotspot profile.
    participant P82 as Validates an individual coordinate against geofence and safety invariants.
    participant P83 as Ingests versioned coordinate package, validates all coordinates independently on
    participant P84 as Returns the latest validated coordinate package.
    participant P85 as Returns real-time local cell coverage matrix and scan metrics (100% offline).
    participant P86 as Resets local cell coverage tracker for a new sortie.
    participant P87 as Standardized response envelope across all API endpoints.
    participant P88 as Queues operator commands on cloud backend for retrieval by companion agent.
    participant P89 as Returns local MAVLink telemetry, or falls back to cloud-synced companion data.
    participant P90 as Streams MJPEG feed from mounted smartphone or synthetic test generator.
    participant P91 as Returns real-time Pixhawk upload status reported back by Raspberry Pi 4.
    participant P92 as Lightweight health probe endpoint for hosting containers & PythonAnywhere.
    participant P93 as Generates an exhaustive audit of Pi 4 hardware, power, UART, RC, camera, and net
    participant P94 as Returns the current status of outbound 4G/Cloud synchronization.
    participant P95 as Manually triggers an outbound synchronization cycle to PythonAnywhere cloud.
    participant P96 as Cloud receiver endpoint for PythonAnywhere GCS to ingest companion telemetry.
    participant P97 as Cloud receiver endpoint for RPi 4 companion to report Pixhawk mission upload con
    participant P98 as Cloud receiver endpoint for PythonAnywhere GCS to ingest companion events.
    participant P99 as Returns network link health, active hotspot, and failover status.
    participant P100 as Lists configured mobile hotspot profiles with priorities (zero secrets).
    participant P101 as Configures or updates a mobile hotspot profile with priority.
    participant P102 as Triggers an immediate network probe and OS reconnection attempt.
    participant P103 as Triggers an immediate network probe and OS reconnection attempt.
    participant P104 as Validates an individual coordinate against geofence and safety invariants.
    participant P105 as Ingests versioned coordinate package, validates all coordinates independently on
    participant P106 as Returns real-time local cell coverage matrix and scan metrics.
    participant P107 as Returns real-time local cell coverage matrix and scan metrics.
    participant P108 as Resets local cell coverage tracker for a new sortie.
    participant P109 as Directly serve bundled JS/CSS Vite assets.
    participant P110 as Dedicated mobile-first Drone Core entry point.
    participant P111 as Standardized response envelope across all API endpoints.
    participant P112 as Queues operator commands on cloud backend for retrieval by companion agent.
    participant P113 as Returns local MAVLink telemetry, or falls back to cloud-synced companion data.
    participant P114 as Streams MJPEG feed from mounted smartphone or synthetic test generator.
    participant P115 as Returns real-time Pixhawk upload status reported back by Raspberry Pi 4.
    participant P116 as Lightweight health probe endpoint for hosting containers & PythonAnywhere.
    participant P117 as Generates an exhaustive audit of Pi 4 hardware, power, UART, RC, camera, and net
    participant P118 as Exports timestamped hardware diagnostic report to disk.
    participant P119 as Returns the current status of outbound 4G/Cloud synchronization.
    participant P120 as Manually triggers an outbound synchronization cycle to PythonAnywhere cloud.
    participant P121 as Cloud receiver endpoint for PythonAnywhere GCS to ingest companion telemetry.
    participant P122 as Cloud receiver endpoint for RPi 4 companion to report Pixhawk mission upload con
    participant P123 as Cloud receiver endpoint for PythonAnywhere GCS to ingest companion events.
    participant P124 as Returns network link health, active hotspot, and failover status.
    participant P125 as Lists configured mobile hotspot profiles with priorities (zero secrets).
    participant P126 as Configures or updates a mobile hotspot profile with priority.
    participant P127 as Deletes a configured hotspot profile.
    participant P128 as Validates an individual coordinate against geofence and safety invariants.
    participant P129 as Ingests versioned coordinate package, validates all coordinates independently on
    participant P130 as Returns the latest validated coordinate package.
    participant P131 as Resets local cell coverage tracker for a new sortie.
    participant P132 as Directly serve bundled JS/CSS Vite assets.
    participant P133 as Dedicated mobile-first Drone Core entry point.
    participant P134 as Returns local MAVLink telemetry, or falls back to cloud-synced companion data.
    participant P135 as Streams MJPEG feed from mounted smartphone or synthetic test generator.
    participant P136 as Lightweight health probe endpoint for hosting containers & PythonAnywhere.
    participant P137 as Generates an exhaustive audit of Pi 4 hardware, power, UART, RC, camera, and net
    participant P138 as Exports timestamped hardware diagnostic report to disk.
    participant P139 as Returns the current status of outbound 4G/Cloud synchronization.
    participant P140 as Manually triggers an outbound synchronization cycle to PythonAnywhere cloud.
    participant P141 as Cloud receiver endpoint for PythonAnywhere GCS to ingest companion telemetry.
    participant P142 as Cloud receiver endpoint for PythonAnywhere GCS to ingest companion events.
    participant P143 as Returns network link health, active hotspot, and failover status.
    participant P144 as Lists configured mobile hotspot profiles with priorities (zero secrets).
    participant P145 as Configures or updates a mobile hotspot profile with priority.
    participant P146 as Deletes a configured hotspot profile.
    participant P147 as Triggers an immediate network probe and OS reconnection attempt.
    participant P148 as Validates an individual coordinate against geofence and safety invariants.
    participant P149 as Ingests versioned coordinate package, validates all coordinates independently on
    participant P150 as Returns the latest validated coordinate package.
    participant P151 as Returns real-time local cell coverage matrix and scan metrics.
    participant P152 as Resets local cell coverage tracker for a new sortie.
    participant P153 as Directly serve bundled JS/CSS Vite assets.
    participant P154 as Synchronizes geofence limits with Pixhawk MAVLink parameters.
    participant P155 as Generates boundary-constrained reconnaissance path (boustrophedon / spiral).
    participant P156 as Validates candidate route against boundary geofence, altitude, and competition b
    participant P157 as Estimates flight duration and battery consumption for given waypoints or distanc
    participant P158 as Returns official ADDC 2026 competition stages and current progression.
    participant P159 as Returns detailed mission state, competition clock, and 4-digit code progress.
    participant P160 as Records Flight Marshal authorization before flight.
    participant P161 as Validates and uploads waypoint list to Pixhawk via MAVLink mission transfer prot
    participant P162 as Submits ground operative 2-digit puzzle solution to combine with aerial QR.
    participant P163 as Confirms physical intelligence cache unlocked by ground operative.
    participant P164 as Confirms intelligence package secured and triggers autonomous RTL.
    participant P165 as Operator abort triggering safe local RTL.
    participant P166 as Ingests live camera frames pushed from the mounted smartphone Drone Core interfa
    participant P167 as MJPEG streaming endpoint for GCS live camera preview.
    participant P168 as Generates an exhaustive audit of Pi 4 hardware, power, UART, RC, camera, and net
    participant P169 as Exports timestamped hardware diagnostic report to disk.
    participant P170 as Returns the current status of outbound 4G/Cloud synchronization.
    participant P171 as Cloud receiver endpoint to ingest companion event and audit records.
    participant P172 as Returns authoritative Raspberry Pi mobile hotspot, internet, and cloud sync stat
    participant P173 as Returns combined wireless communication and mobile hotspot network diagnostics f
    participant P174 as Provisions mobile hotspot credentials securely onto Raspberry Pi 4.     Passphr
    participant P175 as Triggers an immediate network probe and OS reconnection attempt.
    participant P176 as Lists configured mobile hotspot profiles with priorities (zero secrets exposed).
    participant P177 as Configures or updates a mobile hotspot profile with priority.
    participant P178 as Deletes a configured hotspot profile.
    participant P179 as Validates an individual coordinate against geofence and safety invariants.
    participant P180 as Ingests versioned coordinate package, validates all coordinates independently on
    participant P181 as Returns the latest validated coordinate package.
    participant P182 as Returns real-time local cell coverage matrix and scan metrics (100% offline).
    participant P183 as Georeferencer
    participant P184 as CameraIntrinsics3D
    participant P185 as CameraState
    participant P186 as GeorefHonestyLevel
    participant P187 as TimeSyncStatus
    participant P188 as TestPhase5MissionNavigation
    participant P189 as ObservationManager
    participant P190 as ================================================================================
    participant P191 as TestGeofenceFirstWorkflow
    participant P192 as TestCircleSearchMission
    participant P193 as ReconStage
    participant P194 as TestMissionExecutionValidation
    participant P195 as ================================================================================
    participant P196 as Coordinates the two-stage reconnaissance workflow between camera observation ing
    participant P197 as Validates parameters, saves original boundary, and generates coverage plan.
    participant P198 as Transitions into Stage A: Area Coverage.
    participant P199 as Ingests real-time flight position. Updates footprint on spatial grid.         C
    participant P200 as Registers visual observation into spatial grid and target manager.         IMPO
    participant P201 as Concludes Stage A (Area Coverage) and extracts ranked target candidates
    participant P202 as Initiates Stage B focused candidate inspection.
    participant P203 as Provides consolidated situational awareness payload for GCS.
    participant P204 as Ensures coordinate lies within the approved boundary.
    participant P205 as .setUp()
    participant P206 as Verify route validator strictly enforces the 300s ADDC competition deadline.
    participant P207 as .__init__()
    participant P208 as .setUp()
    participant P209 as .setUp()
    participant P210 as Unit Tests for Geofence-First Autonomous Search Workflow Compliant with Section
    participant P211 as Valid polygon strictly within circular geofence passes validation.
    participant P212 as Polygon with a vertex outside geofence boundary is rejected with clear error.
    participant P213 as Circular boundary within geofence passes validation without mutating radius.
    participant P214 as Circular boundary exceeding geofence perimeter is rejected with exact excess dis
    participant P215 as Verifies spherical surface area calculation for a known ~100m x 100m rectangle.
    participant P216 as System automatically selects optimal algorithm based on shape analysis without u
    participant P217 as Figure-8 or bow-tie self-intersecting polygon must be strictly rejected.
    participant P218 as Simple convex polygon with no self-intersections passes.
    participant P219 as Altitude must remain within 2.0m - 25.0m envelope.
    participant P220 as Validates MAVLink MISSION_COUNT, MISSION_ITEM_INT upload handshake and readback
    participant P221 as .setUp()
    participant P222 as Unit Tests for Circle Search Mission, Geofence Boundary Validation & ADDC Execut
    participant P223 as Circle strictly within 50m geofence passes validation.
    participant P224 as Circle reaching outside geofence returns clear validation error.
    participant P225 as Altitude > 25m is rejected with clear error.
    participant P226 as CoveragePlanner creates valid WGS84 coordinates compatible with FC.
    participant P227 as Mission engine configures and starts mission in GUIDED mode.
    participant P228 as Simulated Pixhawk handles MAVLink mission upload handshake.
    participant P229 as ================================================================================
    participant P230 as Validates autonomous scan path planning, circular sweeps, and 300s competition l
    participant P231 as Verify lawnmower sweep generation inside polygon boundaries.
    participant P232 as Verify multi-tier concentric circular scan rings for target inspection.
    P0->>+ P1: uses
    P1-->>- P0: return
    P1->>+ P0: uses
    P0-->>- P1: return
    P1->>+ P2: uses
    P2-->>- P1: return
    P2->>+ P3: uses
    P3-->>- P2: return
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
    P2->>+ P1: uses
    P1-->>- P2: return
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
    P2->>+ P43: uses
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
    P2->>+ P141: uses
    P141-->>- P2: return
    P2->>+ P142: uses
    P142-->>- P2: return
    P2->>+ P143: uses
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
    P2->>+ P150: uses
    P150-->>- P2: return
    P2->>+ P151: uses
    P151-->>- P2: return
    P2->>+ P152: uses
    P152-->>- P2: return
    P2->>+ P153: uses
    P153-->>- P2: return
    P2->>+ P154: uses
    P154-->>- P2: return
    P2->>+ P155: uses
    P155-->>- P2: return
    P2->>+ P156: uses
    P156-->>- P2: return
    P2->>+ P157: uses
    P157-->>- P2: return
    P2->>+ P158: uses
    P158-->>- P2: return
    P2->>+ P159: uses
    P159-->>- P2: return
    P2->>+ P160: uses
    P160-->>- P2: return
    P2->>+ P161: uses
    P161-->>- P2: return
    P2->>+ P162: uses
    P162-->>- P2: return
    P2->>+ P163: uses
    P163-->>- P2: return
    P2->>+ P164: uses
    P164-->>- P2: return
    P2->>+ P165: uses
    P165-->>- P2: return
    P2->>+ P166: uses
    P166-->>- P2: return
    P2->>+ P167: uses
    P167-->>- P2: return
    P2->>+ P168: uses
    P168-->>- P2: return
    P2->>+ P169: uses
    P169-->>- P2: return
    P2->>+ P170: uses
    P170-->>- P2: return
    P2->>+ P171: uses
    P171-->>- P2: return
    P2->>+ P172: uses
    P172-->>- P2: return
    P2->>+ P173: uses
    P173-->>- P2: return
    P2->>+ P174: uses
    P174-->>- P2: return
    P2->>+ P175: uses
    P175-->>- P2: return
    P2->>+ P176: uses
    P176-->>- P2: return
    P2->>+ P177: uses
    P177-->>- P2: return
    P2->>+ P178: uses
    P178-->>- P2: return
    P2->>+ P179: uses
    P179-->>- P2: return
    P2->>+ P180: uses
    P180-->>- P2: return
    P2->>+ P181: uses
    P181-->>- P2: return
    P2->>+ P182: uses
    P182-->>- P2: return
    P1->>+ P183: uses
    P183-->>- P1: return
    P1->>+ P184: uses
    P184-->>- P1: return
    P1->>+ P185: uses
    P185-->>- P1: return
    P1->>+ P186: uses
    P186-->>- P1: return
    P1->>+ P187: uses
    P187-->>- P1: return
    P0->>+ P16: uses
    P16-->>- P0: return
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
    P0->>+ P17: uses
    P17-->>- P0: return
    P0->>+ P18: uses
    P18-->>- P0: return
    P0->>+ P19: uses
    P19-->>- P0: return
    P0->>+ P20: uses
    P20-->>- P0: return
    P0->>+ P21: uses
    P21-->>- P0: return
    P0->>+ P22: uses
    P22-->>- P0: return
    P0->>+ P23: uses
    P23-->>- P0: return
    P0->>+ P24: uses
    P24-->>- P0: return
    P0->>+ P25: uses
    P25-->>- P0: return
    P0->>+ P26: uses
    P26-->>- P0: return
    P0->>+ P27: uses
    P27-->>- P0: return
    P0->>+ P28: uses
    P28-->>- P0: return
    P0->>+ P29: uses
    P29-->>- P0: return
    P0->>+ P30: uses
    P30-->>- P0: return
    P0->>+ P31: uses
    P31-->>- P0: return
    P0->>+ P32: uses
    P32-->>- P0: return
    P0->>+ P33: uses
    P33-->>- P0: return
    P0->>+ P34: uses
    P34-->>- P0: return
    P0->>+ P35: uses
    P35-->>- P0: return
    P0->>+ P36: uses
    P36-->>- P0: return
    P0->>+ P37: uses
    P37-->>- P0: return
    P0->>+ P38: uses
    P38-->>- P0: return
    P0->>+ P39: uses
    P39-->>- P0: return
    P0->>+ P40: uses
    P40-->>- P0: return
    P0->>+ P41: uses
    P41-->>- P0: return
    P0->>+ P42: uses
    P42-->>- P0: return
    P0->>+ P43: uses
    P43-->>- P0: return
    P0->>+ P44: uses
    P44-->>- P0: return
    P0->>+ P45: uses
    P45-->>- P0: return
    P0->>+ P193: uses
    P193-->>- P0: return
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
    P0->>+ P141: uses
    P141-->>- P0: return
    P0->>+ P142: uses
    P142-->>- P0: return
    P0->>+ P143: uses
    P143-->>- P0: return
    P0->>+ P144: uses
    P144-->>- P0: return
    P0->>+ P145: uses
    P145-->>- P0: return
    P0->>+ P146: uses
    P146-->>- P0: return
    P0->>+ P147: uses
    P147-->>- P0: return
    P0->>+ P148: uses
    P148-->>- P0: return
    P0->>+ P149: uses
    P149-->>- P0: return
    P0->>+ P150: uses
    P150-->>- P0: return
    P0->>+ P151: uses
    P151-->>- P0: return
    P0->>+ P152: uses
    P152-->>- P0: return
    P0->>+ P153: uses
    P153-->>- P0: return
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
    P0->>+ P154: uses
    P154-->>- P0: return
    P0->>+ P155: uses
    P155-->>- P0: return
    P0->>+ P156: uses
    P156-->>- P0: return
    P0->>+ P157: uses
    P157-->>- P0: return
    P0->>+ P158: uses
    P158-->>- P0: return
    P0->>+ P159: uses
    P159-->>- P0: return
    P0->>+ P160: uses
    P160-->>- P0: return
    P0->>+ P161: uses
    P161-->>- P0: return
    P0->>+ P162: uses
    P162-->>- P0: return
    P0->>+ P163: uses
    P163-->>- P0: return
    P0->>+ P164: uses
    P164-->>- P0: return
    P0->>+ P165: uses
    P165-->>- P0: return
    P0->>+ P166: uses
    P166-->>- P0: return
    P0->>+ P167: uses
    P167-->>- P0: return
    P0->>+ P168: uses
    P168-->>- P0: return
    P0->>+ P169: uses
    P169-->>- P0: return
    P0->>+ P170: uses
    P170-->>- P0: return
    P0->>+ P171: uses
    P171-->>- P0: return
    P0->>+ P172: uses
    P172-->>- P0: return
    P0->>+ P173: uses
    P173-->>- P0: return
    P0->>+ P174: uses
    P174-->>- P0: return
    P0->>+ P175: uses
    P175-->>- P0: return
    P0->>+ P176: uses
    P176-->>- P0: return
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
    P0->>+ P205: calls
    P205-->>- P0: return
    P0->>+ P206: uses
    P206-->>- P0: return
    P0->>+ P207: calls
    P207-->>- P0: return
    P0->>+ P208: calls
    P208-->>- P0: return
    P0->>+ P209: calls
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
    P0->>+ P218: uses
    P218-->>- P0: return
    P0->>+ P219: uses
    P219-->>- P0: return
    P0->>+ P220: uses
    P220-->>- P0: return
    P0->>+ P221: calls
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
```

## Connections by Relation

### calls
- [[.setUp()]] `INFERRED`
- [[.__init__()]] `INFERRED`
- [[.setUp()]] `INFERRED`
- [[.setUp()]] `INFERRED`
- [[.setUp()]] `INFERRED`

### contains
- [[coverage_planner.py]] `EXTRACTED`

### method
- [[.plan_circular_coverage()]] `EXTRACTED`
- [[.plan_polygon_coverage()]] `EXTRACTED`
- [[._build_full_flight_plan()]] `EXTRACTED`
- [[.compute_sensor_footprint()]] `EXTRACTED`
- [[._generate_boustrophedon_circle()]] `EXTRACTED`
- [[._generate_spiral_circle()]] `EXTRACTED`
- [[._generate_boustrophedon_polygon()]] `EXTRACTED`
- [[._shrink_polygon_metric()]] `EXTRACTED`
- [[.__init__()]] `EXTRACTED`

### rationale_for
- [[Mathematical trajectory planner generating boundary-constrained reconnaissance p]] `EXTRACTED`

### uses
- [[Dedicated mobile-first Drone Core entry point.]] `INFERRED`
- [[Resets local cell coverage tracker for a new sortie.]] `INFERRED`
- [[TestPhase5MissionNavigation]] `INFERRED`
- [[ObservationManager]] `INFERRED`
- [[================================================================================]] `INFERRED`
- [[TestGeofenceFirstWorkflow]] `INFERRED`
- [[TestCircleSearchMission]] `INFERRED`
- [[SKYCON System — Production Flask WSGI Application & Canonical REST API Hub Stan]] `INFERRED`
- [[Standardized response envelope across all API endpoints.]] `INFERRED`
- [[Atomically queues operator commands on SQLite WAL cloud backend for Pi retrieval]] `INFERRED`
- [[Executes a Pixhawk-verified uploaded mission after strict server-side pre-flight]] `INFERRED`
- [[Returns atomic execution state of a queued cloud command.]] `INFERRED`
- [[Returns local MAVLink telemetry, or falls back to cloud-synced SQLite data.]] `INFERRED`
- [[Streams MJPEG feed from mounted smartphone or synthetic test generator.]] `INFERRED`
- [[Returns real-time Pixhawk upload status reported back by Raspberry Pi 4.]] `INFERRED`
- [[Lightweight health probe endpoint for hosting containers & PythonAnywhere.]] `INFERRED`
- [[Generates an exhaustive audit of Pi 4 hardware, power, UART, RC, camera, and net]] `INFERRED`
- [[Exports timestamped hardware diagnostic report to disk.]] `INFERRED`
- [[Returns the current status of outbound 4G/Cloud synchronization.]] `INFERRED`
- [[Manually triggers an outbound synchronization cycle to PythonAnywhere cloud.]] `INFERRED`

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*