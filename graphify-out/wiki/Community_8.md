# Community 8

> 163 nodes · cohesion 0.02

## Key Concepts

- [map](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/features/dashboard/TacticalLeafletMap.tsx#L252) (35 connections)
- [MissionHistoryModal.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/History/MissionHistoryModal.tsx#L1) (30 connections)
- [MissionMapDrawer.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Mission/MissionMapDrawer.tsx#L1) (28 connections)
- [VisionHeatmapService](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/visionHeatmapService.ts#L49) (14 connections)
- [LawnmowerGridUploader.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Mission/LawnmowerGridUploader.tsx#L1) (11 connections)
- [calculateGroundCoverage()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/searchEngine/BaseSearchAlgorithm.ts#L28) (10 connections)
- [.generateSearchPath()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/searchEngine/GridSearch.ts#L15) (10 connections)
- [BaseSearchAlgorithm.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/searchEngine/BaseSearchAlgorithm.ts#L1) (9 connections)
- [spiralPlanner.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/spiralPlanner.ts#L1) (9 connections)
- [.generateSearchPath()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/searchEngine/PerimeterSearch.ts#L15) (9 connections)
- [StorageService](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/storageService.ts#L6) (9 connections)
- [.generateSearchPath()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/searchEngine/TangentialSearch.ts#L21) (9 connections)
- [getDistanceMeters()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/searchEngine/BaseSearchAlgorithm.ts#L88) (7 connections)
- [AIChatPanel.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/features/dashboard/AIChatPanel.tsx#L1) (7 connections)
- [planArchimedeanSpiral()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/spiralPlanner.ts#L187) (7 connections)
- [metersToLatLng()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/searchEngine/BaseSearchAlgorithm.ts#L69) (6 connections)
- [DiagnosticService](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/diagnosticService.ts#L86) (6 connections)
- [lawnmowerGridService.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/lawnmowerGridService.ts#L1) (6 connections)
- [generateLawnmowerGrid()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/lawnmowerGridService.ts#L99) (6 connections)
- [.generateSearchPath()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/searchEngine/SpiralSearch.ts#L15) (6 connections)
- [.getMissionLogs()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/storageService.ts#L7) (6 connections)
- [clampWaypointsToPolygon()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/searchEngine/BaseSearchAlgorithm.ts#L141) (5 connections)
- [GridSearch](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/searchEngine/GridSearch.ts#L10) (5 connections)
- [render()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Mission/MissionMapDrawer.tsx#L172) (5 connections)
- [.refreshData()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/visionHeatmapService.ts#L125) (5 connections)
- *... and 138 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class DiagnosticService {
        +diagnosticService.ts()
        +.getLastReport()
        +.isDiagnosticRunning()
        +.runCompleteDiagnostics()
        +.exportReportJSON()
        +.exportReportCSV()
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
    class SpiralSearch {
        +SpiralSearch.ts()
        +.generateSearchPath()
    }
    class StorageService {
        +storageService.ts()
        +.getMissionLogs()
        +.saveMissionLog()
        +.deleteMissionLog()
        +.clearLogs()
        +.getNextMissionNumber()
        +.exportLogsAsJSON()
        +.exportLogsAsCSV()
        +.downloadFile()
    }
    class TangentialSearch {
        +TangentialSearch.ts()
        +.generateSearchPath()
    }
    class VisionHeatmapService {
        +visionHeatmapService.ts()
        +.constructor()
        +.initSocketListener()
        +.startPolling()
        +.refreshData()
        +.handleHeatmapUpdate()
        +.handleObjectsUpdate()
        +.getLatestHeatmap()
        +.getObjects()
        +.getObjectQueue()
    }
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\frontend\src\services\diagnosticService.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/diagnosticService.ts)
- [frontend\src\components\History\MissionHistoryModal.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/History/MissionHistoryModal.tsx)
- [frontend\src\components\Mission\LawnmowerGridUploader.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Mission/LawnmowerGridUploader.tsx)
- [frontend\src\components\Mission\MissionMapDrawer.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Mission/MissionMapDrawer.tsx)
- [frontend\src\components\ModeSelector.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/ModeSelector.tsx)
- [frontend\src\components\common\ModeSelectorBar.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/common/ModeSelectorBar.tsx)
- [frontend\src\features\dashboard\AIChatPanel.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/features/dashboard/AIChatPanel.tsx)
- [frontend\src\features\dashboard\Sidebar.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/features/dashboard/Sidebar.tsx)
- [frontend\src\features\dashboard\TacticalLeafletMap.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/features/dashboard/TacticalLeafletMap.tsx)
- [frontend\src\services\lawnmowerGridService.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/lawnmowerGridService.ts)
- [frontend\src\services\searchEngine\BaseSearchAlgorithm.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/searchEngine/BaseSearchAlgorithm.ts)
- [frontend\src\services\searchEngine\GridSearch.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/searchEngine/GridSearch.ts)
- [frontend\src\services\searchEngine\PerimeterSearch.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/searchEngine/PerimeterSearch.ts)
- [frontend\src\services\searchEngine\SpiralSearch.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/searchEngine/SpiralSearch.ts)
- [frontend\src\services\searchEngine\TangentialSearch.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/searchEngine/TangentialSearch.ts)
- [frontend\src\services\spiralPlanner.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/spiralPlanner.ts)
- [frontend\src\services\storageService.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/storageService.ts)
- [frontend\src\services\visionHeatmapService.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/visionHeatmapService.ts)

## Audit Trail

- EXTRACTED: 351 (72%)
- INFERRED: 134 (28%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*