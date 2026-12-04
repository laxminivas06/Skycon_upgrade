# Community 14

> 99 nodes · cohesion 0.02

## Key Concepts

- [CameraFeed.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/features/dashboard/CameraFeed.tsx#L1) (56 connections)
- [PhoneCameraNode.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/PhoneMission/PhoneCameraNode.tsx#L1) (27 connections)
- [PhoneDeviceService](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/phoneDeviceService.ts#L40) (17 connections)
- [.setTorch()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/phoneDeviceService.ts#L206) (9 connections)
- [startCamera()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/PhoneMission/PhoneCameraNode.tsx#L105) (4 connections)
- [.notifyFlash()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/phoneDeviceService.ts#L353) (4 connections)
- [.updateLuminanceForAutoTorch()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/phoneDeviceService.ts#L257) (4 connections)
- [handleToggleTorch()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/features/dashboard/CameraFeed.tsx#L345) (3 connections)
- [.notifyCaps()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/phoneDeviceService.ts#L345) (3 connections)
- [.registerVideoTrack()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/phoneDeviceService.ts#L115) (3 connections)
- [.setAutoFlashlightEnabled()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/phoneDeviceService.ts#L238) (3 connections)
- [toggleTorch()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Drone/UnifiedDroneCoreView.tsx#L193) (3 connections)
- [loop()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/PhoneMission/PhoneCameraNode.tsx#L171) (2 connections)
- [toggleTorch()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/PhoneMission/PhoneCameraNode.tsx#L198) (2 connections)
- [.constructor()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/phoneDeviceService.ts#L70) (2 connections)
- [.initOrientationDetection()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/phoneDeviceService.ts#L74) (2 connections)
- [.notifyOrientation()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/phoneDeviceService.ts#L349) (2 connections)
- [.setOrientation()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/phoneDeviceService.ts#L169) (2 connections)
- [handleToggleTorch()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Mission/UnifiedCameraIntelligenceModal.tsx#L133) (2 connections)
- [[actionNotice, setActionNotice]](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/features/dashboard/CameraFeed.tsx#L93) (1 connections)
- [[activeTab, setActiveTab]](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/features/dashboard/CameraFeed.tsx#L74) (1 connections)
- [[activeTarget, setActiveTarget]](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/features/dashboard/CameraFeed.tsx#L88) (1 connections)
- [[cameraStream, setCameraStream]](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/features/dashboard/CameraFeed.tsx#L79) (1 connections)
- [canvas](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/features/dashboard/CameraFeed.tsx#L221) (1 connections)
- [containerRef](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/features/dashboard/CameraFeed.tsx#L120) (1 connections)
- *... and 74 more nodes in this community*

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
- [frontend\src\components\Mission\UnifiedCameraIntelligenceModal.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Mission/UnifiedCameraIntelligenceModal.tsx)
- [frontend\src\components\PhoneMission\PhoneCameraNode.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/PhoneMission/PhoneCameraNode.tsx)
- [frontend\src\services\phoneDeviceService.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/phoneDeviceService.ts)

## Audit Trail

- EXTRACTED: 216 (94%)
- INFERRED: 14 (6%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*