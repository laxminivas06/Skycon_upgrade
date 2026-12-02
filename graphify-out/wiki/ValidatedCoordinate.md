# ValidatedCoordinate

> God node · 109 connections · [backend\coordinate_validator.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/coordinate_validator.py#L58)

## Call Trace Diagram

```mermaid
sequenceDiagram
    participant P0 as ValidatedCoordinate
    participant P1 as CoordinatePackage
    participant P2 as CoordinateQualityState
    participant P3 as TestHybridConnectivityAndAutonomy
    participant P4 as Resets local cell coverage tracker for a new sortie.
    participant P5 as RouteValidator
    participant P6 as Verifies Flask endpoints (PythonAnywhere WSGI compatibility) respond cleanly.
    participant P7 as CoordinatePackageManager
    participant P8 as ================================================================================
    participant P9 as Exhaustive test suite for hybrid online/offline UAV autonomy and failover.
    participant P10 as Verifies multi-hotspot profiles are strictly sorted by priority (1=Primary, 2=Se
    participant P11 as Verifies passwords are never returned in get_status(), API endpoints, or seriali
    participant P12 as Verifies that when primary hotspot fails, watchdog sequentially advances to seco
    participant P13 as Verifies that failover continues to backup and cleanly wraps back to primary if
    participant P14 as Verifies that while connected to secondary, stability period prevents rapid thra
    participant P15 as Verifies that a valid coordinate within geofence and envelope receives HIGH_CONF
    participant P16 as Verifies that (0.0, 0.0) Null Island coordinates are strictly REJECTED.
    participant P17 as Verifies coordinates with latitude > 90 or longitude > 180 are REJECTED.
    participant P18 as Verifies targets outside configured maximum geofence radius are REJECTED.
    participant P19 as Verifies altitude below 5.0m AGL or above 25.0m AGL is REJECTED.
    participant P20 as Verifies coordinates older than max age (30s) are REJECTED.
    participant P21 as Verifies that a visual candidate with < 3 frames is quarantined as UNVERIFIED /
    participant P22 as Verifies that coordinate packages compute deterministic SHA-256 and validate cle
    participant P23 as Verifies that a coordinate package with an altered coordinate or mismatched chec
    participant P24 as Verifies valid coordinate packages convert to ArduCopter MISSION_ITEM_INT comman
    participant P25 as Verifies local 2D grid matrix marks visited cells based on camera footprint with
    participant P26 as Verifies coverage tracker cleanly resets all cells for a new sortie.
    participant P27 as Verifies that when internet is severed, companion continues mission and spools o
    participant P28 as Verifies FastAPI endpoints for hotspot management, coordinate validation, and co
    participant P29 as SKYCON System — Unified Master Backend & Raspberry Pi 4 Companion Server Replac
    participant P30 as Thread-safe callback from MAVLinkMultiplexer when a valid MAVLink frame arrives.
    participant P31 as Broadcasts raw binary MAVLink frames to connected WebSockets.
    participant P32 as Broadcasts telemetry frames to connected WebSockets at 10 Hz.
    participant P33 as Health check endpoint for Render / Local watchdog.
    participant P34 as Returns Raspberry Pi 4 hardware metrics and telemetry status.
    participant P35 as Returns latest telemetry snapshot.
    participant P36 as Returns complete autopilot state and telemetry.
    participant P37 as Returns circular telemetry history buffer.
    participant P38 as RESET ALL: Completely clears previous mission session data in the backend:
    participant P39 as Synchronizes geofence limits with Pixhawk MAVLink parameters.
    participant P40 as Generates boundary-constrained reconnaissance path (boustrophedon / spiral).
    participant P41 as Validates candidate route against boundary geofence, altitude, and competition b
    participant P42 as Estimates flight duration and battery consumption for given waypoints or distanc
    participant P43 as Returns official ADDC 2026 competition stages and current progression.
    participant P44 as Returns detailed mission state, competition clock, and 4-digit code progress.
    participant P45 as Records Flight Marshal authorization before flight.
    participant P46 as Validates and uploads waypoint list to Pixhawk via MAVLink mission transfer prot
    participant P47 as Submits ground operative 2-digit puzzle solution to combine with aerial QR.
    participant P48 as Confirms physical intelligence cache unlocked by ground operative.
    participant P49 as Confirms intelligence package secured and triggers autonomous RTL.
    participant P50 as Operator abort triggering safe local RTL.
    participant P51 as Manually triggers an outbound synchronization cycle to PythonAnywhere cloud.
    participant P52 as MJPEG streaming endpoint for GCS live camera preview.
    participant P53 as Generates an exhaustive audit of Pi 4 hardware, power, UART, RC, camera, and net
    participant P54 as Exports timestamped hardware diagnostic report to disk.
    participant P55 as Returns the current status of outbound 4G/Cloud synchronization.
    participant P56 as Manually triggers an outbound synchronization cycle to PythonAnywhere cloud.
    participant P57 as Cloud receiver endpoint to ingest companion event and audit records.
    participant P58 as Returns authoritative Raspberry Pi mobile hotspot, internet, and cloud sync stat
    participant P59 as Returns combined wireless communication and mobile hotspot network diagnostics f
    participant P60 as Provisions mobile hotspot credentials securely onto Raspberry Pi 4.     Passphr
    participant P61 as Triggers an immediate network probe and OS reconnection attempt.
    participant P62 as Lists configured mobile hotspot profiles with priorities (zero secrets exposed).
    participant P63 as Configures or updates a mobile hotspot profile with priority.
    participant P64 as Deletes a configured hotspot profile.
    participant P65 as Validates an individual coordinate against geofence and safety invariants.
    participant P66 as Ingests versioned coordinate package, validates all coordinates independently on
    participant P67 as Returns the latest validated coordinate package.
    participant P68 as Returns real-time local cell coverage matrix and scan metrics (100% offline).
    participant P69 as Resets local cell coverage tracker for a new sortie.
    participant P70 as Atomically saves package to SimpleJsonStore.
    participant P71 as Synchronizes geofence limits with Pixhawk MAVLink parameters.
    participant P72 as Generates boundary-constrained reconnaissance path (boustrophedon / spiral).
    participant P73 as Validates candidate route against boundary geofence, altitude, and competition b
    participant P74 as Estimates flight duration and battery consumption for given waypoints or distanc
    participant P75 as Returns official ADDC 2026 competition stages and current progression.
    participant P76 as Returns detailed mission state, competition clock, and 4-digit code progress.
    participant P77 as Records Flight Marshal authorization before flight.
    participant P78 as Validates and uploads waypoint list to Pixhawk via MAVLink mission transfer prot
    participant P79 as Submits ground operative 2-digit puzzle solution to combine with aerial QR.
    participant P80 as Confirms physical intelligence cache unlocked by ground operative.
    participant P81 as Confirms intelligence package secured and triggers autonomous RTL.
    participant P82 as Operator abort triggering safe local RTL.
    participant P83 as Ingests live camera frames pushed from the mounted smartphone Drone Core interfa
    participant P84 as MJPEG streaming endpoint for GCS live camera preview.
    participant P85 as Generates an exhaustive audit of Pi 4 hardware, power, UART, RC, camera, and net
    participant P86 as Exports timestamped hardware diagnostic report to disk.
    participant P87 as Returns the current status of outbound 4G/Cloud synchronization.
    participant P88 as Cloud receiver endpoint to ingest companion event and audit records.
    participant P89 as Returns authoritative Raspberry Pi mobile hotspot, internet, and cloud sync stat
    participant P90 as Returns combined wireless communication and mobile hotspot network diagnostics f
    participant P91 as Provisions mobile hotspot credentials securely onto Raspberry Pi 4.     Passphr
    participant P92 as Triggers an immediate network probe and OS reconnection attempt.
    participant P93 as Lists configured mobile hotspot profiles with priorities (zero secrets exposed).
    participant P94 as Configures or updates a mobile hotspot profile with priority.
    participant P95 as Deletes a configured hotspot profile.
    participant P96 as Validates an individual coordinate against geofence and safety invariants.
    participant P97 as Ingests versioned coordinate package, validates all coordinates independently on
    participant P98 as Returns the latest validated coordinate package.
    participant P99 as Returns real-time local cell coverage matrix and scan metrics (100% offline).
    participant P100 as ================================================================================
    participant P101 as Standardized versioned container transporting validated navigation targets
    participant P102 as Computes deterministic SHA-256 hash of coordinates and metadata.
    participant P103 as Manages receipt, validation, persistence, and Pixhawk upload of versioned coordi
    participant P104 as Creates a signed, versioned coordinate package.
    participant P105 as Ingests an external coordinate package (e.g. from PythonAnywhere cloud heatmap),
    participant P106 as Translates validated coordinates into ArduCopter MAVLink MISSION_ITEM_INT items.
    participant P107 as ValidationDecision
    participant P108 as .receive_and_validate_package()
    participant P109 as .create_package()
    participant P110 as .validate_coordinate()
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
    P1->>+ P107: uses
    P107-->>- P1: return
    P1->>+ P3: uses
    P3-->>- P1: return
    P1->>+ P4: uses
    P4-->>- P1: return
    P1->>+ P6: uses
    P6-->>- P1: return
    P1->>+ P108: calls
    P108-->>- P1: return
    P1->>+ P109: calls
    P109-->>- P1: return
    P1->>+ P8: uses
    P8-->>- P1: return
    P1->>+ P9: uses
    P9-->>- P1: return
    P1->>+ P10: uses
    P10-->>- P1: return
    P1->>+ P11: uses
    P11-->>- P1: return
    P1->>+ P12: uses
    P12-->>- P1: return
    P1->>+ P13: uses
    P13-->>- P1: return
    P1->>+ P14: uses
    P14-->>- P1: return
    P1->>+ P15: uses
    P15-->>- P1: return
    P1->>+ P16: uses
    P16-->>- P1: return
    P1->>+ P17: uses
    P17-->>- P1: return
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
    P1->>+ P34: uses
    P34-->>- P1: return
    P1->>+ P35: uses
    P35-->>- P1: return
    P1->>+ P36: uses
    P36-->>- P1: return
    P1->>+ P37: uses
    P37-->>- P1: return
    P1->>+ P38: uses
    P38-->>- P1: return
    P1->>+ P39: uses
    P39-->>- P1: return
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
    P1->>+ P49: uses
    P49-->>- P1: return
    P1->>+ P50: uses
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
    P1->>+ P71: uses
    P71-->>- P1: return
    P1->>+ P72: uses
    P72-->>- P1: return
    P1->>+ P73: uses
    P73-->>- P1: return
    P1->>+ P74: uses
    P74-->>- P1: return
    P1->>+ P75: uses
    P75-->>- P1: return
    P1->>+ P76: uses
    P76-->>- P1: return
    P1->>+ P77: uses
    P77-->>- P1: return
    P1->>+ P78: uses
    P78-->>- P1: return
    P1->>+ P79: uses
    P79-->>- P1: return
    P1->>+ P80: uses
    P80-->>- P1: return
    P1->>+ P81: uses
    P81-->>- P1: return
    P1->>+ P82: uses
    P82-->>- P1: return
    P1->>+ P83: uses
    P83-->>- P1: return
    P1->>+ P84: uses
    P84-->>- P1: return
    P1->>+ P85: uses
    P85-->>- P1: return
    P1->>+ P86: uses
    P86-->>- P1: return
    P1->>+ P87: uses
    P87-->>- P1: return
    P1->>+ P88: uses
    P88-->>- P1: return
    P1->>+ P89: uses
    P89-->>- P1: return
    P1->>+ P90: uses
    P90-->>- P1: return
    P1->>+ P91: uses
    P91-->>- P1: return
    P1->>+ P92: uses
    P92-->>- P1: return
    P1->>+ P93: uses
    P93-->>- P1: return
    P1->>+ P94: uses
    P94-->>- P1: return
    P1->>+ P95: uses
    P95-->>- P1: return
    P1->>+ P96: uses
    P96-->>- P1: return
    P1->>+ P97: uses
    P97-->>- P1: return
    P1->>+ P98: uses
    P98-->>- P1: return
    P1->>+ P99: uses
    P99-->>- P1: return
    P0->>+ P3: uses
    P3-->>- P0: return
    P0->>+ P4: uses
    P4-->>- P0: return
    P0->>+ P5: uses
    P5-->>- P0: return
    P0->>+ P110: calls
    P110-->>- P0: return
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
```

## Connections by Relation

### calls
- [[.validate_coordinate()]] `EXTRACTED`

### contains
- [[coordinate_validator.py]] `EXTRACTED`

### method
- [[.to_dict()]] `EXTRACTED`

### rationale_for
- [[Standardized, self-describing navigation target coordinate with cryptographic]] `EXTRACTED`

### uses
- [[CoordinatePackage]] `INFERRED`
- [[TestHybridConnectivityAndAutonomy]] `INFERRED`
- [[Resets local cell coverage tracker for a new sortie.]] `INFERRED`
- [[RouteValidator]] `INFERRED`
- [[Verifies Flask endpoints (PythonAnywhere WSGI compatibility) respond cleanly.]] `INFERRED`
- [[CoordinatePackageManager]] `INFERRED`
- [[================================================================================]] `INFERRED`
- [[Exhaustive test suite for hybrid online/offline UAV autonomy and failover.]] `INFERRED`
- [[Verifies multi-hotspot profiles are strictly sorted by priority (1=Primary, 2=Se]] `INFERRED`
- [[Verifies passwords are never returned in get_status(), API endpoints, or seriali]] `INFERRED`
- [[Verifies that when primary hotspot fails, watchdog sequentially advances to seco]] `INFERRED`
- [[Verifies that failover continues to backup and cleanly wraps back to primary if]] `INFERRED`
- [[Verifies that while connected to secondary, stability period prevents rapid thra]] `INFERRED`
- [[Verifies that a valid coordinate within geofence and envelope receives HIGH_CONF]] `INFERRED`
- [[Verifies that (0.0, 0.0) Null Island coordinates are strictly REJECTED.]] `INFERRED`
- [[Verifies coordinates with latitude > 90 or longitude > 180 are REJECTED.]] `INFERRED`
- [[Verifies targets outside configured maximum geofence radius are REJECTED.]] `INFERRED`
- [[Verifies altitude below 5.0m AGL or above 25.0m AGL is REJECTED.]] `INFERRED`
- [[Verifies coordinates older than max age (30s) are REJECTED.]] `INFERRED`
- [[Verifies that a visual candidate with < 3 frames is quarantined as UNVERIFIED /]] `INFERRED`

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*