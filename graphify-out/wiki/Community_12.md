# Community 12

> 106 nodes · cohesion 0.03

## Key Concepts

- [.run()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/vision_brain/vision_brain.py#L435) (26 connections)
- [VisionEngine](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/vision_engine.py#L147) (22 connections)
- [PinholeProjector](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/vision_engine.py#L93) (17 connections)
- [AutonomousVisionBrain](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/vision_brain/vision_brain.py#L136) (14 connections)
- [items](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/GroundStation/PreFlightChecklist.tsx#L16) (13 connections)
- [ObjectInspectionManager](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/object_manager.py#L61) (11 connections)
- [AuthService](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/auth_service.py#L17) (9 connections)
- [.process_frame()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/vision_engine.py#L570) (9 connections)
- [VisualServoPID](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/vision_brain/vision_brain.py#L74) (8 connections)
- [._update_object_registry()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/vision_engine.py#L444) (8 connections)
- [.ingest_detection()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/object_manager.py#L124) (7 connections)
- [TestSystemStartupValidation](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/validation/test_system_startup.py#L28) (7 connections)
- [.authenticate()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/auth_service.py#L55) (5 connections)
- [._initialize_users()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/auth_service.py#L44) (5 connections)
- [vision_engine.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/vision_engine.py#L1) (5 connections)
- [next](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/features/dashboard/TacticalLeafletMap.tsx#L387) (5 connections)
- [main()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/vision_brain/vision_brain.py#L668) (5 connections)
- [.decode_qr()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/vision_engine.py#L361) (5 connections)
- [._hash_password()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/auth_service.py#L34) (4 connections)
- [.validate_token()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/auth_service.py#L76) (4 connections)
- [.export_csv()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/scripts/diagnostic_engine.py#L1054) (4 connections)
- [.complete_task()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/object_manager.py#L244) (4 connections)
- [._enqueue_inspection_task()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/object_manager.py#L191) (4 connections)
- [.test_03_authentication_and_token_validation()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/validation/test_system_startup.py#L62) (4 connections)
- [._apply_v4l2_ctl_parameters()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/v4l2_capture.py#L151) (4 connections)
- *... and 81 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class AuthService {
        +auth_service.py()
        +.__init__()
        +._hash_password()
        +._initialize_users()
        +.authenticate()
        +.validate_token()
        +.logout()
        +.list_roles()
    }
    class InspectionTask {
        +object_manager.py()
        +.mark_decoded()
    }
    class ObjectInspectionManager {
        +object_manager.py()
        +.__init__()
        +.set_mission_start_time()
        +.register_candidate()
        +.ingest_detection()
        +._enqueue_inspection_task()
        +.get_next_inspection_task()
        +.complete_task()
        +.get_summary()
        +.get_active_objects()
    }
    class TestSystemStartupValidation {
        +test_system_startup.py()
        +.setUp()
        +.test_01_environment_configuration_loading()
        +.test_02_storage_integrity_and_checksum()
        +.test_03_authentication_and_token_validation()
        +.test_04_health_endpoints_and_probes()
    }
    class AutonomousVisionBrain {
        +vision_brain.py()
        +.__init__()
        +._request_data_streams()
        +.update_telemetry()
        +.set_mode()
        +.send_body_velocity()
        +.send_global_position_target()
        +.broadcast_qr_statustext()
        +._generate_synthetic_frame()
        +._push_to_relay()
    }
    class VisualServoPID {
        +vision_brain.py()
        +.__init__()
        +.reset()
        +.compute()
    }
    class DetectedObject {
        +vision_engine.py()
    }
    class HeatmapFrame {
        +vision_engine.py()
    }
    class PinholeProjector {
        +vision_engine.py()
        +.__init__()
        +.pixel_to_gps()
    }
    class VisionEngine {
        +vision_engine.py()
        +.__init__()
        +._classify_ground_and_edges()
        +._detect_geometric_candidates()
        +.decode_qr()
        +._extract_two_digits()
        +._update_object_registry()
        +.process_frame()
    }
    AutonomousVisionBrain --> PinholeProjector
    AutonomousVisionBrain --> VisionEngine
    VisualServoPID --> PinholeProjector
    VisualServoPID --> VisionEngine
    PinholeProjector --> VisualServoPID
    PinholeProjector --> AutonomousVisionBrain
    VisionEngine --> VisualServoPID
    VisionEngine --> AutonomousVisionBrain
```

## Relationships

- [[Community 22]] (45 shared connections)
- [[Community 33]] (11 shared connections)
- [[Community 3]] (4 shared connections)
- [[Community 24]] (2 shared connections)
- [[Community 1]] (2 shared connections)
- [[Community 9]] (1 shared connections)

## Source Files

- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\backend\diagnostic_engine.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/diagnostic_engine.py)
- [backend\auth_service.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/auth_service.py)
- [backend\object_manager.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/object_manager.py)
- [backend\v4l2_capture.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/v4l2_capture.py)
- [backend\vision_engine.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/vision_engine.py)
- [frontend\src\components\GroundStation\PreFlightChecklist.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/GroundStation/PreFlightChecklist.tsx)
- [frontend\src\features\dashboard\TacticalLeafletMap.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/features/dashboard/TacticalLeafletMap.tsx)
- [scripts\diagnostic_engine.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/scripts/diagnostic_engine.py)
- [tests\validation\test_system_startup.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/validation/test_system_startup.py)
- [vision_brain\vision_brain.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/vision_brain/vision_brain.py)

## Audit Trail

- EXTRACTED: 263 (71%)
- INFERRED: 105 (29%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*