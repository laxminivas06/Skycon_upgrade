# Barcode Scanning

> 46 nodes · cohesion 0.06

## Key Concepts

- [.connect()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/transports/WebUsbTransport.ts#L20) (24 connections)
- [QrVisionTelemetryCard.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/features/dashboard/QrVisionTelemetryCard.tsx#L1) (21 connections)
- [IntelligenceRepository](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/intelligence_repository.py#L27) (8 connections)
- [MissionRepository](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/mission_repository.py#L25) (8 connections)
- [playDualToneChime()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/features/dashboard/QrVisionTelemetryCard.tsx#L82) (6 connections)
- [.log_mission_event()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/persistence.py#L394) (5 connections)
- [.load_active_mission()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/mission_repository.py#L132) (4 connections)
- [registerDetection()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/features/dashboard/QrVisionTelemetryCard.tsx#L115) (4 connections)
- [._init_sqlite()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/intelligence_repository.py#L43) (3 connections)
- [._init_sqlite()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/mission_repository.py#L41) (3 connections)
- [.save_mission()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/mission_repository.py#L73) (3 connections)
- [intelligence_repository.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/intelligence_repository.py#L1) (2 connections)
- [mission_repository.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/mission_repository.py#L1) (2 connections)
- [.get_all_targets()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/intelligence_repository.py#L198) (2 connections)
- [.__init__()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/intelligence_repository.py#L32) (2 connections)
- [.log_packet()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/intelligence_repository.py#L178) (2 connections)
- [.save_spatial_cells_batch()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/intelligence_repository.py#L150) (2 connections)
- [.save_target()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/intelligence_repository.py#L105) (2 connections)
- [.__init__()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/mission_repository.py#L29) (2 connections)
- [.log_stage_event()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/mission_repository.py#L121) (2 connections)
- [._save_atomic_json()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/mission_repository.py#L163) (2 connections)
- [handleCopy()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/features/dashboard/QrVisionTelemetryCard.tsx#L213) (2 connections)
- [handleCustomQrAlert()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/features/dashboard/QrVisionTelemetryCard.tsx#L143) (2 connections)
- [handleReset()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/features/dashboard/QrVisionTelemetryCard.tsx#L223) (2 connections)
- [================================================================================](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/intelligence_repository.py#L1) (1 connections)
- *... and 21 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class IntelligenceRepository {
        +intelligence_repository.py()
        +.__init__()
        +._init_sqlite()
        +.save_target()
        +.save_spatial_cells_batch()
        +.log_packet()
        +.get_all_targets()
    }
    class MissionRepository {
        +mission_repository.py()
        +.__init__()
        +._init_sqlite()
        +.save_mission()
        +.log_stage_event()
        +.load_active_mission()
        +._save_atomic_json()
    }
```

## Relationships

- [[Community 23]] (5 shared connections)
- [[Community 6]] (1 shared connections)

## Source Files

- [backend\intelligence_repository.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/intelligence_repository.py)
- [backend\mission_repository.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/mission_repository.py)
- [backend\persistence.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/persistence.py)
- [frontend\src\features\dashboard\QrVisionTelemetryCard.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/features/dashboard/QrVisionTelemetryCard.tsx)
- [frontend\src\services\transports\WebUsbTransport.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/transports/WebUsbTransport.ts)

## Audit Trail

- EXTRACTED: 97 (71%)
- INFERRED: 40 (29%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*