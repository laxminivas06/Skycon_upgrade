# Community 26

> 42 nodes · cohesion 0.06

## Key Concepts

- [ErrorMonitorPanel.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/ErrorMonitor/ErrorMonitorPanel.tsx#L1) (24 connections)
- [ErrorMonitorService](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/errorMonitorService.ts#L44) (14 connections)
- [.notify()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/errorMonitorService.ts#L346) (6 connections)
- [.init()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/errorMonitorService.ts#L56) (4 connections)
- [.pushEntry()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/errorMonitorService.ts#L215) (4 connections)
- [.runBackendDiagnostics()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/errorMonitorService.ts#L259) (4 connections)
- [errorMonitorService.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/errorMonitorService.ts#L1) (3 connections)
- [.getEntries()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/errorMonitorService.ts#L315) (3 connections)
- [.setPaused()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/errorMonitorService.ts#L323) (3 connections)
- [.subscribe()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/errorMonitorService.ts#L340) (3 connections)
- [.toggleResolved()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/errorMonitorService.ts#L328) (3 connections)
- [handleRunBackendCheck()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/ErrorMonitor/ErrorMonitorPanel.tsx#L125) (2 connections)
- [handleTogglePause()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/ErrorMonitor/ErrorMonitorPanel.tsx#L121) (2 connections)
- [.clearAll()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/errorMonitorService.ts#L335) (2 connections)
- [.constructor()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/errorMonitorService.ts#L52) (2 connections)
- [.formatConsoleArgs()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/errorMonitorService.ts#L180) (2 connections)
- [active](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/ErrorMonitor/ErrorMonitorPanel.tsx#L261) (1 connections)
- [counts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/ErrorMonitor/ErrorMonitorPanel.tsx#L69) (1 connections)
- [[diagStatus, setDiagStatus]](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/ErrorMonitor/ErrorMonitorPanel.tsx#L58) (1 connections)
- [[entries, setEntries]](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/ErrorMonitor/ErrorMonitorPanel.tsx#L50) (1 connections)
- [filteredAndSorted](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/ErrorMonitor/ErrorMonitorPanel.tsx#L78) (1 connections)
- [formatTime()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/ErrorMonitor/ErrorMonitorPanel.tsx#L143) (1 connections)
- [getSeverityBadge()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/ErrorMonitor/ErrorMonitorPanel.tsx#L148) (1 connections)
- [getSeverityIcon()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/ErrorMonitor/ErrorMonitorPanel.tsx#L162) (1 connections)
- [handleExportJson()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/ErrorMonitor/ErrorMonitorPanel.tsx#L133) (1 connections)
- *... and 17 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class ErrorMonitorService {
        +errorMonitorService.ts()
        +.constructor()
        +.init()
        +.formatConsoleArgs()
        +.inferSourceFromMessage()
        +.pushEntry()
        +.runBackendDiagnostics()
        +.getEntries()
        +.isPaused()
        +.setPaused()
    }
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\frontend\src\components\ErrorMonitor\ErrorMonitorPanel.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/ErrorMonitor/ErrorMonitorPanel.tsx)
- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\frontend\src\services\errorMonitorService.ts](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/services/errorMonitorService.ts)

## Audit Trail

- EXTRACTED: 98 (92%)
- INFERRED: 9 (8%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*