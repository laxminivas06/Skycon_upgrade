# Community 2

> 417 nodes · cohesion 0.01

## Key Concepts

- [now](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/features/dashboard/TacticalLeafletMap.tsx#L375) (137 connections)
- [.playBeep()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/audioService.ts#L28) (99 connections)
- [DashboardPage.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/features/dashboard/DashboardPage.tsx#L1) (57 connections)
- [MissionEngine](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/missionEngine.ts#L105) (51 connections)
- [.getTelemetry()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/mavlinkService.ts#L1004) (38 connections)
- [ReconDetectionService](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/reconDetectionService.ts#L63) (34 connections)
- [GroundStationMissionService](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/groundStationMissionService.ts#L122) (32 connections)
- [PhoneDroneMissionService](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/phoneDroneMissionService.ts#L112) (31 connections)
- [CircleTestService](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/circleTestService.ts#L14) (26 connections)
- [WaypointManager.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/features/dashboard/WaypointManager.tsx#L1) (26 connections)
- [.handleRawDetectionEvent()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/reconDetectionService.ts#L275) (26 connections)
- [SearchEngine](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/searchEngine/SearchEngine.ts#L49) (21 connections)
- [.transitionTo()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/missionEngine.ts#L1392) (19 connections)
- [.triggerHaptic()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/audioService.ts#L99) (18 connections)
- [.getHomePoint()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/mavlinkService.ts#L1018) (18 connections)
- [.startGroundStationMission()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/groundStationMissionService.ts#L1511) (17 connections)
- [.flyToPosition()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/mavlinkService.ts#L3634) (17 connections)
- [.executeMission()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/circleTestService.ts#L351) (16 connections)
- [.notifyState()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/circleTestService.ts#L177) (15 connections)
- [.getConnectionState()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/mavlinkService.ts#L1008) (15 connections)
- [RunnerCommService](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/runnerCommService.ts#L7) (15 connections)
- [showNotification()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/features/dashboard/DashboardPage.tsx#L267) (14 connections)
- [.triggerEmergencyRTL()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/missionEngine.ts#L1237) (14 connections)
- [.transitionTo()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/phoneDroneMissionService.ts#L889) (14 connections)
- [AudioService](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/audioService.ts#L3) (13 connections)
- *... and 392 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class AdaptiveSearch {
        +AdaptiveSearch.ts()
        +.constructor()
        +.generateSearchPath()
        +.generateTargetInspectionWaypoint()
        +.generateResumeWaypoint()
    }
    class AudioService {
        +audioService.ts()
        +.initCtx()
        +.setMuted()
        +.getMuted()
        +.playBeep()
        +.playQrDetected()
        +.playTargetLock()
        +.playQrSuccess()
        +.playRunnerAck()
        +.playRtlAlert()
    }
    class CircleTestService {
        +circleTestService.ts()
        +.constructor()
        +.getConfig()
        +.getState()
        +.setDiameter()
        +.setAltitude()
        +.setLaps()
        +.setFlightSpeed()
        +.setDirection()
        +.subscribeState()
    }
    class GroundStationMissionService {
        +groundStationMissionService.ts()
        +.subscribe()
        +.notify()
        +.getCurrentMission()
        +.clearMission()
        +.deleteMission()
        +.setDrawingTool()
        +.getDrawingTool()
        +.updateMissionAltitude()
        +.subscribeDrawingTool()
    }
    class MissionEngine {
        +missionEngine.ts()
        +.constructor()
        +.restoreAutonomousConfig()
        +.persistAutonomousConfig()
        +.restorePersistentState()
        +.persistState()
        +.clearPersistentState()
        +.initListeners()
        +.startFailsafeWatchdog()
        +.handleCriticalFailure()
    }
    class PhoneDroneMissionService {
        +phoneDroneMissionService.ts()
        +.constructor()
        +.initTelemetrySubscription()
        +.initTargetDetectionSubscription()
        +.startContainmentWatchdog()
        +.startHeartbeatWatchdog()
        +.subscribeProgress()
        +.getProgress()
        +.setConfig()
        +.getConfig()
    }
    class ReconDetectionService {
        +reconDetectionService.ts()
        +.setAirGapped()
        +.isAirGappedMode()
        +.constructor()
        +.initRetryQueue()
        +.persistRetryQueue()
        +.flushRetryQueue()
        +.restorePersistedDetections()
        +.persistDetections()
        +.initTelemetrySubscription()
    }
    class RunnerCommService {
        +runnerCommService.ts()
        +.constructor()
        +.initChannel()
        +.subscribeMessages()
        +.subscribeState()
        +.getState()
        +.setSignalStrength()
        +.sendQRToRunner()
        +.sendAckToDrone()
        +.broadcast()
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
```

## Relationships

- [[Community 14]] (2 shared connections)
- [[Community 10]] (1 shared connections)

## Source Files

- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\frontend\src\components\Runner\RunnerDashboard.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Runner/RunnerDashboard.tsx)
- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\frontend\src\features\dashboard\AutonomousMissionControlCard.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/features/dashboard/AutonomousMissionControlCard.tsx)
- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\frontend\src\features\dashboard\CameraFeed.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/features/dashboard/CameraFeed.tsx)
- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\frontend\src\features\dashboard\DashboardPage.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/features/dashboard/DashboardPage.tsx)
- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\frontend\src\features\dashboard\ManualMissionControlCard.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/features/dashboard/ManualMissionControlCard.tsx)
- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\frontend\src\features\dashboard\MapPanel.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/features/dashboard/MapPanel.tsx)
- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\frontend\src\services\circleTestService.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/circleTestService.ts)
- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\frontend\src\services\customRouteService.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/customRouteService.ts)
- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\frontend\src\services\geofenceService.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/geofenceService.ts)
- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\frontend\src\services\groundStationMissionService.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/groundStationMissionService.ts)
- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\frontend\src\services\mavlinkService.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/mavlinkService.ts)
- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\frontend\src\services\missionEngine.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/missionEngine.ts)
- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\frontend\src\services\runnerCommService.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/runnerCommService.ts)
- [frontend\src\App.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/App.tsx)
- [frontend\src\components\GroundStation\CompactHomePointCard.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/GroundStation/CompactHomePointCard.tsx)
- [frontend\src\components\GroundStation\GoogleMapGroundStation.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/GroundStation/GoogleMapGroundStation.tsx)
- [frontend\src\components\GroundStation\GroundStationDashboard.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/GroundStation/GroundStationDashboard.tsx)
- [frontend\src\components\GroundStation\MissionConfigurationCard.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/GroundStation/MissionConfigurationCard.tsx)
- [frontend\src\components\Mission\AutonomousMissionConfigModal.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Mission/AutonomousMissionConfigModal.tsx)
- [frontend\src\components\Mission\CircleTestMissionModal.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Mission/CircleTestMissionModal.tsx)

## Audit Trail

- EXTRACTED: 1323 (57%)
- INFERRED: 1012 (43%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*