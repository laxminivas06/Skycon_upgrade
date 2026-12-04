# CameraState

> God node · 121 connections · [backend\stream_capture.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/stream_capture.py#L64)

## Call Trace Diagram

```mermaid
sequenceDiagram
    participant P0 as CameraState
    participant P1 as CapturedFrame
    participant P2 as SmartphoneStreamPipeline
    participant P3 as CompanionVisionNode
    participant P4 as TestPhase4VisionPerception
    participant P5 as Verifies canonical REST endpoints for camera, QR, timesync, and mapping.
    participant P6 as ================================================================================
    participant P7 as Verifies camera states and bounded drop-oldest buffer behavior.
    participant P8 as Verifies brightness, contrast, and Laplacian blur detection.
    participant P9 as Verifies corrupted or non-image payloads are safely rejected without crashing.
    participant P10 as Verifies strict validation of exactly two decimal digits (^\\d{2}$).
    participant P11 as Verifies temporal multi-frame confirmation requiring 3 frames.
    participant P12 as Verifies candidate expires if observations stall before confirmation.
    participant P13 as Verifies multi-clock mapping between phone capture, companion mono, and Pixhawk
    participant P14 as Verifies 3D ground projection, attitude compensation, and honest quality tiers.
    participant P15 as Verifies explicit separation of Layer A (Coverage), Layer B (Obstacles), and Lay
    participant P16 as Verifies candidate QR or disqualified payload does NOT trigger RTL.
    participant P17 as SKYCON Compatibility Shim: drone_core Redirects all legacy imports to the unifi
    participant P18 as Gracefully halts all child threads, capture devices, and communication ports.
    participant P19 as _MockMavlinkConsts
    participant P20 as _MockMavutil
    participant P21 as Production Onboard Vision & Georeferencing Service (companion_vision_node.py) M
    participant P22 as Unified onboard companion computer service orchestrating edge vision,     dynam
    participant P23 as Starts MAVLink listener, video ingest pipeline, and processing loops.
    participant P24 as Connects to Pixhawk TELEM1 via pymavlink and starts background telemetry thread.
    participant P25 as Dispatches MAV_CMD_SET_MESSAGE_INTERVAL to request high-rate streaming.
    participant P26 as Continuously reads incoming MAVLink packets and feeds the sync buffer.
    participant P27 as Pushes baseline flight telemetry states into sync buffer for bench test executio
    participant P28 as Switches reconnaissance lifecycle stage (STAGE_A vs STAGE_B).
    participant P29 as Enables or disables automatic braking on detection.
    participant P30 as Returns comprehensive companion node health and status metrics.
    participant P31 as Processes a single video frame:         1. Time-synchronized telemetry lookup a
    participant P32 as Posts detection JSON to GCS backend REST endpoint with non-blocking timeout.
    participant P33 as Continuous production processing loop.
    participant P34 as .__init__()
    participant P35 as .test_01_camera_lifecycle_and_freshest_frame_buffer()
    participant P36 as .test_03_invalid_and_corrupted_frame_rejection()
    participant P37 as SmartphoneCameraConfig
    participant P38 as TestMilestone2EdgeVisionAndGeoreferencing
    participant P39 as Verifies full CompanionVisionNode processing loop with synthetic video and mock
    participant P40 as StreamSourceType
    participant P41 as FrameQualityMetrics
    participant P42 as Comprehensive Automated Verification Test Suite for Milestone 2 Edge Vision, Ge
    participant P43 as Vector 1: Target at exact optical center with nadir attitude gives zero displace
    participant P44 as Vector 2: Target at (829.77, 218.69) with yaw=0° gives dN=1.00m, dE=1.00m.
    participant P45 as Vector 3: Pitch=-10° with yaw=90° compensates for forward tilt.
    participant P46 as Verifies circular heading interpolation across North.
    participant P47 as Verifies atomic .tmp serialization and SHA-256 validation.
    participant P48 as Returns comprehensive real-time streaming diagnostics.
    participant P49 as .test_companion_vision_node_pipeline_execution()
    participant P50 as ._capture_worker_loop()
    participant P51 as CapturedFrame
    participant P52 as ================================================================================
    participant P53 as Authoritative camera connection and operational lifecycle states.
    participant P54 as Quantitative frame quality and exposure evaluation metrics.
    participant P55 as Evaluates brightness, contrast, and Laplacian blur variance of a frame.     Lig
    participant P56 as Optical and transport configuration for drone-mounted iPhone camera.
    participant P57 as High-throughput, minimal-latency video ingest pipeline specifically adapted
    participant P58 as Starts video ingest worker and watchdog threads.
    participant P59 as Determines stream ingestion strategy from configuration.
    participant P60 as Initializes OpenCV VideoCapture for network stream or V4L2 device.
    participant P61 as Continuous frame acquisition loop running on dedicated worker thread.
    participant P62 as Stores newest frame into 1-slot freshest buffer under lock, dropping stale frame
    participant P63 as External ingest point: pushes a numpy array frame (e.g. from local WebRTC / Open
    participant P64 as Ingests compressed frame bytes (JPEG/PNG) pushed from iPhone browser over WebSoc
    participant P65 as Applies 90/180/270 degree rotation according to physical phone mount angle.
    participant P66 as Monitors stream vitality; automatically triggers reconnect or degraded state if
    participant P67 as Safely recycles VideoCapture and re-establishes stream connection.
    participant P68 as Returns and consumes the freshest captured frame without waiting.
    participant P69 as Non-destructive peek at the latest captured frame.
    participant P70 as Generates synthetic downward ground reconnaissance frame for bench tests.
    participant P71 as Gracefully halts worker and watchdog threads, releases capture handles.
    participant P72 as Dedicated mobile-first Drone Core entry point.
    participant P73 as SKYCON System — Production Flask WSGI Application & Canonical REST API Hub Stan
    participant P74 as Standardized response envelope across all API endpoints.
    participant P75 as Atomically queues operator commands on SQLite WAL cloud backend for Pi retrieval
    participant P76 as Executes a Pixhawk-verified uploaded mission after strict server-side pre-flight
    participant P77 as Returns atomic execution state of a queued cloud command.
    participant P78 as Returns local MAVLink telemetry, or falls back to cloud-synced SQLite data.
    participant P79 as Streams MJPEG feed from mounted smartphone or synthetic test generator.
    participant P80 as Returns real-time Pixhawk upload status reported back by Raspberry Pi 4.
    participant P81 as Lightweight health probe endpoint for hosting containers & PythonAnywhere.
    participant P82 as Generates an exhaustive audit of Pi 4 hardware, power, UART, RC, camera, and net
    participant P83 as Exports timestamped hardware diagnostic report to disk.
    participant P84 as Returns the current status of outbound 4G/Cloud synchronization.
    participant P85 as Manually triggers an outbound synchronization cycle to PythonAnywhere cloud.
    participant P86 as Cloud receiver endpoint for PythonAnywhere GCS to ingest companion telemetry.
    participant P87 as Cloud receiver endpoint for RPi 4 companion to report Pixhawk mission upload con
    participant P88 as Cloud receiver endpoint for RPi 4 companion to report command execution results.
    participant P89 as Cloud receiver endpoint for PythonAnywhere GCS to ingest companion events.
    participant P90 as Returns network link health, active hotspot, and failover status.
    participant P91 as Lists configured mobile hotspot profiles with priorities (zero secrets).
    participant P92 as Configures or updates a mobile hotspot profile with priority.
    participant P93 as Deletes a configured hotspot profile.
    participant P94 as Triggers an immediate network probe and OS reconnection attempt.
    participant P95 as Validates an individual coordinate against geofence and safety invariants.
    participant P96 as Ingests versioned coordinate package, validates all coordinates independently on
    participant P97 as Returns the latest validated coordinate package.
    participant P98 as Returns real-time local cell coverage matrix and scan metrics.
    participant P99 as Resets local cell coverage tracker for a new sortie.
    participant P100 as Directly serve bundled JS/CSS Vite assets.
    participant P101 as Dedicated mobile-first Drone Core entry point.
    participant P102 as Standardized response envelope across all API endpoints.
    participant P103 as Queues operator commands on cloud backend for retrieval by companion agent.
    participant P104 as Returns local MAVLink telemetry, or falls back to cloud-synced companion data.
    participant P105 as Streams MJPEG feed from mounted smartphone or synthetic test generator.
    participant P106 as Returns real-time Pixhawk upload status reported back by Raspberry Pi 4.
    participant P107 as Lightweight health probe endpoint for hosting containers & PythonAnywhere.
    participant P108 as Generates an exhaustive audit of Pi 4 hardware, power, UART, RC, camera, and net
    participant P109 as Returns the current status of outbound 4G/Cloud synchronization.
    participant P110 as Manually triggers an outbound synchronization cycle to PythonAnywhere cloud.
    participant P111 as Cloud receiver endpoint for PythonAnywhere GCS to ingest companion telemetry.
    participant P112 as Cloud receiver endpoint for RPi 4 companion to report Pixhawk mission upload con
    participant P113 as Cloud receiver endpoint for PythonAnywhere GCS to ingest companion events.
    participant P114 as Returns network link health, active hotspot, and failover status.
    participant P115 as Lists configured mobile hotspot profiles with priorities (zero secrets).
    participant P116 as Configures or updates a mobile hotspot profile with priority.
    participant P117 as Triggers an immediate network probe and OS reconnection attempt.
    participant P118 as Triggers an immediate network probe and OS reconnection attempt.
    participant P119 as Validates an individual coordinate against geofence and safety invariants.
    participant P120 as Ingests versioned coordinate package, validates all coordinates independently on
    participant P121 as Returns real-time local cell coverage matrix and scan metrics.
    participant P122 as Returns real-time local cell coverage matrix and scan metrics.
    participant P123 as Resets local cell coverage tracker for a new sortie.
    participant P124 as Directly serve bundled JS/CSS Vite assets.
    participant P125 as Dedicated mobile-first Drone Core entry point.
    participant P126 as Standardized response envelope across all API endpoints.
    participant P127 as Queues operator commands on cloud backend for retrieval by companion agent.
    participant P128 as Returns local MAVLink telemetry, or falls back to cloud-synced companion data.
    participant P129 as Streams MJPEG feed from mounted smartphone or synthetic test generator.
    participant P130 as Returns real-time Pixhawk upload status reported back by Raspberry Pi 4.
    participant P131 as Lightweight health probe endpoint for hosting containers & PythonAnywhere.
    participant P132 as Generates an exhaustive audit of Pi 4 hardware, power, UART, RC, camera, and net
    participant P133 as Exports timestamped hardware diagnostic report to disk.
    participant P134 as Returns the current status of outbound 4G/Cloud synchronization.
    participant P135 as Manually triggers an outbound synchronization cycle to PythonAnywhere cloud.
    participant P136 as Cloud receiver endpoint for PythonAnywhere GCS to ingest companion telemetry.
    participant P137 as Cloud receiver endpoint for RPi 4 companion to report Pixhawk mission upload con
    participant P138 as Cloud receiver endpoint for PythonAnywhere GCS to ingest companion events.
    participant P139 as Returns network link health, active hotspot, and failover status.
    participant P140 as Lists configured mobile hotspot profiles with priorities (zero secrets).
    participant P141 as Configures or updates a mobile hotspot profile with priority.
    participant P142 as Deletes a configured hotspot profile.
    participant P143 as Validates an individual coordinate against geofence and safety invariants.
    participant P144 as Ingests versioned coordinate package, validates all coordinates independently on
    participant P145 as Returns the latest validated coordinate package.
    participant P146 as Resets local cell coverage tracker for a new sortie.
    participant P147 as Directly serve bundled JS/CSS Vite assets.
    participant P148 as Dedicated mobile-first Drone Core entry point.
    participant P149 as Returns local MAVLink telemetry, or falls back to cloud-synced companion data.
    participant P150 as Streams MJPEG feed from mounted smartphone or synthetic test generator.
    participant P151 as Lightweight health probe endpoint for hosting containers & PythonAnywhere.
    participant P152 as Generates an exhaustive audit of Pi 4 hardware, power, UART, RC, camera, and net
    participant P153 as Exports timestamped hardware diagnostic report to disk.
    participant P154 as Returns the current status of outbound 4G/Cloud synchronization.
    participant P155 as Manually triggers an outbound synchronization cycle to PythonAnywhere cloud.
    participant P156 as Cloud receiver endpoint for PythonAnywhere GCS to ingest companion telemetry.
    participant P157 as Cloud receiver endpoint for PythonAnywhere GCS to ingest companion events.
    participant P158 as Returns network link health, active hotspot, and failover status.
    participant P159 as Lists configured mobile hotspot profiles with priorities (zero secrets).
    participant P160 as Configures or updates a mobile hotspot profile with priority.
    participant P161 as Deletes a configured hotspot profile.
    participant P162 as Triggers an immediate network probe and OS reconnection attempt.
    participant P163 as Validates an individual coordinate against geofence and safety invariants.
    participant P164 as Ingests versioned coordinate package, validates all coordinates independently on
    participant P165 as Returns the latest validated coordinate package.
    participant P166 as Returns real-time local cell coverage matrix and scan metrics.
    participant P167 as Resets local cell coverage tracker for a new sortie.
    participant P168 as Directly serve bundled JS/CSS Vite assets.
    participant P169 as TestCameraPipelineValidation
    participant P170 as Verify that oldest frames are dropped to ensure zero image backlog.
    participant P171 as ================================================================================
    participant P172 as Validates iPhone Safari PWA camera capture, freshness buffering, and MJPEG endpo
    participant P173 as Verify camera stream capture reports structured stats and state.
    participant P174 as Verify POST /api/camera/frame ingests JPEG bytes and updates frame timestamp.
    P0->>+ P1: uses
    P1-->>- P0: return
    P1->>+ P0: uses
    P0-->>- P1: return
    P1->>+ P2: uses
    P2-->>- P1: return
    P2->>+ P1: uses
    P1-->>- P2: return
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
    P2->>+ P34: calls
    P34-->>- P2: return
    P2->>+ P35: calls
    P35-->>- P2: return
    P2->>+ P36: calls
    P36-->>- P2: return
    P1->>+ P3: uses
    P3-->>- P1: return
    P1->>+ P37: uses
    P37-->>- P1: return
    P1->>+ P38: uses
    P38-->>- P1: return
    P1->>+ P39: uses
    P39-->>- P1: return
    P1->>+ P18: uses
    P18-->>- P1: return
    P1->>+ P19: uses
    P19-->>- P1: return
    P1->>+ P20: uses
    P20-->>- P1: return
    P1->>+ P21: uses
    P21-->>- P1: return
    P1->>+ P22: uses
    P22-->>- P1: return
    P1->>+ P23: uses
    P23-->>- P1: return
    P1->>+ P24: uses
    P24-->>- P1: return
    P1->>+ P25: uses
    P25-->>- P1: return
    P1->>+ P26: uses
    P26-->>- P1: return
    P1->>+ P27: uses
    P27-->>- P1: return
    P1->>+ P28: uses
    P28-->>- P1: return
    P1->>+ P29: uses
    P29-->>- P1: return
    P1->>+ P30: uses
    P30-->>- P1: return
    P1->>+ P31: uses
    P31-->>- P1: return
    P1->>+ P32: uses
    P32-->>- P1: return
    P1->>+ P33: uses
    P33-->>- P1: return
    P1->>+ P40: uses
    P40-->>- P1: return
    P1->>+ P41: uses
    P41-->>- P1: return
    P1->>+ P42: uses
    P42-->>- P1: return
    P1->>+ P43: uses
    P43-->>- P1: return
    P1->>+ P44: uses
    P44-->>- P1: return
    P1->>+ P45: uses
    P45-->>- P1: return
    P1->>+ P46: uses
    P46-->>- P1: return
    P1->>+ P47: uses
    P47-->>- P1: return
    P1->>+ P48: uses
    P48-->>- P1: return
    P1->>+ P49: calls
    P49-->>- P1: return
    P1->>+ P50: calls
    P50-->>- P1: return
    P1->>+ P51: uses
    P51-->>- P1: return
    P1->>+ P52: uses
    P52-->>- P1: return
    P1->>+ P53: uses
    P53-->>- P1: return
    P1->>+ P54: uses
    P54-->>- P1: return
    P1->>+ P55: uses
    P55-->>- P1: return
    P1->>+ P56: uses
    P56-->>- P1: return
    P1->>+ P57: uses
    P57-->>- P1: return
    P1->>+ P58: uses
    P58-->>- P1: return
    P1->>+ P59: uses
    P59-->>- P1: return
    P1->>+ P60: uses
    P60-->>- P1: return
    P1->>+ P61: uses
    P61-->>- P1: return
    P1->>+ P62: uses
    P62-->>- P1: return
    P1->>+ P63: uses
    P63-->>- P1: return
    P1->>+ P64: uses
    P64-->>- P1: return
    P1->>+ P65: uses
    P65-->>- P1: return
    P1->>+ P66: uses
    P66-->>- P1: return
    P1->>+ P67: uses
    P67-->>- P1: return
    P1->>+ P68: uses
    P68-->>- P1: return
    P1->>+ P69: uses
    P69-->>- P1: return
    P1->>+ P70: uses
    P70-->>- P1: return
    P1->>+ P71: uses
    P71-->>- P1: return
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
```

## Connections by Relation

### contains
- [[stream_capture.py]] `EXTRACTED`

### inherits
- [[str]] `EXTRACTED`
- [[Enum]] `EXTRACTED`

### rationale_for
- [[Authoritative camera connection and operational lifecycle states.]] `EXTRACTED`

### uses
- [[CapturedFrame]] `INFERRED`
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
- [[SKYCON System — Production Flask WSGI Application & Canonical REST API Hub Stan]] `INFERRED`
- [[Standardized response envelope across all API endpoints.]] `INFERRED`
- [[Atomically queues operator commands on SQLite WAL cloud backend for Pi retrieval]] `INFERRED`
- [[Executes a Pixhawk-verified uploaded mission after strict server-side pre-flight]] `INFERRED`
- [[Returns atomic execution state of a queued cloud command.]] `INFERRED`

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*