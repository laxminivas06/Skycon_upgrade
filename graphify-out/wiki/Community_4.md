# Community 4

> 314 nodes · cohesion 0.02

## Key Concepts

- [MavlinkMultiplexer](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/mavlink_multiplexer.py#L174) (87 connections)
- [LocalPersistenceManager](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/persistence.py#L97) (64 connections)
- [AutonomousEdgeMissionFSM](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/fsm.py#L33) (52 connections)
- [MockAutopilot](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/autopilot.py#L52) (48 connections)
- [TelemetryState](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/autopilot.py#L12) (41 connections)
- [get_telemetry()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/server.py#L323) (41 connections)
- [MissionState](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/fsm.py#L22) (36 connections)
- [PinholeTargetResolver](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/localization.py#L22) (34 connections)
- [EdgeMissionConfig](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/config.py#L37) (31 connections)
- [OnboardVisionEngine](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/vision.py#L37) (30 connections)
- [AutopilotInterface](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/autopilot.py#L27) (26 connections)
- [MavlinkAutopilot](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/autopilot.py#L118) (24 connections)
- [DecodedPayloadRecord](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/persistence.py#L23) (19 connections)
- [Verifies that unresolvable decoding attempts time out gracefully into RTL.](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/test_drone_core_edge.py#L212) (19 connections)
- [TestDroneCoreEdgeMission](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/test_drone_core_edge.py#L34) (19 connections)
- [TargetDisplacement](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/localization.py#L12) (18 connections)
- [TestPhase3Mavlink](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/test_phase3_mavlink.py#L26) (18 connections)
- [DecodeResult](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/vision.py#L30) (18 connections)
- [VisionCandidate](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/vision.py#L16) (18 connections)
- [Invokes pinhole projection pipeline to update target coordinates.](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/fsm.py#L399) (17 connections)
- [._handle_successful_decode()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/fsm.py#L350) (15 connections)
- [calculate_mavlink_crc()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/mavlink_multiplexer.py#L157) (15 connections)
- [CommandStatus](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/mavlink_multiplexer.py#L50) (15 connections)
- [ConnectionState](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/mavlink_multiplexer.py#L38) (15 connections)
- [.stop()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/vision.py#L74) (15 connections)
- *... and 289 more nodes in this community*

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
    class MavlinkAutopilot {
        +autopilot.py()
        +.__init__()
        +.connect()
        +.command_yaw()
        +.hold_position()
        +.fly_to_position()
        +.command_rtl()
        +.get_telemetry()
        +.disconnect()
    }
    class MockAutopilot {
        +autopilot.py()
        +.__init__()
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
    class CameraIntrinsics {
        +drone_config.py()
        +.__post_init__()
    }
    class EdgeMissionConfig {
        +drone_config.py()
        +.get_compiled_regex()
    }
    class AutonomousEdgeMissionFSM {
        +fsm.py()
        +.__init__()
        +.subscribe()
        +._notify()
        +.get_progress()
        +.transition_to()
        +.start()
        +.stop()
        +.tick()
        +._step_searching()
    }
    class MissionState {
        +fsm.py()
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
    class CommandStatus {
        +mavlink_multiplexer.py()
    }
    class ConnectionState {
        +mavlink_multiplexer.py()
    }
    class MavlinkMultiplexer {
        +mavlink_multiplexer.py()
        +.__init__()
        +.start()
        +.stop()
        +.subscribe()
        +.subscribe_raw()
        +.subscribe_manual_override()
        +.get_telemetry()
        +.get_state()
        +.get_telemetry_history()
    }
    class BoundingBoxRecord {
        +persistence.py()
    }
    class CameraIntrinsicsRecord {
        +persistence.py()
    }
    class DecodedPayloadRecord {
        +persistence.py()
    }
    class DroneStateRecord {
        +persistence.py()
    }
    class LocalPersistenceManager {
        +persistence.py()
        +.__init__()
        +._ensure_directories()
        +._init_sqlite()
        +.save_payload()
        +.save_georeferenced_detection()
        +._atomic_append_json()
        +.log_mission_event()
        +.load_latest_payload()
    }
    class TargetLocationRecord {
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
    class TestMAVLinkIntegrationValidation {
        +test_mavlink_integration.py()
        +.setUp()
        +.test_01_heartbeat_and_system_identification()
        +.test_02_multi_baud_candidate_configuration()
        +.test_03_telemetry_freshness_and_subscription()
        +.test_04_connection_loss_and_recovery_simulation()
    }
    class TestPhase3Mavlink {
        +test_phase3_mavlink.py()
        +.setUp()
        +.test_01_crc_calculation_and_corruption_detection()
        +.test_02_mavlink_v2_packet_building()
        +.test_03_connection_lifecycle_states()
        +.test_04_telemetry_normalization()
        +.test_05_flight_mode_mappings_and_transitions()
        +.test_06_rc_monitoring_and_manual_override()
        +.test_07_prearm_checklist_engine()
        +.test_08_autopilot_abstraction_bridge()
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
    MockAutopilot <|-- AutopilotInterface
    MavlinkAutopilot <|-- AutopilotInterface
    AutopilotInterface --> MissionState
    AutopilotInterface --> AutonomousEdgeMissionFSM
    AutopilotInterface <|-- MavlinkAutopilot
    MavlinkAutopilot --> TestPhase3Mavlink
    AutopilotInterface <|-- MockAutopilot
    MockAutopilot --> TestDroneCoreEdgeMission
    MockAutopilot --> TestPhase3Mavlink
    TelemetryState --> MissionState
    TelemetryState --> AutonomousEdgeMissionFSM
    TelemetryState --> TestDroneCoreEdgeMission
    TelemetryState --> TestPhase3Mavlink
    EdgeMissionConfig --> MissionState
    EdgeMissionConfig --> AutonomousEdgeMissionFSM
    EdgeMissionConfig --> VisionCandidate
    EdgeMissionConfig --> DecodeResult
    EdgeMissionConfig --> OnboardVisionEngine
    CameraIntrinsics --> TestDroneCoreEdgeMission
    EdgeMissionConfig --> TestDroneCoreEdgeMission
    AutonomousEdgeMissionFSM --> TelemetryState
    AutonomousEdgeMissionFSM --> AutopilotInterface
    AutonomousEdgeMissionFSM --> EdgeMissionConfig
    AutonomousEdgeMissionFSM --> PinholeTargetResolver
    AutonomousEdgeMissionFSM --> TargetDisplacement
    AutonomousEdgeMissionFSM --> OnboardVisionEngine
    AutonomousEdgeMissionFSM --> VisionCandidate
    AutonomousEdgeMissionFSM --> DecodeResult
    AutonomousEdgeMissionFSM --> LocalPersistenceManager
    AutonomousEdgeMissionFSM --> DecodedPayloadRecord
    AutonomousEdgeMissionFSM --> TestDroneCoreEdgeMission
    MissionState --> TelemetryState
    MissionState --> AutopilotInterface
    MissionState --> EdgeMissionConfig
    MissionState --> PinholeTargetResolver
    MissionState --> TargetDisplacement
    MissionState --> OnboardVisionEngine
    MissionState --> VisionCandidate
    MissionState --> DecodeResult
    MissionState --> LocalPersistenceManager
    MissionState --> DecodedPayloadRecord
    MissionState --> TestDroneCoreEdgeMission
    PinholeTargetResolver --> MissionState
    PinholeTargetResolver --> AutonomousEdgeMissionFSM
    PinholeTargetResolver --> TestDroneCoreEdgeMission
    TargetDisplacement --> MissionState
    TargetDisplacement --> AutonomousEdgeMissionFSM
    CommandStatus --> TestPhase3Mavlink
    ConnectionState --> TestPhase3Mavlink
    MavlinkMultiplexer --> TestPhase3Mavlink
    MavlinkMultiplexer --> TestMAVLinkIntegrationValidation
    DecodedPayloadRecord --> MissionState
    DecodedPayloadRecord --> AutonomousEdgeMissionFSM
    LocalPersistenceManager --> MissionState
    LocalPersistenceManager --> AutonomousEdgeMissionFSM
    LocalPersistenceManager --> TestDroneCoreEdgeMission
    TestDroneCoreEdgeMission --> TelemetryState
    TestDroneCoreEdgeMission --> MockAutopilot
    TestDroneCoreEdgeMission --> CameraIntrinsics
    TestDroneCoreEdgeMission --> EdgeMissionConfig
    TestDroneCoreEdgeMission --> MissionState
    TestDroneCoreEdgeMission --> AutonomousEdgeMissionFSM
    TestDroneCoreEdgeMission --> PinholeTargetResolver
    TestDroneCoreEdgeMission --> LocalPersistenceManager
    TestMAVLinkIntegrationValidation --> MavlinkMultiplexer
    TestPhase3Mavlink --> TelemetryState
    TestPhase3Mavlink --> MockAutopilot
    TestPhase3Mavlink --> MavlinkAutopilot
    TestPhase3Mavlink --> ConnectionState
    TestPhase3Mavlink --> CommandStatus
    TestPhase3Mavlink --> MavlinkMultiplexer
    DecodeResult --> EdgeMissionConfig
    DecodeResult --> MissionState
    DecodeResult --> AutonomousEdgeMissionFSM
    OnboardVisionEngine --> EdgeMissionConfig
    OnboardVisionEngine --> MissionState
    OnboardVisionEngine --> AutonomousEdgeMissionFSM
    VisionCandidate --> EdgeMissionConfig
    VisionCandidate --> MissionState
    VisionCandidate --> AutonomousEdgeMissionFSM
```

## Relationships

- [[Community 7]] (178 shared connections)
- [[Flight Control & Georeferencing]] (149 shared connections)
- [[Community 6]] (147 shared connections)
- [[Community 3]] (20 shared connections)
- [[Community 11]] (8 shared connections)
- [[Community 16]] (6 shared connections)
- [[Community 1]] (1 shared connections)
- [[Barcode Scanning]] (1 shared connections)

## Source Files

- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\backend\mavlink_multiplexer.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/mavlink_multiplexer.py)
- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\backend\server.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/server.py)
- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\tests\test_geofence_first_workflow.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/test_geofence_first_workflow.py)
- [backend\autopilot.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/autopilot.py)
- [backend\config.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/config.py)
- [backend\drone_config.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/drone_config.py)
- [backend\fsm.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/fsm.py)
- [backend\localization.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/localization.py)
- [backend\mavlink_multiplexer.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/mavlink_multiplexer.py)
- [backend\persistence.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/persistence.py)
- [backend\vision.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/vision.py)
- [docs\addc-rules\ADDC_COMPLIANCE_MATRIX.md](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/docs/addc-rules/ADDC_COMPLIANCE_MATRIX.md)
- [docs\reports\PHASE_3_TEST_PLAN.md](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/docs/reports/PHASE_3_TEST_PLAN.md)
- [frontend\src\services\packetProtocol.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/packetProtocol.ts)
- [tests\test_drone_core_edge.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/test_drone_core_edge.py)
- [tests\test_drone_core_m2.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/test_drone_core_m2.py)
- [tests\test_phase3_mavlink.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/test_phase3_mavlink.py)
- [tests\test_phase4_vision_perception.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/test_phase4_vision_perception.py)
- [tests\test_phase5_mission_navigation.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/test_phase5_mission_navigation.py)
- [tests\validation\test_mavlink_integration.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/validation/test_mavlink_integration.py)

## Audit Trail

- EXTRACTED: 841 (45%)
- INFERRED: 1043 (55%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*