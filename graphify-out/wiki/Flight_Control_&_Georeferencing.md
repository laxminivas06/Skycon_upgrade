# Flight Control & Georeferencing

> 599 nodes · cohesion 0.01

## Key Concepts

- [main.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/main.py#L1) (114 connections)
- [api_response()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/main.py#L77) (99 connections)
- [server.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/server.py#L1) (77 connections)
- [CloudSyncService](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/cloud_sync.py#L35) (69 connections)
- **str** (64 connections)
- [.load()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/simple_json_store.py#L128) (62 connections)
- [.save()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/simple_json_store.py#L165) (44 connections)
- [NetworkManager](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/network_manager.py#L65) (39 connections)
- [HardwareVerificationService](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/hardware_verification.py#L48) (37 connections)
- [MissionEngine](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/mission_engine.py#L121) (36 connections)
- [.get_status()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/network_manager.py#L269) (35 connections)
- [SimpleJsonStore](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/simple_json_store.py#L50) (33 connections)
- [.log_event()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/simple_json_store.py#L269) (29 connections)
- [SubsystemHealth](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/hardware_verification.py#L40) (28 connections)
- [queue_cloud_command()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/main.py#L200) (22 connections)
- [.validate_plan()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/route_validator.py#L565) (22 connections)
- [TestPhase5MissionNavigation](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/test_phase5_mission_navigation.py#L57) (21 connections)
- [._execute_cloud_commands()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/cloud_sync.py#L179) (19 connections)
- [.transition_to()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/mission_engine.py#L228) (19 connections)
- [.to_dict()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/telemetry_sync.py#L61) (19 connections)
- [.get_state()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/mission_engine.py#L348) (17 connections)
- [.handle_qr_detected()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/mission_engine.py#L629) (15 connections)
- [.probe_network()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/network_manager.py#L347) (15 connections)
- [HealthState](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/system_health.py#L19) (15 connections)
- [TestPhase2Foundation](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/test_phase2_foundation.py#L33) (15 connections)
- *... and 574 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class CloudSyncService {
        +cloud_sync.py()
        +.__init__()
        +.start()
        +.stop()
        +.get_status()
        +._sync_loop()
        +.trigger_sync_now()
        +._perform_sync_cycle()
        +._execute_cloud_commands()
        +._build_sync_payload()
    }
    class HardwareVerificationService {
        +hardware_verification.py()
        +.__init__()
        +.audit_power_and_thermals()
        +.audit_platform()
        +.audit_pixhawk_connection()
        +.audit_multilink_rc()
        +.audit_camera_pipeline()
        +.audit_cellular_and_network()
        +.generate_full_audit()
        +.export_report_to_disk()
    }
    class SubsystemHealth {
        +hardware_verification.py()
    }
    class MissionEngine {
        +mission_engine.py()
        +.__init__()
        +._load_persisted_state()
        +._init_spatial_grid()
        +.transition_to()
        +.reset_mission()
        +.get_elapsed_seconds()
        +.get_remaining_seconds()
        +.get_status()
        +.get_state()
    }
    class NetworkManager {
        +network_manager.py()
        +.__init__()
        +._load_profiles()
        +._save_profiles()
        +._save_secret()
        +._get_secret()
        +.get_active_profile()
        +.start()
        +.stop()
        +.get_status()
    }
    class CandidateRecord {
        +qr_detector.py()
    }
    class RouteValidationResult {
        +route_validator.py()
        +.to_dict()
    }
    class FileLock {
        +simple_json_store.py()
        +.__init__()
        +.__enter__()
        +.__exit__()
    }
    class SimpleJsonStore {
        +simple_json_store.py()
        +.__init__()
        +._get_lock()
        +._get_file_lock()
        +._initialize_defaults()
        +.load()
        +.save()
        +.append_bounded()
        +.get_detections()
        +.get_active_mission()
    }
    class HealthState {
        +system_health.py()
    }
    class SystemHealthService {
        +system_health.py()
        +.__init__()
        +.get_backend_health()
        +.get_storage_health()
        +.get_pixhawk_health()
        +.get_companion_health()
        +.get_camera_health()
        +.get_overall_health()
    }
    class TestCloudRecoveryValidation {
        +test_cloud_recovery.py()
        +.setUp()
        +.test_01_offline_spooling_on_network_loss()
        +.test_02_exponential_backoff_rate_limiting()
        +.test_03_air_gapped_flight_safety_verification()
    }
    class TestMissionUploadValidation {
        +test_mission_upload.py()
        +.setUp()
        +.test_01_mission_item_int_upload_protocol()
        +.test_02_null_island_waypoint_rejection()
        +.test_03_empty_mission_upload_rejection()
        +.test_04_mission_clear_all_protocol()
        +.test_05_seq0_and_zero_coord_rtl_land_allowed()
        +.test_06_pythonanywhere_cloud_upload_and_commands_relay()
    }
    class TestPhase2Foundation {
        +test_phase2_foundation.py()
        +.setUp()
        +.tearDown()
        +.test_01_application_startup()
        +.test_02_configuration_loading()
        +.test_03_canonical_api_routes_registered()
        +.test_04_authentication_workflow()
        +.test_05_storage_operations_and_bounding()
        +.test_06_schema_versioning_and_checksum()
        +.test_07_error_handling_and_envelope()
    }
    class TestPhase5MissionNavigation {
        +test_phase5_mission_navigation.py()
        +.setUp()
        +.test_01_sensor_footprint_and_lane_spacing()
        +.test_02_boustrophedon_circular_boundary()
        +.test_03_boustrophedon_polygon_boundary()
        +.test_04_route_validator_boundary_enclosure()
        +.test_05_route_validator_budget_and_feasibility()
        +.test_06_mavlink_mission_transfer_protocol()
        +.test_07_mavlink_active_waypoint_tracking()
        +.test_08_addc_12_stage_fsm_lifecycle()
    }
    class TestPhase6CloudSynchronization {
        +test_phase6_system_integration.py()
        +.setUp()
        +.test_07_cloud_sync_status()
        +.test_08_payload_generation()
        +.test_09_offline_spooling_and_deduplication()
        +.test_10_airgap_flight_safety_invariant()
    }
    class TestPhase6EndToEndMissionFlow {
        +test_phase6_system_integration.py()
        +.setUp()
        +.test_16_complete_12_stage_addc_workflow()
    }
    class TestPhase6HardwareVerification {
        +test_phase6_system_integration.py()
        +.setUp()
        +.test_01_platform_audit()
        +.test_02_vcgencmd_bitmask_parsing()
        +.test_03_pixhawk_connection_audit()
        +.test_04_multilink_rc_audit()
        +.test_05_camera_pipeline_audit()
        +.test_06_diagnostic_export_to_disk()
    }
    class TestPhase6RestEndpoints {
        +test_phase6_system_integration.py()
        +.setUp()
        +.test_11_fastapi_diagnostics_hardware()
        +.test_12_fastapi_diagnostics_export()
        +.test_13_fastapi_cloud_sync_status()
        +.test_14_fastapi_cloud_receiver_endpoints()
        +.test_15_flask_diagnostics_endpoints()
    }
    class TestQRWorkflowValidation {
        +test_qr_workflow.py()
        +.setUp()
        +.test_01_strict_two_digit_regex_enforcement()
        +.test_02_four_digit_puzzle_workflow_integration()
        +.test_03_invalid_ground_puzzle_rejection()
    }
    class TestMissionEngine {
        +test_skycon_master_suite.py()
        +.setUp()
        +.test_state_transitions()
        +.test_5_minute_competition_timeline()
        +.test_circular_scan_planner()
        +.test_geofence_breach_detection()
    }
    class TestSimpleJsonStore {
        +test_skycon_master_suite.py()
        +.setUp()
        +.tearDown()
        +.test_atomic_save_and_load()
        +.test_sha256_checksum()
        +.test_auto_healing_from_backup()
        +.test_bounded_mission_history()
    }
    class TestSystemRecoveryValidation {
        +test_system_recovery.py()
        +.setUp()
        +.test_01_complete_21_step_e2e_simulation()
    }
    class TestMobileHotspotAndReconnection {
        +test_wifi_hotspot_reconnect.py()
        +.setUp()
        +.tearDown()
        +.test_01_and_02_pi_connects_to_hotspot_and_obtains_internet()
        +.test_03_and_04_cloud_heartbeat_and_gcs_online_status()
        +.test_05_and_06_hotspot_off_and_gcs_disconnection_display()
        +.test_07_pi_continues_local_services_during_outage()
        +.test_08_and_09_hotspot_on_and_automatic_reconnection()
        +.test_10_and_11_cloud_heartbeat_resumes_and_spool_drains()
        +.test_12_laptop_accesses_gcs_from_different_network()
    }
    CloudSyncService --> TestMissionUploadValidation
    CloudSyncService --> TestPhase6HardwareVerification
    CloudSyncService --> TestPhase6CloudSynchronization
    CloudSyncService --> TestPhase6RestEndpoints
    CloudSyncService --> TestPhase6EndToEndMissionFlow
    CloudSyncService --> TestMobileHotspotAndReconnection
    CloudSyncService --> TestCloudRecoveryValidation
    HardwareVerificationService --> TestPhase6HardwareVerification
    HardwareVerificationService --> TestPhase6CloudSynchronization
    HardwareVerificationService --> TestPhase6RestEndpoints
    HardwareVerificationService --> TestPhase6EndToEndMissionFlow
    SubsystemHealth --> TestPhase6HardwareVerification
    SubsystemHealth --> TestPhase6CloudSynchronization
    SubsystemHealth --> TestPhase6RestEndpoints
    SubsystemHealth --> TestPhase6EndToEndMissionFlow
    MissionEngine --> TestPhase5MissionNavigation
    MissionEngine --> TestSimpleJsonStore
    MissionEngine --> TestMissionEngine
    NetworkManager --> TestMobileHotspotAndReconnection
    RouteValidationResult --> TestPhase5MissionNavigation
    SimpleJsonStore --> TestPhase2Foundation
    SimpleJsonStore --> TestSimpleJsonStore
    SimpleJsonStore --> TestMissionEngine
    HealthState --> TestPhase2Foundation
    TestCloudRecoveryValidation --> CloudSyncService
    TestMissionUploadValidation --> CloudSyncService
    TestPhase2Foundation --> SimpleJsonStore
    TestPhase2Foundation --> HealthState
    TestPhase5MissionNavigation --> MissionEngine
    TestPhase5MissionNavigation --> RouteValidationResult
    TestPhase6CloudSynchronization --> CloudSyncService
    TestPhase6CloudSynchronization --> SubsystemHealth
    TestPhase6CloudSynchronization --> HardwareVerificationService
    TestPhase6EndToEndMissionFlow --> CloudSyncService
    TestPhase6EndToEndMissionFlow --> SubsystemHealth
    TestPhase6EndToEndMissionFlow --> HardwareVerificationService
    TestPhase6HardwareVerification --> CloudSyncService
    TestPhase6HardwareVerification --> SubsystemHealth
    TestPhase6HardwareVerification --> HardwareVerificationService
    TestPhase6RestEndpoints --> CloudSyncService
    TestPhase6RestEndpoints --> SubsystemHealth
    TestPhase6RestEndpoints --> HardwareVerificationService
    TestMissionEngine --> MissionEngine
    TestMissionEngine --> SimpleJsonStore
    TestSimpleJsonStore --> MissionEngine
    TestSimpleJsonStore --> SimpleJsonStore
    TestMobileHotspotAndReconnection --> CloudSyncService
    TestMobileHotspotAndReconnection --> NetworkManager
```

## Relationships

- [[Community 1]] (247 shared connections)
- [[Community 3]] (42 shared connections)
- [[Community 4]] (35 shared connections)
- [[Community 6]] (15 shared connections)
- [[unknown]] (1 shared connections)
- [[Community 22]] (1 shared connections)
- [[Community 11]] (1 shared connections)

## Source Files

- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\backend\cloud_db.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/cloud_db.py)
- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\backend\cloud_sync.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/cloud_sync.py)
- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\backend\hardware_verification.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/hardware_verification.py)
- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\backend\main.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/main.py)
- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\backend\mavlink_multiplexer.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/mavlink_multiplexer.py)
- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\backend\mission_engine.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/mission_engine.py)
- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\backend\route_validator.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/route_validator.py)
- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\backend\server.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/server.py)
- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\tests\validation\test_mission_upload.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/validation/test_mission_upload.py)
- [backend\cloud_sync.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/cloud_sync.py)
- [backend\georeferencing.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/georeferencing.py)
- [backend\hardware_verification.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/hardware_verification.py)
- [backend\mavlink_multiplexer.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/mavlink_multiplexer.py)
- [backend\mission_engine.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/mission_engine.py)
- [backend\network_manager.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/network_manager.py)
- [backend\object_manager.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/object_manager.py)
- [backend\qr_detector.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/qr_detector.py)
- [backend\simple_json_store.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/simple_json_store.py)
- [backend\spatial_grid.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/spatial_grid.py)
- [backend\system_health.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/system_health.py)

## Audit Trail

- EXTRACTED: 1787 (58%)
- INFERRED: 1289 (42%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*