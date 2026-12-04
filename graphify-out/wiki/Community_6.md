# Community 6

> 165 nodes · cohesion 0.02

## Key Concepts

- [AutonomousMissionConfigModal.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Mission/AutonomousMissionConfigModal.tsx#L1) (52 connections)
- [FlightParams.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/features/dashboard/FlightParams.tsx#L1) (28 connections)
- [MissionConfigurationCard.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/GroundStation/MissionConfigurationCard.tsx#L1) (27 connections)
- [LoiterTestService](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/loiterTestService.ts#L15) (17 connections)
- [CircleTestMissionModal.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Mission/CircleTestMissionModal.tsx#L1) (16 connections)
- [LoiterTestMissionModal.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Mission/LoiterTestMissionModal.tsx#L1) (14 connections)
- [.abort()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/loiterTestService.ts#L416) (13 connections)
- [.setAltitude()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/circleTestService.ts#L125) (11 connections)
- [.setConfig()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/phoneDroneMissionService.ts#L382) (11 connections)
- [.notifyState()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/loiterTestService.ts#L90) (9 connections)
- [.resetState()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/loiterTestService.ts#L452) (8 connections)
- [.getConfig()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/searchEngine/SearchEngine.ts#L144) (7 connections)
- [.setDiameter()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/circleTestService.ts#L111) (6 connections)
- [.setLaps()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/circleTestService.ts#L138) (6 connections)
- [handleCircleToggle()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/GroundStation/MissionConfigurationCard.tsx#L109) (6 connections)
- [handleAltitudePreset()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Mission/AutonomousMissionConfigModal.tsx#L178) (5 connections)
- [.cleanup()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/loiterTestService.ts#L445) (5 connections)
- [.clearAllTimers()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/loiterTestService.ts#L437) (5 connections)
- [.disarmAndComplete()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/loiterTestService.ts#L392) (5 connections)
- [handleAltitudeChange()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Mission/CircleTestMissionModal.tsx#L57) (4 connections)
- [handleDiameterChange()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Mission/CircleTestMissionModal.tsx#L51) (4 connections)
- [handleDirectionChange()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Mission/CircleTestMissionModal.tsx#L69) (4 connections)
- [handleLapsChange()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Mission/CircleTestMissionModal.tsx#L63) (4 connections)
- [.setDirection()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/circleTestService.ts#L159) (4 connections)
- [.setFlightSpeed()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/circleTestService.ts#L151) (4 connections)
- *... and 140 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class LoiterTestService {
        +loiterTestService.ts()
        +.constructor()
        +.getConfig()
        +.getState()
        +.setLoiterDuration()
        +.subscribeState()
        +.notifyState()
        +.validatePrerequisites()
        +.executeMission()
        +.bindTelemetryWatch()
    }
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\frontend\src\features\dashboard\ManualMissionControlCard.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/features/dashboard/ManualMissionControlCard.tsx)
- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\frontend\src\services\circleTestService.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/circleTestService.ts)
- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\frontend\src\services\customRouteService.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/customRouteService.ts)
- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\tests\validation\test_cloud_relay_queue.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/validation/test_cloud_relay_queue.py)
- [frontend\src\components\GroundStation\GoogleMapGroundStation.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/GroundStation/GoogleMapGroundStation.tsx)
- [frontend\src\components\GroundStation\MissionConfigurationCard.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/GroundStation/MissionConfigurationCard.tsx)
- [frontend\src\components\Mission\AutonomousMissionConfigModal.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Mission/AutonomousMissionConfigModal.tsx)
- [frontend\src\components\Mission\CircleTestMissionModal.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Mission/CircleTestMissionModal.tsx)
- [frontend\src\components\Mission\LoiterTestMissionModal.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Mission/LoiterTestMissionModal.tsx)
- [frontend\src\features\dashboard\FlightParams.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/features/dashboard/FlightParams.tsx)
- [frontend\src\services\loiterTestService.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/loiterTestService.ts)
- [frontend\src\services\phoneDroneMissionService.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/phoneDroneMissionService.ts)
- [frontend\src\services\searchEngine\SearchEngine.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/searchEngine/SearchEngine.ts)

## Audit Trail

- EXTRACTED: 354 (75%)
- INFERRED: 120 (25%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*