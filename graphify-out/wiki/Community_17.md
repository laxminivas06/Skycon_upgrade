# Community 17

> 94 nodes · cohesion 0.03

## Key Concepts

- [AutonomousMissionConfigModal.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Mission/AutonomousMissionConfigModal.tsx#L1) (52 connections)
- [LoiterTestService](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/loiterTestService.ts#L15) (17 connections)
- [CircleTestMissionModal.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Mission/CircleTestMissionModal.tsx#L1) (16 connections)
- [.executeMission()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/loiterTestService.ts#L179) (16 connections)
- [LoiterTestMissionModal.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Mission/LoiterTestMissionModal.tsx#L1) (14 connections)
- [.abort()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/loiterTestService.ts#L416) (13 connections)
- [.notifyState()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/loiterTestService.ts#L90) (9 connections)
- [.resetState()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/loiterTestService.ts#L452) (8 connections)
- [.clearAllTimers()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/loiterTestService.ts#L437) (5 connections)
- [.disarmAndComplete()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/loiterTestService.ts#L392) (5 connections)
- [handleDurationSelect()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Mission/LoiterTestMissionModal.tsx#L73) (4 connections)
- [.beginDescentAndLand()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/loiterTestService.ts#L359) (4 connections)
- [.enterLoiterHold()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/loiterTestService.ts#L329) (4 connections)
- [.setLoiterDuration()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/loiterTestService.ts#L70) (4 connections)
- [CircleTestPanel()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Mission/CircleTestPanel.tsx#L38) (3 connections)
- [CircleTestPanel.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Mission/CircleTestPanel.tsx#L1) (3 connections)
- [.bindTelemetryWatch()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/loiterTestService.ts#L264) (3 connections)
- [.cleanup()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/loiterTestService.ts#L445) (3 connections)
- [.getState()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/loiterTestService.ts#L66) (3 connections)
- [.validatePrerequisites()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/loiterTestService.ts#L98) (3 connections)
- [handleAbortCircleTest()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Mission/AutonomousMissionConfigModal.tsx#L265) (2 connections)
- [handleAbortLoiterTest()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Mission/AutonomousMissionConfigModal.tsx#L244) (2 connections)
- [handleAltitudeStep()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Mission/AutonomousMissionConfigModal.tsx#L190) (2 connections)
- [handleExecuteCircleTest()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Mission/AutonomousMissionConfigModal.tsx#L254) (2 connections)
- [handleExecuteLoiterTest()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Mission/AutonomousMissionConfigModal.tsx#L233) (2 connections)
- *... and 69 more nodes in this community*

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

- [frontend\src\components\Mission\AutonomousMissionConfigModal.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Mission/AutonomousMissionConfigModal.tsx)
- [frontend\src\components\Mission\CircleTestMissionModal.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Mission/CircleTestMissionModal.tsx)
- [frontend\src\components\Mission\CircleTestPanel.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Mission/CircleTestPanel.tsx)
- [frontend\src\components\Mission\LoiterTestMissionModal.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/Mission/LoiterTestMissionModal.tsx)
- [frontend\src\services\loiterTestService.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/loiterTestService.ts)

## Audit Trail

- EXTRACTED: 228 (82%)
- INFERRED: 50 (18%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*