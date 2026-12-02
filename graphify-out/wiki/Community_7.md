# Community 7

> 178 nodes · cohesion 0.02

## Key Concepts

- [TelemetryState](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/autopilot.py#L12) (41 connections)
- [get_telemetry()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/server.py#L323) (41 connections)
- [PinholeTargetResolver](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/localization.py#L22) (34 connections)
- [EdgeMissionConfig](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/config.py#L37) (31 connections)
- [OnboardVisionEngine](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/vision.py#L37) (30 connections)
- [AutopilotInterface](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/autopilot.py#L27) (26 connections)
- [.start()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/gcsConnectionService.ts#L252) (23 connections)
- [DecodedPayloadRecord](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/persistence.py#L23) (19 connections)
- [TestDroneCoreEdgeMission](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/test_drone_core_edge.py#L34) (19 connections)
- [TargetDisplacement](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/localization.py#L12) (18 connections)
- [DecodeResult](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/vision.py#L30) (18 connections)
- [VisionCandidate](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/vision.py#L16) (18 connections)
- [Invokes pinhole projection pipeline to update target coordinates.](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/fsm.py#L399) (17 connections)
- [TestFailsafeMonitoringValidation](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/validation/test_failsafe_monitoring.py#L25) (17 connections)
- [._handle_successful_decode()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/fsm.py#L350) (15 connections)
- [.stop()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/vision.py#L74) (15 connections)
- [.tick()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/fsm.py#L164) (13 connections)
- [.transition_to()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/fsm.py#L112) (12 connections)
- [._step_approaching()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/fsm.py#L276) (11 connections)
- [Cleanly transitions FSM state and logs event.](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/fsm.py#L113) (11 connections)
- [Starts the air-gapped autonomous mission.](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/fsm.py#L134) (11 connections)
- [Terminates all vision loops and resets to STANDBY.](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/fsm.py#L155) (11 connections)
- [Single non-blocking execution tick.         Called continuously at 10-20 Hz by](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/fsm.py#L165) (11 connections)
- [SEARCHING:         - Flight: Hold horizontal position, step 360° yaw (10-15°/se](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/fsm.py#L202) (11 connections)
- [TARGET_DETECTED:         - Action: Pause yaw rotation; maintain altitude hold.](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/fsm.py#L234) (11 connections)
- *... and 153 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class AutopilotInterface {
        +autopilot.py()
        +.connect()
        +.command_yaw()
        +.hold_position()
        +.fly_to_position()
        +.command_rtl()
        +.get_telemetry()
        +.disconnect()
    }
    class TelemetryState {
        +autopilot.py()
    }
    class EdgeMissionConfig {
        +config.py()
        +.get_compiled_regex()
    }
    class GCSConnectionService {
        +gcsConnectionService.ts()
        +.constructor()
        +.initListeners()
        +.getState()
        +.subscribe()
        +.evaluateTelemetry()
        +.evaluateConnection()
        +.verifyNetwork()
        +.start()
        +.reset()
    }
    class PinholeTargetResolver {
        +localization.py()
        +.__init__()
        +.pixel_to_body_offset()
        +.resolve_target()
    }
    class TargetDisplacement {
        +localization.py()
    }
    class DecodedPayloadRecord {
        +persistence.py()
    }
    class TestDroneCoreEdgeMission {
        +test_drone_core_edge.py()
        +.setUp()
        +.tearDown()
        +.test_pinhole_target_resolution_center()
        +.test_pinhole_target_resolution_offsets_and_headings()
        +.test_haversine_distance_accuracy()
        +.test_nonblocking_fsm_initial_state_and_start()
        +.test_dynamic_zoom_sweep_and_yaw_scanning()
        +.test_candidate_verification_and_false_alarm_recovery()
        +.test_full_mission_lifecycle_to_rtl()
    }
    class TestFailsafeMonitoringValidation {
        +test_failsafe_monitoring.py()
        +.setUp()
        +.test_01_internet_loss_local_operation()
        +.test_02_cellular_dongle_disconnect()
        +.test_03_pythonanywhere_unavailable()
        +.test_04_camera_disconnect_handling()
        +.test_05_false_qr_detection_filtered()
        +.test_06_mavlink_heartbeat_loss_detection()
        +.test_07_pi_service_crash_recovery()
        +.test_08_pixhawk_reboot_state_handling()
    }
    class TestFlightModesValidation {
        +test_flight_modes.py()
        +.setUp()
        +.test_01_arducopter_custom_mode_mapping()
        +.test_02_mode_command_and_telemetry_readback()
        +.test_03_invalid_mode_command_rejection()
        +.test_04_emergency_rtl_command()
    }
    class TestRCMonitoringValidation {
        +test_rc_monitoring.py()
        +.setUp()
        +.test_01_rc_channel_structure_and_neutral_pulse()
        +.test_02_manual_override_detection_logic()
        +.test_03_rc_signal_loss_reporting()
    }
    class TestTelemetryIntegrityValidation {
        +test_telemetry_integrity.py()
        +.setUp()
        +.test_01_gps_fix_and_satellite_health()
        +.test_02_coordinate_geodesic_sanity()
        +.test_03_battery_voltage_and_remaining_capacity()
        +.test_04_attitude_euler_angle_bounds()
    }
    class DecodeResult {
        +vision.py()
    }
    class OnboardVisionEngine {
        +vision.py()
        +.__init__()
        +.start()
        +.stop()
        +.submit_frame()
        +.get_latest_result()
        +.step_dynamic_zoom()
        +.set_zoom()
        +._cv_worker_loop()
        +.detect_candidate()
    }
    class VisionCandidate {
        +vision.py()
    }
    TelemetryState --> TestDroneCoreEdgeMission
    EdgeMissionConfig --> VisionCandidate
    EdgeMissionConfig --> DecodeResult
    EdgeMissionConfig --> OnboardVisionEngine
    PinholeTargetResolver --> TestDroneCoreEdgeMission
    TestDroneCoreEdgeMission --> TelemetryState
    TestDroneCoreEdgeMission --> PinholeTargetResolver
    DecodeResult --> EdgeMissionConfig
    OnboardVisionEngine --> EdgeMissionConfig
    VisionCandidate --> EdgeMissionConfig
```

## Relationships

- [[Community 6]] (208 shared connections)
- [[Community 2]] (9 shared connections)
- [[Community 28]] (4 shared connections)
- [[Community 3]] (2 shared connections)
- [[Community 11]] (1 shared connections)
- [[Community 4]] (1 shared connections)

## Source Files

- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\backend\server.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/server.py)
- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\frontend\src\services\gcsConnectionService.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/gcsConnectionService.ts)
- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\frontend\src\services\mavlinkService.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/mavlinkService.ts)
- [backend\autopilot.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/autopilot.py)
- [backend\config.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/config.py)
- [backend\drone_config.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/drone_config.py)
- [backend\fsm.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/fsm.py)
- [backend\localization.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/localization.py)
- [backend\persistence.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/persistence.py)
- [backend\vision.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/vision.py)
- [tests\test_drone_core_edge.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/test_drone_core_edge.py)
- [tests\validation\test_failsafe_monitoring.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/validation/test_failsafe_monitoring.py)
- [tests\validation\test_flight_modes.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/validation/test_flight_modes.py)
- [tests\validation\test_rc_monitoring.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/validation/test_rc_monitoring.py)
- [tests\validation\test_telemetry_integrity.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/validation/test_telemetry_integrity.py)

## Audit Trail

- EXTRACTED: 437 (45%)
- INFERRED: 533 (55%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*