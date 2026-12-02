# Community 12

> 130 nodes · cohesion 0.03

## Key Concepts

- [VisionService](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/visionService.ts#L29) (39 connections)
- [DroneDashboard.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Drone/DroneDashboard.tsx#L1) (27 connections)
- [AutonomousEdgeDroneCoreService](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/autonomousEdgeDroneCoreService.ts#L62) (26 connections)
- [CameraVisionHUD.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Drone/CameraVisionHUD.tsx#L1) (21 connections)
- [.setDroneCoreStatus()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/reconDetectionService.ts#L849) (15 connections)
- [SAE India Autonomous Drone Mission & Telemetry System — Project Rules & Context](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/GEMINI.md#L1) (14 connections)
- [.getCameraState()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/visionService.ts#L131) (11 connections)
- [.handleSuccessfulDecode()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/autonomousEdgeDroneCoreService.ts#L586) (10 connections)
- [BoxDetectionService](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/boxDetectionService.ts#L10) (10 connections)
- [.startMission()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/autonomousEdgeDroneCoreService.ts#L162) (9 connections)
- [.transitionState()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/autonomousEdgeDroneCoreService.ts#L232) (9 connections)
- [.stepApproachingState()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/autonomousEdgeDroneCoreService.ts#L474) (8 connections)
- [.stepDecodingState()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/autonomousEdgeDroneCoreService.ts#L516) (8 connections)
- [.notifyCameraState()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/visionService.ts#L881) (8 connections)
- [.handleCandidateIdentified()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/autonomousEdgeDroneCoreService.ts#L397) (7 connections)
- [.startCamera()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/visionService.ts#L217) (7 connections)
- [.stepSearchingState()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/autonomousEdgeDroneCoreService.ts#L370) (6 connections)
- [.stepTargetDetectedState()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/autonomousEdgeDroneCoreService.ts#L442) (6 connections)
- [.analyzeFrameForBox()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/boxDetectionService.ts#L44) (6 connections)
- [.executeActiveStateStep()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/autonomousEdgeDroneCoreService.ts#L345) (5 connections)
- [.stopMission()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/autonomousEdgeDroneCoreService.ts#L209) (5 connections)
- [handleToggleCamera()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Drone/DroneDashboard.tsx#L209) (5 connections)
- [startCamera()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Drone/DroneDashboard.tsx#L112) (5 connections)
- [.setAutoZoom()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/visionService.ts#L168) (5 connections)
- [.applyZoomToHardwareOrCanvas()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/autonomousEdgeDroneCoreService.ts#L305) (4 connections)
- *... and 105 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class AutonomousEdgeDroneCoreService {
        +autonomousEdgeDroneCoreService.ts()
        +.constructor()
        +.subscribeState()
        +.getProgress()
        +.getState()
        +.isAirGapped()
        +.notify()
        +.startMission()
        +.stopMission()
        +.transitionState()
    }
    class BoxDetectionService {
        +boxDetectionService.ts()
        +.constructor()
        +.subscribeBox()
        +.getLatestBox()
        +.analyzeFrameForBox()
        +.smoothDetection()
        +.computeBoxMetrics()
        +.triggerSimulatedBox()
        +.getEmptyDetection()
        +.notify()
    }
    class VisionService {
        +visionService.ts()
        +.constructor()
        +.checkInitialPermissionState()
        +.isPermissionRemembered()
        +.subscribeQR()
        +.subscribePhotoEvents()
        +.subscribeCameraState()
        +.getCameraState()
        +.getStream()
        +.getVideoElement()
    }
```

## Relationships

- [[Community 14]] (20 shared connections)

## Source Files

- [GEMINI.md](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/GEMINI.md)
- [frontend\src\components\Drone\CameraVisionHUD.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Drone/CameraVisionHUD.tsx)
- [frontend\src\components\Drone\DroneDashboard.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Drone/DroneDashboard.tsx)
- [frontend\src\services\autonomousEdgeDroneCoreService.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/autonomousEdgeDroneCoreService.ts)
- [frontend\src\services\boxDetectionService.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/boxDetectionService.ts)
- [frontend\src\services\reconDetectionService.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/reconDetectionService.ts)
- [frontend\src\services\visionService.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/visionService.ts)

## Audit Trail

- EXTRACTED: 370 (81%)
- INFERRED: 88 (19%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*