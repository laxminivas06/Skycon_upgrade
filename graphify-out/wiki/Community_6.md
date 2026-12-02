# Community 6

> 225 nodes · cohesion 0.02

## Key Concepts

- [MavlinkMultiplexer](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/mavlink_multiplexer.py#L174) (87 connections)
- [server.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/server.py#L1) (77 connections)
- [MavlinkAutopilot](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/autopilot.py#L118) (24 connections)
- [._execute_cloud_commands()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/cloud_sync.py#L179) (19 connections)
- [TestPhase3Mavlink](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/test_phase3_mavlink.py#L26) (18 connections)
- [calculate_mavlink_crc()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/mavlink_multiplexer.py#L157) (15 connections)
- [CommandStatus](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/mavlink_multiplexer.py#L50) (15 connections)
- [ConnectionState](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/mavlink_multiplexer.py#L38) (15 connections)
- [.upload_mission()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/mavlink_multiplexer.py#L1134) (14 connections)
- [.pack()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/packetProtocol.ts#L139) (14 connections)
- [.send_packet()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/mavlink_multiplexer.py#L911) (13 connections)
- [Verifies verified flight command execution through REST API.](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/test_phase3_mavlink.py#L216) (13 connections)
- [.set_mode_verified()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/mavlink_multiplexer.py#L1336) (12 connections)
- [.trigger_emergency_rtl()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/mission_engine.py#L450) (11 connections)
- [.arm()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/mavlink_multiplexer.py#L1393) (10 connections)
- [.arm_motors_verified()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/mavlink_multiplexer.py#L1407) (10 connections)
- [.build_command_long_packet()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/mavlink_multiplexer.py#L926) (10 connections)
- [._decode_packet()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/mavlink_multiplexer.py#L622) (10 connections)
- [SKYCON Phase 3 Test Plan](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/docs/reports/PHASE_3_TEST_PLAN.md#L1) (9 connections)
- [.send_orbit()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/mavlink_multiplexer.py#L1605) (9 connections)
- [.set_current_mission_item()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/mavlink_multiplexer.py#L1237) (9 connections)
- [.build_mission_clear_all_packet()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/mavlink_multiplexer.py#L1078) (8 connections)
- [.disarm()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/mavlink_multiplexer.py#L1398) (8 connections)
- [.execute_command_and_wait_ack()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/mavlink_multiplexer.py#L962) (8 connections)
- [.reposition()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/mavlink_multiplexer.py#L1580) (8 connections)
- *... and 200 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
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
    MavlinkAutopilot --> TestPhase3Mavlink
    CommandStatus --> TestPhase3Mavlink
    ConnectionState --> TestPhase3Mavlink
    MavlinkMultiplexer --> TestPhase3Mavlink
    MavlinkMultiplexer --> TestMAVLinkIntegrationValidation
    TestMAVLinkIntegrationValidation --> MavlinkMultiplexer
    TestPhase3Mavlink --> MavlinkAutopilot
    TestPhase3Mavlink --> ConnectionState
    TestPhase3Mavlink --> CommandStatus
    TestPhase3Mavlink --> MavlinkMultiplexer
```

## Relationships

- [[Community 7]] (141 shared connections)
- [[Community 4]] (18 shared connections)
- [[Community 2]] (8 shared connections)
- [[Community 1]] (1 shared connections)
- [[Community 11]] (1 shared connections)

## Source Files

- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\backend\cloud_sync.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/cloud_sync.py)
- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\backend\mavlink_multiplexer.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/mavlink_multiplexer.py)
- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\backend\mission_engine.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/mission_engine.py)
- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\backend\server.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/server.py)
- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\tests\test_geofence_first_workflow.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/test_geofence_first_workflow.py)
- [backend\autopilot.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/autopilot.py)
- [backend\coverage_tracker.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/coverage_tracker.py)
- [backend\mavlink_multiplexer.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/mavlink_multiplexer.py)
- [docs\reports\PHASE_3_TEST_PLAN.md](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/docs/reports/PHASE_3_TEST_PLAN.md)
- [frontend\src\services\packetProtocol.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/packetProtocol.ts)
- [tests\test_phase3_mavlink.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/test_phase3_mavlink.py)
- [tests\test_phase5_mission_navigation.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/test_phase5_mission_navigation.py)
- [tests\test_skycon_master_suite.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/test_skycon_master_suite.py)
- [tests\validation\test_mavlink_integration.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/validation/test_mavlink_integration.py)

## Audit Trail

- EXTRACTED: 651 (63%)
- INFERRED: 379 (37%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*