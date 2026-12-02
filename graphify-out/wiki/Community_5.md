# Community 5

> 229 nodes · cohesion 0.02

## Key Concepts

- [MAVLinkService](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/mavlinkService.ts#L269) (109 connections)
- [.logDiagnostic()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/mavlinkService.ts#L721) (47 connections)
- [.setFlightMode()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/mavlinkService.ts#L3242) (43 connections)
- [fetchWithFallback()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/apiClient.ts#L17) (35 connections)
- [GroundStationDashboard.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/GroundStation/GroundStationDashboard.tsx#L1) (31 connections)
- [.notifyConnection()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/mavlinkService.ts#L5520) (30 connections)
- [.notifyTelemetry()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/mavlinkService.ts#L5515) (27 connections)
- [.sendArmCommand()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/mavlinkService.ts#L2925) (27 connections)
- [.addStatusMessage()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/mavlinkService.ts#L1091) (26 connections)
- [SpatialIntelligenceService](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/spatialIntelligenceService.ts#L184) (26 connections)
- [.handleParsedMavlinkMessage()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/mavlinkService.ts#L1548) (22 connections)
- [.commandRTL()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/mavlinkService.ts#L4030) (20 connections)
- [.sendDisarmCommand()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/mavlinkService.ts#L3094) (18 connections)
- [.commandTakeoff()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/mavlinkService.ts#L3379) (17 connections)
- [.isReady()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/transports/WebUsbTransport.ts#L129) (17 connections)
- [.handleUsbHostStateChange()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/mavlinkService.ts#L733) (15 connections)
- [.uploadMissionWaypoints()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/mavlinkService.ts#L4272) (14 connections)
- [.sendBytes()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/usbHostService.ts#L128) (14 connections)
- [.isDirectByteTransportOpen()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/mavlinkService.ts#L1234) (13 connections)
- [.sendMavlinkCommandLong()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/mavlinkService.ts#L5102) (13 connections)
- [WebUsbTransport](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/transports/WebUsbTransport.ts#L3) (13 connections)
- [FlightControllerCard.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/GroundStation/FlightControllerCard.tsx#L1) (12 connections)
- [.commandVerticalAltitude()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/mavlinkService.ts#L3712) (12 connections)
- [.setCurrentMissionItem()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/mavlinkService.ts#L3899) (12 connections)
- [.setTargetAltitude()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/mavlinkService.ts#L3677) (12 connections)
- *... and 204 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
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
    class SpatialIntelligenceService {
        +spatialIntelligenceService.ts()
        +.constructor()
        +.subscribeSpatial()
        +.subscribeStage()
        +.subscribeDiagnostics()
        +.getSpatialData()
        +.getStageStatus()
        +.getDiagnostics()
        +.configureMission()
        +.startStageA()
    }
    class WebUsbTransport {
        +WebUsbTransport.ts()
        +.isAvailable()
        +.connect()
        +.startReader()
        +.disconnect()
        +.isConnected()
        +.isReady()
        +.send()
        +.subscribeData()
        +.subscribeState()
    }
```

## Relationships

- [[Community 2]] (3 shared connections)
- [[Community 14]] (1 shared connections)
- [[Community 10]] (1 shared connections)

## Source Files

- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\frontend\src\features\dashboard\DashboardPage.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/features/dashboard/DashboardPage.tsx)
- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\frontend\src\hooks\useDashboardTelemetry.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/hooks/useDashboardTelemetry.ts)
- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\frontend\src\services\diagnosticService.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/diagnosticService.ts)
- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\frontend\src\services\geofenceService.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/geofenceService.ts)
- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\frontend\src\services\mavlinkService.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/mavlinkService.ts)
- [frontend\src\components\Drone\PixhawkConnectionCard.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Drone/PixhawkConnectionCard.tsx)
- [frontend\src\components\GroundStation\FlightControllerCard.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/GroundStation/FlightControllerCard.tsx)
- [frontend\src\components\GroundStation\GroundStationDashboard.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/GroundStation/GroundStationDashboard.tsx)
- [frontend\src\components\Mission\LawnmowerGridUploader.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Mission/LawnmowerGridUploader.tsx)
- [frontend\src\components\common\ControlModePanel.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/common/ControlModePanel.tsx)
- [frontend\src\components\common\DiagnosticTranslator.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/common/DiagnosticTranslator.tsx)
- [frontend\src\components\common\PreArmChecksPanel.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/common/PreArmChecksPanel.tsx)
- [frontend\src\services\apiClient.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/apiClient.ts)
- [frontend\src\services\spatialIntelligenceService.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/spatialIntelligenceService.ts)
- [frontend\src\services\transports\TransportManager.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/transports/TransportManager.ts)
- [frontend\src\services\transports\WebUsbTransport.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/transports/WebUsbTransport.ts)
- [frontend\src\services\usbHostService.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/usbHostService.ts)

## Audit Trail

- EXTRACTED: 1004 (76%)
- INFERRED: 317 (24%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*