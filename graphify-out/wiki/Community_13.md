# Community 13

> 128 nodes · cohesion 0.02

## Key Concepts

- [DroneCameraStreamService](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/droneCameraStreamService.ts#L63) (35 connections)
- [TargetDetectionEngine](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/targetDetectionEngine.ts#L163) (30 connections)
- [UnifiedCameraIntelligenceModal.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Mission/UnifiedCameraIntelligenceModal.tsx#L1) (23 connections)
- [LiveVideoFeed.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/GroundStation/LiveVideoFeed.tsx#L1) (14 connections)
- [.processFrame()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/targetDetectionEngine.ts#L1054) (13 connections)
- [DronePortStreamingService](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/dronePortStreamingService.ts#L26) (12 connections)
- [.handleIncomingPayload()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/droneCameraStreamService.ts#L494) (9 connections)
- [.sendPayload()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/droneCameraStreamService.ts#L235) (8 connections)
- [.startPublishing()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/droneCameraStreamService.ts#L261) (8 connections)
- [.startStreaming()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/dronePortStreamingService.ts#L96) (8 connections)
- [.startSubscribing()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/droneCameraStreamService.ts#L462) (7 connections)
- [.stopStreaming()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/dronePortStreamingService.ts#L119) (7 connections)
- [.captureAreaSnapshot()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/targetDetectionEngine.ts#L641) (7 connections)
- [toggleBroadcast()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Drone/UnifiedDroneCoreView.tsx#L216) (6 connections)
- [.initWebSocket()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/droneCameraStreamService.ts#L160) (5 connections)
- [.reconnect()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/droneCameraStreamService.ts#L758) (5 connections)
- [.stopPublishing()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/droneCameraStreamService.ts#L302) (5 connections)
- [.updateStatus()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/droneCameraStreamService.ts#L671) (5 connections)
- [droneCameraStreamService.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/droneCameraStreamService.ts#L1) (5 connections)
- [getZxingBarcodeReader()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/targetDetectionEngine.ts#L143) (5 connections)
- [.notifyCapturedImages()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/targetDetectionEngine.ts#L243) (5 connections)
- [.scanCapturedImagesForQR()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/targetDetectionEngine.ts#L735) (5 connections)
- [.captureAndSendSingleFrame()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/droneCameraStreamService.ts#L434) (4 connections)
- [.checkSubscriberLiveness()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/droneCameraStreamService.ts#L637) (4 connections)
- [.getMetrics()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/droneCameraStreamService.ts#L725) (4 connections)
- *... and 103 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class DroneCameraStreamService {
        +droneCameraStreamService.ts()
        +.constructor()
        +.initBroadcastChannel()
        +.getRelayWebSocketUrl()
        +.initWebSocket()
        +.scheduleWsReconnect()
        +.setAirGapped()
        +.getAirGapped()
        +.sendPayload()
        +.startPublishing()
    }
    class DronePortStreamingService {
        +dronePortStreamingService.ts()
        +.constructor()
        +.initStatusListener()
        +.getStreamState()
        +.isStreaming()
        +.isUserRequested()
        +.startStreaming()
        +.stopStreaming()
        +.toggleStreaming()
        +.subscribe()
    }
    class TargetDetectionEngine {
        +targetDetectionEngine.ts()
        +.setMode()
        +.getMode()
        +.setDeduplicationWindowMs()
        +.getDeduplicationWindowMs()
        +.setBlurThreshold()
        +.getBlurThreshold()
        +.subscribeVerifiedTarget()
        +.subscribeCandidate()
        +.getCapturedImages()
    }
```

## Relationships

- [[Community 2]] (1 shared connections)

## Source Files

- [frontend\src\components\Drone\UnifiedDroneCoreView.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Drone/UnifiedDroneCoreView.tsx)
- [frontend\src\components\GroundStation\LiveVideoFeed.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/GroundStation/LiveVideoFeed.tsx)
- [frontend\src\components\Mission\UnifiedCameraIntelligenceModal.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Mission/UnifiedCameraIntelligenceModal.tsx)
- [frontend\src\services\droneCameraStreamService.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/droneCameraStreamService.ts)
- [frontend\src\services\dronePortStreamingService.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/dronePortStreamingService.ts)
- [frontend\src\services\phoneDroneMissionService.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/phoneDroneMissionService.ts)
- [frontend\src\services\targetDetectionEngine.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/targetDetectionEngine.ts)

## Audit Trail

- EXTRACTED: 366 (88%)
- INFERRED: 52 (12%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*