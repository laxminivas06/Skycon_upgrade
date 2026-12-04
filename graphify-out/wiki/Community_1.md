# Community 1

> 583 nodes · cohesion 0.01

## Key Concepts

- [now](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/features/dashboard/TacticalLeafletMap.tsx#L375) (138 connections)
- [MAVLinkService](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/mavlinkService.ts#L269) (109 connections)
- [.playBeep()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/audioService.ts#L28) (99 connections)
- [DashboardPage.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/features/dashboard/DashboardPage.tsx#L1) (57 connections)
- [MissionEngine](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/missionEngine.ts#L105) (51 connections)
- [.logDiagnostic()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/mavlinkService.ts#L721) (47 connections)
- [.setFlightMode()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/mavlinkService.ts#L3244) (43 connections)
- [.getTelemetry()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/mavlinkService.ts#L1004) (38 connections)
- [map](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/features/dashboard/TacticalLeafletMap.tsx#L252) (37 connections)
- [fetchWithFallback()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/apiClient.ts#L17) (36 connections)
- [CustomRouteService](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/customRouteService.ts#L37) (35 connections)
- [ReconDetectionService](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/reconDetectionService.ts#L63) (34 connections)
- [GroundStationMissionService](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/groundStationMissionService.ts#L122) (32 connections)
- [GroundStationDashboard.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/GroundStation/GroundStationDashboard.tsx#L1) (31 connections)
- [PhoneDroneMissionService](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/phoneDroneMissionService.ts#L112) (31 connections)
- [.notifyConnection()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/mavlinkService.ts#L5547) (30 connections)
- [.notifyTelemetry()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/mavlinkService.ts#L5542) (27 connections)
- [.sendArmCommand()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/mavlinkService.ts#L2927) (27 connections)
- [CircleTestService](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/circleTestService.ts#L14) (26 connections)
- [WaypointManager.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/features/dashboard/WaypointManager.tsx#L1) (26 connections)
- [.addStatusMessage()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/mavlinkService.ts#L1091) (26 connections)
- [.handleRawDetectionEvent()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/reconDetectionService.ts#L275) (26 connections)
- [.handleParsedMavlinkMessage()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/mavlinkService.ts#L1550) (22 connections)
- [.commandRTL()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/mavlinkService.ts#L4032) (20 connections)
- [.transitionTo()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/missionEngine.ts#L1392) (19 connections)
- *... and 558 more nodes in this community*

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
    class DiagnosticService {
        +diagnosticService.ts()
        +.getLastReport()
        +.isDiagnosticRunning()
        +.runCompleteDiagnostics()
        +.exportReportJSON()
        +.exportReportCSV()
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
    class MAVLinkService {
        +mavlinkService.ts()
        +.cancelPendingStreamRequests()
        +.startGcsHeartbeat()
        +.stopGcsHeartbeat()
        +.sendGcsHeartbeat()
        +.constructor()
        +.ingestCompanionTelemetry()
        +.logDiagnostic()
        +.handleUsbHostStateChange()
        +.startSerialDataCheck()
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
```

## Relationships

- [[Community 12]] (3 shared connections)
- [[Community 9]] (2 shared connections)
- [[Community 3]] (1 shared connections)

## Source Files

- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\frontend\src\App.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/App.tsx)
- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\frontend\src\components\Runner\RunnerDashboard.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Runner/RunnerDashboard.tsx)
- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\frontend\src\features\dashboard\AutonomousMissionControlCard.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/features/dashboard/AutonomousMissionControlCard.tsx)
- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\frontend\src\features\dashboard\CameraFeed.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/features/dashboard/CameraFeed.tsx)
- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\frontend\src\features\dashboard\DashboardPage.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/features/dashboard/DashboardPage.tsx)
- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\frontend\src\features\dashboard\MapPanel.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/features/dashboard/MapPanel.tsx)
- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\frontend\src\hooks\useDashboardTelemetry.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/hooks/useDashboardTelemetry.ts)
- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\frontend\src\services\circleTestService.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/circleTestService.ts)
- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\frontend\src\services\customRouteService.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/customRouteService.ts)
- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\frontend\src\services\diagnosticService.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/diagnosticService.ts)
- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\frontend\src\services\geofenceService.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/geofenceService.ts)
- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\frontend\src\services\groundStationMissionService.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/groundStationMissionService.ts)
- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\frontend\src\services\mavlinkService.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/mavlinkService.ts)
- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\frontend\src\services\missionEngine.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/missionEngine.ts)
- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\frontend\src\services\runnerCommService.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/runnerCommService.ts)
- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\frontend\src\services\transports\TransportManager.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/transports/TransportManager.ts)
- [frontend\src\components\Drone\UnifiedDroneCoreView.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Drone/UnifiedDroneCoreView.tsx)
- [frontend\src\components\GroundStation\CompactHomePointCard.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/GroundStation/CompactHomePointCard.tsx)
- [frontend\src\components\GroundStation\GoogleMapGroundStation.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/GroundStation/GoogleMapGroundStation.tsx)
- [frontend\src\components\GroundStation\GroundStationDashboard.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/GroundStation/GroundStationDashboard.tsx)

## Audit Trail

- EXTRACTED: 2195 (63%)
- INFERRED: 1313 (37%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*