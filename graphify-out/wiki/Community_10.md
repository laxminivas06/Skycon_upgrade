# Community 10

> 113 nodes · cohesion 0.03

## Key Concepts

- [CloudDatabase](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/cloud_db.py#L58) (24 connections)
- [S500DiagnosticEngine](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/scripts/diagnostic_engine.py#L40) (24 connections)
- [.execute_complete_diagnostics()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/scripts/diagnostic_engine.py#L1002) (19 connections)
- [lower](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/common/ControlModePanel.tsx#L211) (15 connections)
- [.add_check()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/scripts/diagnostic_engine.py#L112) (14 connections)
- [_immediate_tx()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/cloud_db.py#L197) (13 connections)
- [TestCloudRelayQueue](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/validation/test_cloud_relay_queue.py#L97) (12 connections)
- [cloud_db.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/cloud_db.py#L1) (9 connections)
- [.ensure_initialized()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/cloud_db.py#L152) (9 connections)
- [.reset_db_path()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/cloud_db.py#L72) (9 connections)
- [_read_conn()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/cloud_db.py#L187) (9 connections)
- [.create_mission_upload_and_command()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/cloud_db.py#L318) (8 connections)
- [.queue_command()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/cloud_db.py#L284) (8 connections)
- [.claim_pending_commands()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/cloud_db.py#L395) (7 connections)
- [ControlModePanel.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/common/ControlModePanel.tsx#L1) (7 connections)
- [.test_06_expiry_timeout_and_no_retry()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/validation/test_cloud_relay_queue.py#L381) (7 connections)
- [.get_mission_upload_status()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/cloud_db.py#L724) (6 connections)
- [.update_command_result()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/cloud_db.py#L672) (6 connections)
- [.update_mission_upload_status()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/cloud_db.py#L563) (6 connections)
- [.run_section_7_arming()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/scripts/diagnostic_engine.py#L656) (6 connections)
- [.run_section_8_geofence()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/scripts/diagnostic_engine.py#L711) (6 connections)
- [.get_command_status()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/cloud_db.py#L743) (5 connections)
- [.get_db_path()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/cloud_db.py#L66) (5 connections)
- [.get_latest_mission_upload()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/cloud_db.py#L732) (5 connections)
- [._open_connection()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/cloud_db.py#L81) (5 connections)
- *... and 88 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class CloudDatabase {
        +cloud_db.py()
        +.__init__()
        +.get_db_path()
        +.reset_db_path()
        +._open_connection()
        +._init_schema()
        +.ensure_initialized()
        +.save_telemetry()
        +.get_latest_telemetry()
        +.queue_command()
    }
    class S500DiagnosticEngine {
        +diagnostic_engine.py()
        +.__init__()
        +.add_check()
        +.scan_and_connect()
        +.collect_live_telemetry()
        +.query_key_parameters()
        +.run_section_1_fc_overview()
        +.run_section_2_mavlink()
        +.run_section_3_gps()
        +.run_section_4_compass()
    }
    class TestCloudRelayQueue {
        +test_cloud_relay_queue.py()
        +.setUp()
        +.tearDown()
        +.test_01_sqlite_wal_pragmas_and_schema()
        +.test_02_shape_and_explicit_mission_normalization()
        +.test_03_altitude_bounds_and_sentinel_rejections()
        +.test_04_gps_fix_type_geofence_anchoring()
        +.test_05_verification_guard_and_execute_gates()
        +.test_06_expiry_timeout_and_no_retry()
        +.test_07_safety_priority_1_ordering()
    }
    CloudDatabase --> TestCloudRelayQueue
    TestCloudRelayQueue --> CloudDatabase
```

## Relationships

- [[Community 24]] (37 shared connections)

## Source Files

- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\backend\cloud_db.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/cloud_db.py)
- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\backend\diagnostic_engine.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/diagnostic_engine.py)
- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\backend\main.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/main.py)
- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\tests\validation\test_cloud_relay_queue.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/validation/test_cloud_relay_queue.py)
- [frontend\src\components\common\ControlModePanel.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/common/ControlModePanel.tsx)
- [scripts\diagnostic_engine.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/scripts/diagnostic_engine.py)

## Audit Trail

- EXTRACTED: 340 (80%)
- INFERRED: 87 (20%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*