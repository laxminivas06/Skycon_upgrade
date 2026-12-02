# Flight Control Systems

> 81 nodes · cohesion 0.04

## Key Concepts

- [CustomRouteService](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/customRouteService.ts#L37) (35 connections)
- [MissionConfigurationCard.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/GroundStation/MissionConfigurationCard.tsx#L1) (27 connections)
- [.rebuildMission()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/customRouteService.ts#L262) (15 connections)
- [.addEvent()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/eventLogService.ts#L49) (12 connections)
- [TelemetryLog.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/features/dashboard/TelemetryLog.tsx#L1) (11 connections)
- [EventLogService](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/eventLogService.ts#L17) (10 connections)
- [.startExecution()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/customRouteService.ts#L574) (9 connections)
- [.notifyProgress()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/customRouteService.ts#L94) (7 connections)
- [.getProgress()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/customRouteService.ts#L103) (5 connections)
- [.clearRoute()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/customRouteService.ts#L207) (4 connections)
- [.handleRouteCompleted()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/customRouteService.ts#L720) (4 connections)
- [.handleTargetReached()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/customRouteService.ts#L688) (4 connections)
- [.notifyMission()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/customRouteService.ts#L99) (4 connections)
- [.stopExecution()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/customRouteService.ts#L731) (4 connections)
- [.initDefaultLogs()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/eventLogService.ts#L85) (4 connections)
- [.notify()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/eventLogService.ts#L80) (4 connections)
- [.goToTarget()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/customRouteService.ts#L742) (3 connections)
- [.interpolateLine()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/customRouteService.ts#L234) (3 connections)
- [.reverseRoute()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/customRouteService.ts#L223) (3 connections)
- [.setMissionAltitude()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/customRouteService.ts#L137) (3 connections)
- [.setMissionSpeed()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/customRouteService.ts#L147) (3 connections)
- [.setWaypointSpacing()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/customRouteService.ts#L127) (3 connections)
- [.clearEvents()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/eventLogService.ts#L75) (3 connections)
- [.constructor()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/eventLogService.ts#L30) (3 connections)
- [.formatTime()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/eventLogService.ts#L41) (3 connections)
- *... and 56 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class CustomRouteService {
        +customRouteService.ts()
        +.constructor()
        +.restorePersistedSettings()
        +.subscribeProgress()
        +.subscribeMission()
        +.notifyProgress()
        +.notifyMission()
        +.getProgress()
        +.setWaypointSpacing()
        +.getWaypointSpacing()
    }
    class EventLogService {
        +eventLogService.ts()
        +.constructor()
        +.formatTime()
        +.addEvent()
        +.getEvents()
        +.subscribeEvents()
        +.clearEvents()
        +.notify()
        +.initDefaultLogs()
        +.setupListeners()
    }
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\frontend\src\services\customRouteService.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/customRouteService.ts)
- [frontend\src\components\GroundStation\MissionConfigurationCard.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/GroundStation/MissionConfigurationCard.tsx)
- [frontend\src\features\dashboard\TelemetryLog.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/features/dashboard/TelemetryLog.tsx)
- [frontend\src\services\eventLogService.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/eventLogService.ts)

## Audit Trail

- EXTRACTED: 216 (82%)
- INFERRED: 46 (18%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*