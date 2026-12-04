# Community 5

> 214 nodes · cohesion 0.03

## Key Concepts

- [CoordinateQualityState](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/coordinate_validator.py#L41) (109 connections)
- [ValidatedCoordinate](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/coordinate_validator.py#L58) (109 connections)
- [NetworkState](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/network_manager.py#L41) (108 connections)
- [CoordinatePackage](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/coordinate_package.py#L34) (103 connections)
- [ValidationDecision](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/coordinate_validator.py#L50) (38 connections)
- [TestHybridConnectivityAndAutonomy](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/test_hybrid_connectivity.py#L64) (31 connections)
- [HotspotProfile](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/network_manager.py#L50) (28 connections)
- [GridCell](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/coverage_tracker.py#L29) (26 connections)
- [Resets local cell coverage tracker for a new sortie.](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/server.py#L1123) (22 connections)
- [RouteValidator](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/route_validator.py#L92) (19 connections)
- [.validate_coordinate()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/coordinate_validator.py#L121) (17 connections)
- [.validate_search_boundary()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/route_validator.py#L802) (16 connections)
- [TestGeofenceFirstWorkflow](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/test_geofence_first_workflow.py#L34) (13 connections)
- [haversine_distance()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/route_validator.py#L23) (11 connections)
- [Verifies Flask endpoints (PythonAnywhere WSGI compatibility) respond cleanly.](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/test_hybrid_connectivity.py#L419) (11 connections)
- [CoordinatePackageManager](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/coordinate_package.py#L66) (10 connections)
- [.receive_and_validate_package()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/coordinate_package.py#L103) (10 connections)
- [route_validator.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/route_validator.py#L1) (9 connections)
- [.create_package()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/coordinate_package.py#L76) (8 connections)
- [._trigger_multi_hotspot_failover()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/network_manager.py#L424) (8 connections)
- [configure_hotspot_profile()](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/server.py#L1120) (8 connections)
- [================================================================================](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/test_hybrid_connectivity.py#L1) (8 connections)
- [Verifies passwords are never returned in get_status(), API endpoints, or seriali](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/test_hybrid_connectivity.py#L105) (8 connections)
- [Verifies that when primary hotspot fails, watchdog sequentially advances to seco](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/test_hybrid_connectivity.py#L124) (8 connections)
- [Verifies that failover continues to backup and cleanly wraps back to primary if](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/test_hybrid_connectivity.py#L143) (8 connections)
- *... and 189 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class CoordinatePackage {
        +coordinate_package.py()
        +.calculate_payload_hash()
        +.to_dict()
    }
    class CoordinatePackageManager {
        +coordinate_package.py()
        +.__init__()
        +.create_package()
        +.receive_and_validate_package()
        +.to_mavlink_mission_items()
        +._persist_package()
    }
    class CoordinateQualityState {
        +coordinate_validator.py()
    }
    class CoordinateValidator {
        +coordinate_validator.py()
        +.__init__()
        +.validate_coordinate()
    }
    class ValidatedCoordinate {
        +coordinate_validator.py()
        +.to_dict()
    }
    class ValidationDecision {
        +coordinate_validator.py()
    }
    class GridCell {
        +coverage_tracker.py()
        +.to_dict()
    }
    class HotspotProfile {
        +network_manager.py()
        +.to_dict()
    }
    class NetworkState {
        +network_manager.py()
    }
    class RouteValidator {
        +route_validator.py()
        +.__init__()
        +.validate_plan()
        +.validate_search_boundary()
    }
    class ValidationIssue {
        +route_validator.py()
        +.to_dict()
    }
    class TestGeofenceFirstWorkflow {
        +test_geofence_first_workflow.py()
        +.setUp()
        +.test_01_polygon_boundary_inside_geofence()
        +.test_01b_polygon_boundary_exceeding_geofence_rejected()
        +.test_02_circular_boundary_inside_geofence()
        +.test_02b_circular_boundary_exceeding_geofence_rejected()
        +.test_03_area_calculation_accuracy()
        +.test_04_automatic_pattern_selection_logic()
        +.test_05_reject_self_intersecting_polygons()
        +.test_05b_valid_simple_convex_polygon_passes()
    }
    class TestHybridConnectivityAndAutonomy {
        +test_hybrid_connectivity.py()
        +.setUp()
        +.tearDown()
        +.test_01_multi_hotspot_priority_sorting()
        +.test_02_zero_credential_exposure_in_apis_and_logs()
        +.test_03_sequential_failover_primary_to_secondary()
        +.test_04_sequential_failover_secondary_to_backup_and_wrap()
        +.test_05_connection_hysteresis_guards_against_thrashing()
        +.test_06_high_confidence_coordinate_approval()
        +.test_07_null_island_coordinate_rejection()
    }
    CoordinatePackage --> ValidatedCoordinate
    CoordinatePackage --> CoordinateQualityState
    CoordinatePackage --> ValidationDecision
    CoordinatePackage --> TestHybridConnectivityAndAutonomy
    CoordinatePackageManager --> ValidatedCoordinate
    CoordinatePackageManager --> CoordinateQualityState
    CoordinatePackageManager --> ValidationDecision
    CoordinateQualityState --> CoordinatePackage
    CoordinateQualityState --> CoordinatePackageManager
    CoordinateQualityState --> RouteValidator
    CoordinateQualityState --> TestHybridConnectivityAndAutonomy
    CoordinateValidator --> RouteValidator
    ValidatedCoordinate --> CoordinatePackage
    ValidatedCoordinate --> CoordinatePackageManager
    ValidatedCoordinate --> RouteValidator
    ValidatedCoordinate --> TestHybridConnectivityAndAutonomy
    ValidationDecision --> CoordinatePackage
    ValidationDecision --> CoordinatePackageManager
    ValidationDecision --> RouteValidator
    ValidationDecision --> TestHybridConnectivityAndAutonomy
    GridCell --> TestHybridConnectivityAndAutonomy
    HotspotProfile --> TestHybridConnectivityAndAutonomy
    NetworkState --> TestHybridConnectivityAndAutonomy
    RouteValidator --> CoordinateQualityState
    RouteValidator --> ValidationDecision
    RouteValidator --> ValidatedCoordinate
    RouteValidator --> CoordinateValidator
    TestHybridConnectivityAndAutonomy --> CoordinatePackage
    TestHybridConnectivityAndAutonomy --> CoordinateQualityState
    TestHybridConnectivityAndAutonomy --> ValidationDecision
    TestHybridConnectivityAndAutonomy --> ValidatedCoordinate
    TestHybridConnectivityAndAutonomy --> GridCell
    TestHybridConnectivityAndAutonomy --> NetworkState
    TestHybridConnectivityAndAutonomy --> HotspotProfile
```

## Relationships

- [[Community 4]] (526 shared connections)
- [[Community 3]] (24 shared connections)
- [[Community 1]] (13 shared connections)
- [[Community 6]] (2 shared connections)
- [[Community 11]] (2 shared connections)
- [[Community 16]] (1 shared connections)

## Source Files

- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\backend\mavlink_multiplexer.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/mavlink_multiplexer.py)
- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\backend\route_validator.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/route_validator.py)
- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\backend\server.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/server.py)
- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\tests\test_geofence_first_workflow.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/test_geofence_first_workflow.py)
- [backend\coordinate_package.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/coordinate_package.py)
- [backend\coordinate_validator.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/coordinate_validator.py)
- [backend\coverage_tracker.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/coverage_tracker.py)
- [backend\network_manager.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/network_manager.py)
- [backend\route_validator.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/route_validator.py)
- [backend\server.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/server.py)
- [tests\test_hybrid_connectivity.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/test_hybrid_connectivity.py)

## Audit Trail

- EXTRACTED: 366 (22%)
- INFERRED: 1283 (78%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*