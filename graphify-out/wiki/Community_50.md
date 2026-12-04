# Community 50

> 13 nodes · cohesion 0.15

## Key Concepts

- [TestFlightModesValidation](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/validation/test_flight_modes.py#L26) (7 connections)
- [.test_02_mode_command_and_telemetry_readback()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/validation/test_flight_modes.py#L43) (4 connections)
- [.test_04_emergency_rtl_command()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/validation/test_flight_modes.py#L58) (4 connections)
- [Verify emergency RTL commands vehicle mode transition to RTL (6).](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/validation/test_flight_modes.py#L59) (3 connections)
- [.test_03_invalid_mode_command_rejection()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/validation/test_flight_modes.py#L53) (3 connections)
- [.test_01_arducopter_custom_mode_mapping()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/validation/test_flight_modes.py#L32) (2 connections)
- [test_flight_modes.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/validation/test_flight_modes.py#L1) (2 connections)
- [================================================================================](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/validation/test_flight_modes.py#L1) (1 connections)
- [Validates flight mode mapping, command acknowledgement, and actual readback.](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/validation/test_flight_modes.py#L27) (1 connections)
- [Verify accurate ArduCopter mode integer mappings per standard.](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/validation/test_flight_modes.py#L33) (1 connections)
- [Verify commanding flight modes updates internal telemetry readback.](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/validation/test_flight_modes.py#L44) (1 connections)
- [Verify commanding an unrecognized flight mode is rejected cleanly.](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/validation/test_flight_modes.py#L54) (1 connections)
- [.setUp()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/validation/test_flight_modes.py#L29) (1 connections)

## Class Diagram

```mermaid
classDiagram
    class TestFlightModesValidation {
        +test_flight_modes.py()
        +.setUp()
        +.test_01_arducopter_custom_mode_mapping()
        +.test_02_mode_command_and_telemetry_readback()
        +.test_03_invalid_mode_command_rejection()
        +.test_04_emergency_rtl_command()
    }
```

## Relationships

- [[Community 7]] (5 shared connections)
- [[Community 3]] (3 shared connections)

## Source Files

- [tests\validation\test_flight_modes.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/validation/test_flight_modes.py)

## Audit Trail

- EXTRACTED: 24 (77%)
- INFERRED: 7 (23%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*