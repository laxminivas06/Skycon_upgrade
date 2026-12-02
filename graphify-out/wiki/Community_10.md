# Community 10

> 148 nodes · cohesion 0.02

## Key Concepts

- [CameraFeed.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/features/dashboard/CameraFeed.tsx#L1) (56 connections)
- [UnifiedDroneCoreView.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Drone/UnifiedDroneCoreView.tsx#L1) (47 connections)
- [PhoneCameraNode.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/PhoneMission/PhoneCameraNode.tsx#L1) (27 connections)
- [PhoneDeviceService](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/phoneDeviceService.ts#L40) (17 connections)
- [.setTorch()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/phoneDeviceService.ts#L206) (9 connections)
- [showNotification()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/features/dashboard/CameraFeed.tsx#L122) (5 connections)
- [handleArm()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Drone/UnifiedDroneCoreView.tsx#L432) (5 connections)
- [showNotice()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Drone/UnifiedDroneCoreView.tsx#L103) (5 connections)
- [handleCaptureSnapshot()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/features/dashboard/CameraFeed.tsx#L304) (4 connections)
- [handleRetryDecode()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/features/dashboard/CameraFeed.tsx#L292) (4 connections)
- [startCamera()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/PhoneMission/PhoneCameraNode.tsx#L105) (4 connections)
- [.notifyFlash()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/phoneDeviceService.ts#L353) (4 connections)
- [.updateLuminanceForAutoTorch()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/phoneDeviceService.ts#L257) (4 connections)
- [handleDisarm()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Drone/UnifiedDroneCoreView.tsx#L448) (4 connections)
- [startCamera()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Drone/UnifiedDroneCoreView.tsx#L130) (4 connections)
- [handleToggleTorch()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/features/dashboard/CameraFeed.tsx#L345) (3 connections)
- [.notifyCaps()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/phoneDeviceService.ts#L345) (3 connections)
- [.registerVideoTrack()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/phoneDeviceService.ts#L115) (3 connections)
- [.setAutoFlashlightEnabled()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/phoneDeviceService.ts#L238) (3 connections)
- [.setAirGapped()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/reconDetectionService.ts#L87) (3 connections)
- [toggleTorch()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Drone/UnifiedDroneCoreView.tsx#L193) (3 connections)
- [loop()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/PhoneMission/PhoneCameraNode.tsx#L171) (2 connections)
- [toggleTorch()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/PhoneMission/PhoneCameraNode.tsx#L198) (2 connections)
- [.constructor()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/phoneDeviceService.ts#L70) (2 connections)
- [.initOrientationDetection()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/phoneDeviceService.ts#L74) (2 connections)
- *... and 123 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class PhoneDeviceService {
        +phoneDeviceService.ts()
        +.constructor()
        +.initOrientationDetection()
        +.subscribeCapabilities()
        +.subscribeOrientation()
        +.subscribeFlashlight()
        +.registerVideoTrack()
        +.setOrientation()
        +.setTorch()
        +.getTorchStatus()
    }
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\frontend\src\features\dashboard\CameraFeed.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/features/dashboard/CameraFeed.tsx)
- [frontend\src\components\Drone\UnifiedDroneCoreView.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Drone/UnifiedDroneCoreView.tsx)
- [frontend\src\components\PhoneMission\PhoneCameraNode.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/PhoneMission/PhoneCameraNode.tsx)
- [frontend\src\services\phoneDeviceService.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/phoneDeviceService.ts)
- [frontend\src\services\reconDetectionService.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/reconDetectionService.ts)

## Audit Trail

- EXTRACTED: 323 (92%)
- INFERRED: 28 (8%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*