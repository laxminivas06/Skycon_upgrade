# CoveragePlanner

> God node · 196 connections · [backend\coverage_planner.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/coverage_planner.py#L100)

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
    participant P19 as Queues operator commands on cloud backend for retrieval by companion agent.
    participant P20 as Returns local MAVLink telemetry, or falls back to cloud-synced companion data.
    participant P21 as Streams MJPEG feed from mounted smartphone or synthetic test generator.
    participant P22 as Returns real-time Pixhawk upload status reported back by Raspberry Pi 4.
    participant P23 as Lightweight health probe endpoint for hosting containers & PythonAnywhere.
    participant P24 as Generates an exhaustive audit of Pi 4 hardware, power, UART, RC, camera, and net
    participant P25 as Returns the current status of outbound 4G/Cloud synchronization.
    participant P26 as Manually triggers an outbound synchronization cycle to PythonAnywhere cloud.
    participant P27 as Cloud receiver endpoint for PythonAnywhere GCS to ingest companion telemetry.
    participant P28 as Cloud receiver endpoint for RPi 4 companion to report Pixhawk mission upload con
    participant P29 as Cloud receiver endpoint for PythonAnywhere GCS to ingest companion events.
    participant P30 as Returns network link health, active hotspot, and failover status.
    participant P31 as Lists configured mobile hotspot profiles with priorities (zero secrets).
    participant P32 as Configures or updates a mobile hotspot profile with priority.
    participant P33 as Triggers an immediate network probe and OS reconnection attempt.
    participant P34 as Triggers an immediate network probe and OS reconnection attempt.
    participant P35 as Validates an individual coordinate against geofence and safety invariants.
    participant P36 as Ingests versioned coordinate package, validates all coordinates independently on
    participant P37 as Returns real-time local cell coverage matrix and scan metrics.
    participant P38 as Returns real-time local cell coverage matrix and scan metrics.
    participant P39 as Resets local cell coverage tracker for a new sortie.
    participant P40 as Directly serve bundled JS/CSS Vite assets.
    participant P41 as Dedicated mobile-first Drone Core entry point.
    participant P42 as SKYCON System — Unified Master Backend & Raspberry Pi 4 Companion Server Replac
    participant P43 as Thread-safe callback from MAVLinkMultiplexer when a valid MAVLink frame arrives.
    participant P44 as Broadcasts raw binary MAVLink frames to connected WebSockets.
    participant P45 as Broadcasts telemetry frames to connected WebSockets at 10 Hz.
    participant P46 as Health check endpoint for Render / Local watchdog.
    participant P47 as Returns Raspberry Pi 4 hardware metrics and telemetry status.
    participant P48 as Returns latest telemetry snapshot.
    participant P49 as Returns complete autopilot state and telemetry.
    participant P50 as Returns circular telemetry history buffer.
    participant P51 as RESET ALL: Completely clears previous mission session data in the backend:
    participant P52 as Synchronizes geofence limits with Pixhawk MAVLink parameters.
    participant P53 as Generates boundary-constrained reconnaissance path (boustrophedon / spiral).
    participant P54 as Validates candidate route against boundary geofence, altitude, and competition b
    participant P55 as Estimates flight duration and battery consumption for given waypoints or distanc
    participant P56 as Returns official ADDC 2026 competition stages and current progression.
    participant P57 as Returns detailed mission state, competition clock, and 4-digit code progress.
    participant P58 as Records Flight Marshal authorization before flight.
    participant P59 as Validates and uploads waypoint list to Pixhawk via MAVLink mission transfer prot
    participant P60 as Submits ground operative 2-digit puzzle solution to combine with aerial QR.
    participant P61 as Confirms physical intelligence cache unlocked by ground operative.
    participant P62 as Confirms intelligence package secured and triggers autonomous RTL.
    participant P63 as Operator abort triggering safe local RTL.
    participant P64 as Manually triggers an outbound synchronization cycle to PythonAnywhere cloud.
    participant P65 as MJPEG streaming endpoint for GCS live camera preview.
    participant P66 as Generates an exhaustive audit of Pi 4 hardware, power, UART, RC, camera, and net
    participant P67 as Exports timestamped hardware diagnostic report to disk.
    participant P68 as Returns the current status of outbound 4G/Cloud synchronization.
    participant P69 as Manually triggers an outbound synchronization cycle to PythonAnywhere cloud.
    participant P70 as Cloud receiver endpoint to ingest companion event and audit records.
    participant P71 as Returns authoritative Raspberry Pi mobile hotspot, internet, and cloud sync stat
    participant P72 as Returns combined wireless communication and mobile hotspot network diagnostics f
    participant P73 as Provisions mobile hotspot credentials securely onto Raspberry Pi 4.     Passphr
    participant P74 as Triggers an immediate network probe and OS reconnection attempt.
    participant P75 as Lists configured mobile hotspot profiles with priorities (zero secrets exposed).
    participant P76 as Configures or updates a mobile hotspot profile with priority.
    participant P77 as Deletes a configured hotspot profile.
    participant P78 as Validates an individual coordinate against geofence and safety invariants.
    participant P79 as Ingests versioned coordinate package, validates all coordinates independently on
    participant P80 as Returns the latest validated coordinate package.
    participant P81 as Returns real-time local cell coverage matrix and scan metrics (100% offline).
    participant P82 as Resets local cell coverage tracker for a new sortie.
    participant P83 as Standardized response envelope across all API endpoints.
    participant P84 as Queues operator commands on cloud backend for retrieval by companion agent.
    participant P85 as Returns local MAVLink telemetry, or falls back to cloud-synced companion data.
    participant P86 as Streams MJPEG feed from mounted smartphone or synthetic test generator.
    participant P87 as Returns real-time Pixhawk upload status reported back by Raspberry Pi 4.
    participant P88 as Lightweight health probe endpoint for hosting containers & PythonAnywhere.
    participant P89 as Generates an exhaustive audit of Pi 4 hardware, power, UART, RC, camera, and net
    participant P90 as Exports timestamped hardware diagnostic report to disk.
    participant P91 as Returns the current status of outbound 4G/Cloud synchronization.
    participant P92 as Manually triggers an outbound synchronization cycle to PythonAnywhere cloud.
    participant P93 as Cloud receiver endpoint for PythonAnywhere GCS to ingest companion telemetry.
    participant P94 as Cloud receiver endpoint for RPi 4 companion to report Pixhawk mission upload con
    participant P95 as Cloud receiver endpoint for PythonAnywhere GCS to ingest companion events.
    participant P96 as Returns network link health, active hotspot, and failover status.
    participant P97 as Lists configured mobile hotspot profiles with priorities (zero secrets).
    participant P98 as Configures or updates a mobile hotspot profile with priority.
    participant P99 as Deletes a configured hotspot profile.
    participant P100 as Validates an individual coordinate against geofence and safety invariants.
    participant P101 as Ingests versioned coordinate package, validates all coordinates independently on
    participant P102 as Returns the latest validated coordinate package.
    participant P103 as Resets local cell coverage tracker for a new sortie.
    participant P104 as Directly serve bundled JS/CSS Vite assets.
    participant P105 as Dedicated mobile-first Drone Core entry point.
    participant P106 as Returns local MAVLink telemetry, or falls back to cloud-synced companion data.
    participant P107 as Streams MJPEG feed from mounted smartphone or synthetic test generator.
    participant P108 as Lightweight health probe endpoint for hosting containers & PythonAnywhere.
    participant P109 as Generates an exhaustive audit of Pi 4 hardware, power, UART, RC, camera, and net
    participant P110 as Exports timestamped hardware diagnostic report to disk.
    participant P111 as Returns the current status of outbound 4G/Cloud synchronization.
    participant P112 as Manually triggers an outbound synchronization cycle to PythonAnywhere cloud.
    participant P113 as Cloud receiver endpoint for PythonAnywhere GCS to ingest companion telemetry.
    participant P114 as Cloud receiver endpoint for PythonAnywhere GCS to ingest companion events.
    participant P115 as Returns network link health, active hotspot, and failover status.
    participant P116 as Lists configured mobile hotspot profiles with priorities (zero secrets).
    participant P117 as Configures or updates a mobile hotspot profile with priority.
    participant P118 as Deletes a configured hotspot profile.
    participant P119 as Triggers an immediate network probe and OS reconnection attempt.
    participant P120 as Validates an individual coordinate against geofence and safety invariants.
    participant P121 as Ingests versioned coordinate package, validates all coordinates independently on
    participant P122 as Returns the latest validated coordinate package.
    participant P123 as Returns real-time local cell coverage matrix and scan metrics.
    participant P124 as Resets local cell coverage tracker for a new sortie.
    participant P125 as Directly serve bundled JS/CSS Vite assets.
    participant P126 as Synchronizes geofence limits with Pixhawk MAVLink parameters.
    participant P127 as Generates boundary-constrained reconnaissance path (boustrophedon / spiral).
    participant P128 as Validates candidate route against boundary geofence, altitude, and competition b
    participant P129 as Estimates flight duration and battery consumption for given waypoints or distanc
    participant P130 as Returns official ADDC 2026 competition stages and current progression.
    participant P131 as Returns detailed mission state, competition clock, and 4-digit code progress.
    participant P132 as Records Flight Marshal authorization before flight.
    participant P133 as Validates and uploads waypoint list to Pixhawk via MAVLink mission transfer prot
    participant P134 as Submits ground operative 2-digit puzzle solution to combine with aerial QR.
    participant P135 as Confirms physical intelligence cache unlocked by ground operative.
    participant P136 as Confirms intelligence package secured and triggers autonomous RTL.
    participant P137 as Operator abort triggering safe local RTL.
    participant P138 as Ingests live camera frames pushed from the mounted smartphone Drone Core interfa
    participant P139 as MJPEG streaming endpoint for GCS live camera preview.
    participant P140 as Generates an exhaustive audit of Pi 4 hardware, power, UART, RC, camera, and net
    participant P141 as Exports timestamped hardware diagnostic report to disk.
    participant P142 as Returns the current status of outbound 4G/Cloud synchronization.
    participant P143 as Cloud receiver endpoint to ingest companion event and audit records.
    participant P144 as Returns authoritative Raspberry Pi mobile hotspot, internet, and cloud sync stat
    participant P145 as Returns combined wireless communication and mobile hotspot network diagnostics f
    participant P146 as Provisions mobile hotspot credentials securely onto Raspberry Pi 4.     Passphr
    participant P147 as Triggers an immediate network probe and OS reconnection attempt.
    participant P148 as Lists configured mobile hotspot profiles with priorities (zero secrets exposed).
    participant P149 as Configures or updates a mobile hotspot profile with priority.
    participant P150 as Deletes a configured hotspot profile.
    participant P151 as Validates an individual coordinate against geofence and safety invariants.
    participant P152 as Ingests versioned coordinate package, validates all coordinates independently on
    participant P153 as Returns the latest validated coordinate package.
    participant P154 as Returns real-time local cell coverage matrix and scan metrics (100% offline).
    participant P155 as Georeferencer
    participant P156 as CameraIntrinsics3D
    participant P157 as CameraState
    participant P158 as TimeSyncStatus
    participant P159 as GeorefHonestyLevel
    participant P160 as TestPhase5MissionNavigation
    participant P161 as ObservationManager
    participant P162 as ================================================================================
    participant P163 as TestGeofenceFirstWorkflow
    participant P164 as TestCircleSearchMission
    participant P165 as ReconStage
    participant P166 as TestMissionExecutionValidation
    participant P167 as ================================================================================
    participant P168 as Coordinates the two-stage reconnaissance workflow between camera observation ing
    participant P169 as Validates parameters, saves original boundary, and generates coverage plan.
    participant P170 as Transitions into Stage A: Area Coverage.
    participant P171 as Ingests real-time flight position. Updates footprint on spatial grid.         C
    participant P172 as Registers visual observation into spatial grid and target manager.         IMPO
    participant P173 as Concludes Stage A (Area Coverage) and extracts ranked target candidates
    participant P174 as Initiates Stage B focused candidate inspection.
    participant P175 as Provides consolidated situational awareness payload for GCS.
    participant P176 as Ensures coordinate lies within the approved boundary.
    participant P177 as .setUp()
    participant P178 as Verify route validator strictly enforces the 300s ADDC competition deadline.
    participant P179 as .__init__()
    participant P180 as .setUp()
    participant P181 as .setUp()
    participant P182 as Unit Tests for Geofence-First Autonomous Search Workflow Compliant with Section
    participant P183 as Valid polygon strictly within circular geofence passes validation.
    participant P184 as Polygon with a vertex outside geofence boundary is rejected with clear error.
    participant P185 as Circular boundary within geofence passes validation without mutating radius.
    participant P186 as Circular boundary exceeding geofence perimeter is rejected with exact excess dis
    participant P187 as Verifies spherical surface area calculation for a known ~100m x 100m rectangle.
    participant P188 as System automatically selects optimal algorithm based on shape analysis without u
    participant P189 as Figure-8 or bow-tie self-intersecting polygon must be strictly rejected.
    participant P190 as Simple convex polygon with no self-intersections passes.
    participant P191 as Altitude must remain within 2.0m - 25.0m envelope.
    participant P192 as Validates MAVLink MISSION_COUNT, MISSION_ITEM_INT upload handshake and readback
    participant P193 as .setUp()
    participant P194 as Unit Tests for Circle Search Mission, Geofence Boundary Validation & ADDC Execut
    participant P195 as Circle strictly within 50m geofence passes validation.
    participant P196 as Circle reaching outside geofence returns clear validation error.
    participant P197 as Altitude > 25m is rejected with clear error.
    participant P198 as CoveragePlanner creates valid WGS84 coordinates compatible with FC.
    participant P199 as Mission engine configures and starts mission in GUIDED mode.
    participant P200 as Simulated Pixhawk handles MAVLink mission upload handshake.
    participant P201 as ================================================================================
    participant P202 as Validates autonomous scan path planning, circular sweeps, and 300s competition l
    participant P203 as Verify lawnmower sweep generation inside polygon boundaries.
    participant P204 as Verify multi-tier concentric circular scan rings for target inspection.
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
    P0->>+ P16: uses
    P16-->>- P0: return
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
    P0->>+ P165: uses
    P165-->>- P0: return
    P0->>+ P42: uses
    P42-->>- P0: return
    P0->>+ P43: uses
    P43-->>- P0: return
    P0->>+ P44: uses
    P44-->>- P0: return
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
    P0->>+ P154: uses
    P154-->>- P0: return
    P0->>+ P177: calls
    P177-->>- P0: return
    P0->>+ P178: uses
    P178-->>- P0: return
    P0->>+ P179: calls
    P179-->>- P0: return
    P0->>+ P180: calls
    P180-->>- P0: return
    P0->>+ P181: calls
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
    P0->>+ P193: calls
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
- [[Queues operator commands on cloud backend for retrieval by companion agent.]] `INFERRED`
- [[Returns local MAVLink telemetry, or falls back to cloud-synced companion data.]] `INFERRED`
- [[Streams MJPEG feed from mounted smartphone or synthetic test generator.]] `INFERRED`
- [[Returns real-time Pixhawk upload status reported back by Raspberry Pi 4.]] `INFERRED`
- [[Lightweight health probe endpoint for hosting containers & PythonAnywhere.]] `INFERRED`
- [[Generates an exhaustive audit of Pi 4 hardware, power, UART, RC, camera, and net]] `INFERRED`
- [[Returns the current status of outbound 4G/Cloud synchronization.]] `INFERRED`
- [[Manually triggers an outbound synchronization cycle to PythonAnywhere cloud.]] `INFERRED`
- [[Cloud receiver endpoint for PythonAnywhere GCS to ingest companion telemetry.]] `INFERRED`
- [[Cloud receiver endpoint for RPi 4 companion to report Pixhawk mission upload con]] `INFERRED`
- [[Cloud receiver endpoint for PythonAnywhere GCS to ingest companion events.]] `INFERRED`

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*