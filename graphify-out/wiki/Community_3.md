# Community 3

> 414 nodes · cohesion 0.01

## Key Concepts

- [SKYCON HYBRID CONNECTIVITY & OFFLINE AUTONOMY COMPLETION REPORT](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/docs/reports/HYBRID_CONNECTIVITY_AND_OFFLINE_AUTONOMY_COMPLETION_REPORT.md#L1) (49 connections)
- [SKYCON Master System Roadmap (Phases 1 — 6)](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/docs/reports/SKYCON_UPDATED_MASTER_ROADMAP.md#L1) (49 connections)
- [SKYCON PHASE 6 COMPLETION REPORT](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/docs/reports/PHASE_6_COMPLETION_REPORT.md#L1) (44 connections)
- [SKYCON SYSTEM — SETUP, HARDWARE CONNECTION & USER MANUAL](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/docs/SKYCON_SETUP_CONNECTION_AND_USER_MANUAL.md#L1) (41 connections)
- [SKYCON Phase 4 Completion Report](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/docs/reports/PHASE_4_COMPLETION_REPORT.md#L1) (35 connections)
- [SKYCON Phase 5 Completion Report](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/docs/reports/PHASE_5_COMPLETION_REPORT.md#L1) (33 connections)
- [SKYCON Phase 2: Pre-Implementation Architecture, Storage & API Review](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/docs/reports/PHASE_2_PRE_IMPLEMENTATION_REPORT.md#L1) (32 connections)
- [SKYCON Phase 6 Pre-Implementation Report](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/docs/reports/PHASE_6_PRE_IMPLEMENTATION_REPORT.md#L1) (32 connections)
- [SKYCON PHASE 7 COMPLETION REPORT](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/docs/reports/PHASE_7_COMPLETION_REPORT.md#L1) (31 connections)
- [SKYCON — COMPLETE AUTOMATED TEST RESULTS & VALIDATION MATRIX](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/docs/testing/TEST_RESULTS.md#L1) (29 connections)
- [SKYCON HYBRID CONNECTIVITY & OFFLINE AUTONOMY PRE-IMPLEMENTATION REPORT](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/docs/reports/HYBRID_CONNECTIVITY_PRE_IMPLEMENTATION_REPORT.md#L1) (28 connections)
- [SKYCON PHASE 7 PRE-VALIDATION AUDIT & READINESS REPORT](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/docs/reports/PHASE_7_PRE_VALIDATION_REPORT.md#L1) (28 connections)
- [SKYCON — RASPBERRY PI MOBILE HOTSPOT CONNECTIVITY & RECONNECTION REPORT](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/docs/reports/RASPBERRY_PI_MOBILE_HOTSPOT_CONNECTIVITY_REPORT.md#L1) (24 connections)
- [SKYCON System — Repository Structure Guide](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/docs/architecture/REPOSITORY_STRUCTURE.md#L1) (21 connections)
- [SKYCON Phase 5 Pre-Implementation Report](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/docs/reports/PHASE_5_PRE_IMPLEMENTATION_REPORT.md#L1) (21 connections)
- [SKYCON — SAFETY GATE VERIFICATION CHECKLIST (GATES A – E)](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/docs/testing/SAFETY_GATE_CHECKLIST.md#L1) (19 connections)
- [Simulates realistic telemetry dynamics at 10 Hz.](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/mavlink_multiplexer.py#L1520) (17 connections)
- [SKYCON Phase 4 Pre-Implementation Report](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/docs/reports/PHASE_4_PRE_IMPLEMENTATION_REPORT.md#L1) (16 connections)
- [Marks spatial grid cells within camera optical footprint as SCANNED.](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/mission_engine.py#L740) (14 connections)
- [================================================================================](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/test_phase5_mission_navigation.py#L1) (14 connections)
- [Dispatches outbound HTTP POST to remote cloud endpoint.](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/cloud_sync.py#L256) (13 connections)
- [SKYCON — NETWORK ARCHITECTURE & RESILIENT RECOVERY](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/docs/deployment/NETWORK_RECOVERY.md#L1) (13 connections)
- [Returns comprehensive real-time streaming diagnostics.](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/stream_capture.py#L557) (13 connections)
- [Transforms pixel centroid (u, v) into 3D attitude-compensated WGS84 target coord](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/georeferencing.py#L293) (12 connections)
- [SKYCON Phase 5 Test Plan](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/docs/reports/PHASE_5_TEST_PLAN.md#L1) (11 connections)
- *... and 389 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class ReconWaypoint {
        +coverage_planner.py()
        +.to_dict()
        +.to_mavlink_item()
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
```

## Relationships

- [[Community 2]] (950 shared connections)
- [[Community 4]] (26 shared connections)
- [[Community 1]] (16 shared connections)
- [[Community 6]] (15 shared connections)
- [[Community 11]] (14 shared connections)
- [[Community 7]] (6 shared connections)
- [[Community 28]] (5 shared connections)
- [[Community 10]] (1 shared connections)
- [[Community 17]] (1 shared connections)

## Source Files

- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\tests\validation\test_mission_upload.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/validation/test_mission_upload.py)
- [backend\auth_service.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/auth_service.py)
- [backend\cloud_sync.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/cloud_sync.py)
- [backend\coverage_planner.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/coverage_planner.py)
- [backend\coverage_tracker.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/coverage_tracker.py)
- [backend\georeferencing.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/georeferencing.py)
- [backend\hardware_verification.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/hardware_verification.py)
- [backend\logging_config.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/logging_config.py)
- [backend\mavlink_multiplexer.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/mavlink_multiplexer.py)
- [backend\mission_engine.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/mission_engine.py)
- [backend\network_manager.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/network_manager.py)
- [backend\qr_detector.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/qr_detector.py)
- [backend\route_validator.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/route_validator.py)
- [backend\simple_json_store.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/simple_json_store.py)
- [backend\spatial_grid.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/spatial_grid.py)
- [backend\spiral_planner.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/spiral_planner.py)
- [backend\stream_capture.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/stream_capture.py)
- [backend\system_health.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/system_health.py)
- [backend\telemetry_sync.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/telemetry_sync.py)
- [backend\v4l2_capture.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/v4l2_capture.py)

## Audit Trail

- EXTRACTED: 748 (60%)
- INFERRED: 506 (40%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*