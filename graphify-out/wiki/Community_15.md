# Community 15

> 99 nodes · cohesion 0.03

## Key Concepts

- [MissionMapDrawer.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Mission/MissionMapDrawer.tsx#L1) (28 connections)
- [SearchEngine](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/searchEngine/SearchEngine.ts#L49) (21 connections)
- [.notify()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/searchEngine/SearchEngine.ts#L487) (13 connections)
- [TelemetryLog.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/features/dashboard/TelemetryLog.tsx#L1) (11 connections)
- [calculateGroundCoverage()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/searchEngine/BaseSearchAlgorithm.ts#L28) (10 connections)
- [EventLogService](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/eventLogService.ts#L17) (10 connections)
- [.generateSearchPath()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/searchEngine/GridSearch.ts#L15) (10 connections)
- [BaseSearchAlgorithm.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/searchEngine/BaseSearchAlgorithm.ts#L1) (9 connections)
- [.generateSearchPath()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/searchEngine/PerimeterSearch.ts#L15) (9 connections)
- [.generateSearchPath()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/searchEngine/TangentialSearch.ts#L21) (9 connections)
- [.generatePath()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/searchEngine/SearchEngine.ts#L183) (8 connections)
- [getDistanceMeters()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/searchEngine/BaseSearchAlgorithm.ts#L88) (7 connections)
- [.setupListeners()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/eventLogService.ts#L105) (7 connections)
- [metersToLatLng()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/searchEngine/BaseSearchAlgorithm.ts#L69) (6 connections)
- [.handleInspectionQRNotFound()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/searchEngine/SearchEngine.ts#L448) (6 connections)
- [.updateConfig()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/searchEngine/SearchEngine.ts#L148) (6 connections)
- [.generateSearchPath()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/searchEngine/SpiralSearch.ts#L15) (6 connections)
- [clampWaypointsToPolygon()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/searchEngine/BaseSearchAlgorithm.ts#L141) (5 connections)
- [GridSearch](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/searchEngine/GridSearch.ts#L10) (5 connections)
- [render()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Mission/MissionMapDrawer.tsx#L172) (5 connections)
- [.startSearch()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/searchEngine/SearchEngine.ts#L215) (5 connections)
- [calculatePolygonAreaMeters()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/searchEngine/BaseSearchAlgorithm.ts#L110) (4 connections)
- [getPolygonCentroid()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/searchEngine/BaseSearchAlgorithm.ts#L123) (4 connections)
- [.subscribeBox()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/boxDetectionService.ts#L30) (4 connections)
- [.initDefaultLogs()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/eventLogService.ts#L85) (4 connections)
- *... and 74 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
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
    class GridSearch {
        +GridSearch.ts()
        +.generateSearchPath()
        +.generateCrossGridSearchPath()
        +.generateMultiDirectionalSearchPath()
        +.getFallbackEmptyPath()
    }
    class PerimeterSearch {
        +PerimeterSearch.ts()
        +.generateSearchPath()
        +.getFallbackEmptyPath()
    }
    class SearchEngine {
        +SearchEngine.ts()
        +.constructor()
        +.subscribe()
        +.getStatus()
        +.getConfig()
        +.updateConfig()
        +.getAlgorithm()
        +.generatePath()
        +.getActivePath()
        +.startSearch()
    }
    class SpiralSearch {
        +SpiralSearch.ts()
        +.generateSearchPath()
    }
    class TangentialSearch {
        +TangentialSearch.ts()
        +.generateSearchPath()
    }
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [frontend\src\components\Mission\MissionMapDrawer.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Mission/MissionMapDrawer.tsx)
- [frontend\src\features\dashboard\TelemetryLog.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/features/dashboard/TelemetryLog.tsx)
- [frontend\src\services\boxDetectionService.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/boxDetectionService.ts)
- [frontend\src\services\eventLogService.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/eventLogService.ts)
- [frontend\src\services\searchEngine\BaseSearchAlgorithm.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/searchEngine/BaseSearchAlgorithm.ts)
- [frontend\src\services\searchEngine\GridSearch.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/searchEngine/GridSearch.ts)
- [frontend\src\services\searchEngine\PerimeterSearch.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/searchEngine/PerimeterSearch.ts)
- [frontend\src\services\searchEngine\SearchEngine.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/searchEngine/SearchEngine.ts)
- [frontend\src\services\searchEngine\SpiralSearch.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/searchEngine/SpiralSearch.ts)
- [frontend\src\services\searchEngine\TangentialSearch.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/searchEngine/TangentialSearch.ts)
- [frontend\src\services\visionService.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/visionService.ts)

## Audit Trail

- EXTRACTED: 250 (70%)
- INFERRED: 107 (30%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*