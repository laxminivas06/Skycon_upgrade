# Community 3

> 517 nodes · cohesion 0.02

## Key Concepts

- [CoveragePlanner](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/coverage_planner.py#L100) (224 connections)
- [QRCandidateState](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/qr_detector.py#L42) (185 connections)
- [Georeferencer](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/georeferencing.py#L157) (156 connections)
- [CameraIntrinsics3D](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/georeferencing.py#L48) (155 connections)
- [CameraState](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/stream_capture.py#L64) (121 connections)
- [GeorefHonestyLevel](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/georeferencing.py#L39) (114 connections)
- [TimeSyncStatus](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/telemetry_sync.py#L40) (114 connections)
- [HeatmapEngine](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/heatmap_engine.py#L43) (63 connections)
- [CapturedFrame](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/v4l2_capture.py#L44) (56 connections)
- [SmartphoneStreamPipeline](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/stream_capture.py#L179) (53 connections)
- [GeoreferenceResult](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/georeferencing.py#L123) (51 connections)
- [TelemetrySyncBuffer](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/telemetry_sync.py#L237) (51 connections)
- [WeChatQRDetector](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/qr_detector.py#L246) (50 connections)
- [QRDetectionResult](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/qr_detector.py#L53) (44 connections)
- [CompanionVisionNode](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/companion_vision_node.py#L87) (43 connections)
- [TelemetrySnapshot](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/telemetry_sync.py#L76) (43 connections)
- [TestPhase4VisionPerception](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/test_phase4_vision_perception.py#L95) (39 connections)
- [V4L2CapturePipeline](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/v4l2_capture.py#L54) (39 connections)
- [SmartphoneCameraConfig](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/stream_capture.py#L162) (37 connections)
- [BrakeController](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/brake_controller.py#L59) (33 connections)
- [SpatialCell](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/spatial_grid.py#L65) (33 connections)
- [SpatialGrid](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/spatial_grid.py#L206) (33 connections)
- [Verifies canonical REST endpoints for camera, QR, timesync, and mapping.](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/tests/test_phase4_vision_perception.py#L425) (33 connections)
- **Enum** (32 connections)
- [TargetRecord](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/target_manager.py#L27) (29 connections)
- *... and 492 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class AdversarialGeoreferencingTests {
        +adversarial_georef_test.py()
        +.setUp()
        +._assert_no_nan_or_inf()
        +.test_extreme_attitudes_and_altitudes_grid()
        +.test_heading_wraparound_and_negative_yaw()
        +.test_extreme_perimeter_pixel_corners()
        +.test_global_seed_coordinates_and_guards()
        +.test_mathematical_linear_scaling_and_symmetry()
        +.test_optical_distortion_undistortion_stability()
    }
    class BrakeController {
        +brake_controller.py()
        +.__init__()
        +.set_connection()
        +.trigger_instant_brake()
        +.trigger_zero_velocity_hold()
        +.trigger_rtl()
    }
    class BrakeEvent {
        +brake_controller.py()
    }
    class BrakingKinematics {
        +brake_controller.py()
    }
    class _MockMavlinkConsts {
        +brake_controller.py()
    }
    class _MockMavutil {
        +brake_controller.py()
    }
    class CompanionVisionNode {
        +companion_vision_node.py()
        +.__init__()
        +.start()
        +._init_mavlink()
        +._request_message_interval()
        +._telemetry_reader_loop()
        +._start_mock_telemetry()
        +.set_recon_stage()
        +.set_auto_brake()
        +.get_diagnostics()
    }
    class _MockMavlinkConsts {
        +companion_vision_node.py()
    }
    class _MockMavutil {
        +companion_vision_node.py()
    }
    class CameraIntrinsics {
        +config.py()
        +.__post_init__()
    }
    class CoveragePlanner {
        +coverage_planner.py()
        +.__init__()
        +.compute_sensor_footprint()
        +.plan_circular_coverage()
        +.plan_polygon_coverage()
        +._generate_boustrophedon_circle()
        +._generate_spiral_circle()
        +._generate_boustrophedon_polygon()
        +._shrink_polygon_metric()
        +._build_full_flight_plan()
    }
    class CoveragePlanResult {
        +coverage_planner.py()
        +.to_dict()
    }
    class CoverageTracker {
        +coverage_tracker.py()
        +.__init__()
        +.initialize_grid()
        +.update_coverage()
        +.get_status()
        +.reset()
    }
    class CameraIntrinsics3D {
        +georeferencing.py()
        +.__post_init__()
        +.to_dict()
    }
    class Georeferencer {
        +georeferencing.py()
        +.__init__()
        +._compute_camera_to_body_matrix()
        +.update_calibration()
        +.resolve_target()
    }
    class GeoreferenceResult {
        +georeferencing.py()
        +.to_dict()
    }
    class GeorefHonestyLevel {
        +georeferencing.py()
    }
    class HeatmapEngine {
        +heatmap_engine.py()
        +.__init__()
        +.initialize_circle_boundary()
        +.initialize_polygon_boundary()
        +.update_camera_footprint()
        +.register_qr_observation()
        +.get_layer_a_coverage()
        +.get_layer_b_obstacles()
        +.get_layer_c_targets()
        +.get_summary()
    }
    class ObservationManager {
        +observation_manager.py()
        +.__init__()
        +.configure_mission()
        +.start_stage_a()
        +.process_flight_telemetry()
        +.process_visual_observation()
        +.complete_stage_a_and_prepare_stage_b()
        +.start_stage_b()
        +.get_recon_status_summary()
        +._is_within_approved_boundary()
    }
    class ReconStage {
        +observation_manager.py()
    }
    class GeoreferencedDetectionRecord {
        +persistence.py()
    }
    class QRCandidateState {
        +qr_detector.py()
    }
    class QRCandidateTracker {
        +qr_detector.py()
        +.__init__()
        +.update()
        +.reset()
    }
    class QRDetectionResult {
        +qr_detector.py()
    }
    class WeChatQRDetector {
        +qr_detector.py()
        +.__init__()
        +.detect_and_decode()
        +._estimate_quality()
        +._decode_variant()
        +._search_and_rectify_quad()
        +._refine_corners_and_centroid()
        +.extract_two_digit_code()
        +.process_frame_with_tracking()
    }
    class CoverageStatus {
        +spatial_grid.py()
    }
    class LayerACoverageStatus {
        +spatial_grid.py()
    }
    class LayerBObstacleStatus {
        +spatial_grid.py()
    }
    class LayerCTargetStatus {
        +spatial_grid.py()
    }
    class SpatialCell {
        +spatial_grid.py()
        +.__init__()
        +.mark_observed()
        +.mark_explored()
        +.update_target_observation()
        +.to_dict()
    }
    class SpatialGrid {
        +spatial_grid.py()
        +.__init__()
        +.initialize_circular_boundary()
        +.initialize_polygonal_boundary()
        +.get_cell_at_coords()
        +.get_layer_a_metrics()
    }
    class TargetStatus {
        +spatial_grid.py()
    }
    class CameraState {
        +stream_capture.py()
    }
    class CapturedFrame {
        +stream_capture.py()
    }
    class FrameQualityMetrics {
        +stream_capture.py()
        +.to_dict()
    }
    class SmartphoneCameraConfig {
        +stream_capture.py()
    }
    class SmartphoneStreamPipeline {
        +stream_capture.py()
        +.__init__()
        +.start()
        +._resolve_source_type()
        +._connect_stream()
        +._worker_loop()
        +._handle_new_frame()
        +.push_frame()
        +.push_frame_bytes()
        +._apply_rotation()
    }
    class StreamSourceType {
        +stream_capture.py()
    }
    class TargetManager {
        +target_manager.py()
        +.__init__()
        +.register_observation()
        +.get_ranked_candidates()
        +.generate_inspection_order()
        +._find_nearest_target()
    }
    class TargetRecord {
        +target_manager.py()
        +.mark_candidate()
        +.mark_verified()
        +.mark_qr_confirmed()
        +.to_dict()
    }
    class SyncedTimestampResult {
        +telemetry_sync.py()
        +.to_dict()
    }
    class TelemetrySnapshot {
        +telemetry_sync.py()
    }
    class TelemetrySyncBuffer {
        +telemetry_sync.py()
        +.__init__()
        +.update_attitude()
        +.update_global_position()
        +.update_heartbeat()
        +.push_snapshot()
        +._push_snapshot_locked()
        +.get_latest()
        +.interpolate()
        +.interpolate_for_frame()
    }
    class TimeSynchronizationService {
        +telemetry_sync.py()
        +.__init__()
        +.update_pixhawk_clock()
        +.record_network_latency_sample()
        +.correlate_frame()
        +.get_diagnostics()
    }
    class TimeSyncStatus {
        +telemetry_sync.py()
    }
    class TestCircleSearchMission {
        +test_circle_search_mission.py()
        +.setUp()
        +.test_01_circle_inside_geofence_validates_successfully()
        +.test_02_circle_exceeding_geofence_displays_clear_error()
        +.test_03_altitude_exceeding_ceiling_rejected()
        +.test_04_circle_search_pattern_generation_validates_coordinates()
        +.test_05_mission_engine_configure_and_start()
        +.test_06_mavlink_mux_simulated_mission_upload()
    }
    class TestMilestone2EdgeVisionAndGeoreferencing {
        +test_drone_core_m2.py()
        +.setUp()
        +.tearDown()
        +.test_vector1_center_nadir_alignment()
        +.test_vector2_offset_target_with_heading()
        +.test_vector3_pitch_compensated_forward_cruise()
        +.test_telemetry_sync_ring_buffer()
        +.test_atomic_persistence_and_checksum()
        +.test_companion_vision_node_pipeline_execution()
    }
    class TestMissionExecutionValidation {
        +test_mission_execution.py()
        +.setUp()
        +.test_01_boustrophedon_coverage_generation()
        +.test_02_concentric_circular_scan_generation()
        +.test_03_competition_300s_budget_enforcement()
    }
    class TestPhase4VisionPerception {
        +test_phase4_vision_perception.py()
        +.setUp()
        +.test_01_camera_lifecycle_and_freshest_frame_buffer()
        +.test_02_frame_quality_evaluation()
        +.test_03_invalid_and_corrupted_frame_rejection()
        +.test_04_strict_two_digit_regex_validation()
        +.test_05_candidate_verification_state_machine()
        +.test_06_candidate_timeout_and_expiration()
        +.test_07_time_synchronization_correlation()
        +.test_08_attitude_compensated_georeferencing()
    }
    class CapturedFrame {
        +v4l2_capture.py()
    }
    class V4L2CapturePipeline {
        +v4l2_capture.py()
        +.__init__()
        +.start()
        +._init_capture()
        +._apply_v4l2_ctl_parameters()
        +._capture_worker_loop()
        +.get_latest_frame()
        +.read_latest()
        +._generate_synthetic_frame()
        +.inject_synthetic_qr()
    }
    class V4L2Config {
        +v4l2_capture.py()
    }
    AdversarialGeoreferencingTests --> CameraIntrinsics3D
    AdversarialGeoreferencingTests --> GeoreferenceResult
    AdversarialGeoreferencingTests --> Georeferencer
    BrakeController --> _MockMavlinkConsts
    BrakeController --> _MockMavutil
    BrakeController --> CompanionVisionNode
    BrakeController --> TestMilestone2EdgeVisionAndGeoreferencing
    BrakingKinematics --> TestMilestone2EdgeVisionAndGeoreferencing
    CompanionVisionNode --> BrakeController
    CompanionVisionNode --> CameraIntrinsics
    CompanionVisionNode --> V4L2CapturePipeline
    CompanionVisionNode --> V4L2Config
    CompanionVisionNode --> CapturedFrame
    CompanionVisionNode --> SmartphoneStreamPipeline
    CompanionVisionNode --> SmartphoneCameraConfig
    CompanionVisionNode --> WeChatQRDetector
    CompanionVisionNode --> QRDetectionResult
    CompanionVisionNode --> Georeferencer
    CompanionVisionNode --> CameraIntrinsics3D
    CompanionVisionNode --> GeoreferenceResult
    CompanionVisionNode --> TelemetrySyncBuffer
    CompanionVisionNode --> TelemetrySnapshot
    CompanionVisionNode --> GeoreferencedDetectionRecord
    CompanionVisionNode --> HeatmapEngine
    CompanionVisionNode --> TestMilestone2EdgeVisionAndGeoreferencing
    _MockMavlinkConsts --> BrakeController
    _MockMavlinkConsts --> CameraIntrinsics
    _MockMavlinkConsts --> V4L2CapturePipeline
    _MockMavlinkConsts --> V4L2Config
    _MockMavlinkConsts --> CapturedFrame
    _MockMavlinkConsts --> SmartphoneStreamPipeline
    _MockMavlinkConsts --> SmartphoneCameraConfig
    _MockMavlinkConsts --> WeChatQRDetector
    _MockMavlinkConsts --> QRDetectionResult
    _MockMavlinkConsts --> Georeferencer
    _MockMavlinkConsts --> CameraIntrinsics3D
    _MockMavlinkConsts --> GeoreferenceResult
    _MockMavlinkConsts --> TelemetrySyncBuffer
    _MockMavlinkConsts --> TelemetrySnapshot
    _MockMavlinkConsts --> GeoreferencedDetectionRecord
    _MockMavlinkConsts --> HeatmapEngine
    _MockMavutil --> BrakeController
    _MockMavutil --> CameraIntrinsics
    _MockMavutil --> V4L2CapturePipeline
    _MockMavutil --> V4L2Config
    _MockMavutil --> CapturedFrame
    _MockMavutil --> SmartphoneStreamPipeline
    _MockMavutil --> SmartphoneCameraConfig
    _MockMavutil --> WeChatQRDetector
    _MockMavutil --> QRDetectionResult
    _MockMavutil --> Georeferencer
    _MockMavutil --> CameraIntrinsics3D
    _MockMavutil --> GeoreferenceResult
    _MockMavutil --> TelemetrySyncBuffer
    _MockMavutil --> TelemetrySnapshot
    _MockMavutil --> GeoreferencedDetectionRecord
    _MockMavutil --> HeatmapEngine
    CameraIntrinsics --> _MockMavlinkConsts
    CameraIntrinsics --> _MockMavutil
    CameraIntrinsics --> CompanionVisionNode
    CoveragePlanner --> ReconStage
    CoveragePlanner --> ObservationManager
    CoveragePlanner --> TestCircleSearchMission
    CoveragePlanner --> TestMissionExecutionValidation
    CoveragePlanResult --> ReconStage
    CoveragePlanResult --> ObservationManager
    CoverageTracker --> ReconStage
    CoverageTracker --> ObservationManager
    CameraIntrinsics3D --> _MockMavlinkConsts
    CameraIntrinsics3D --> _MockMavutil
    CameraIntrinsics3D --> CompanionVisionNode
    CameraIntrinsics3D --> AdversarialGeoreferencingTests
    CameraIntrinsics3D --> TestMilestone2EdgeVisionAndGeoreferencing
    CameraIntrinsics3D --> TestPhase4VisionPerception
    Georeferencer --> _MockMavlinkConsts
    Georeferencer --> _MockMavutil
    Georeferencer --> CompanionVisionNode
    Georeferencer --> AdversarialGeoreferencingTests
    Georeferencer --> TestMilestone2EdgeVisionAndGeoreferencing
    Georeferencer --> TestPhase4VisionPerception
    GeoreferenceResult --> _MockMavlinkConsts
    GeoreferenceResult --> _MockMavutil
    GeoreferenceResult --> CompanionVisionNode
    GeoreferenceResult --> AdversarialGeoreferencingTests
    GeoreferenceResult --> TestMilestone2EdgeVisionAndGeoreferencing
    GeoreferenceResult --> TestPhase4VisionPerception
    GeorefHonestyLevel --> TestPhase4VisionPerception
    HeatmapEngine --> _MockMavlinkConsts
    HeatmapEngine --> _MockMavutil
    HeatmapEngine --> CompanionVisionNode
    HeatmapEngine --> SpatialGrid
    HeatmapEngine --> SpatialCell
    HeatmapEngine --> LayerACoverageStatus
    HeatmapEngine --> LayerBObstacleStatus
    HeatmapEngine --> LayerCTargetStatus
    HeatmapEngine --> CoverageStatus
    HeatmapEngine --> TargetStatus
    HeatmapEngine --> TargetManager
    HeatmapEngine --> TargetRecord
    HeatmapEngine --> ReconStage
    HeatmapEngine --> ObservationManager
    HeatmapEngine --> TestPhase4VisionPerception
    ObservationManager --> CoveragePlanResult
    ObservationManager --> CoveragePlanner
    ObservationManager --> CoverageTracker
    ObservationManager --> HeatmapEngine
    ObservationManager --> TargetRecord
    ReconStage --> CoveragePlanResult
    ReconStage --> CoveragePlanner
    ReconStage --> CoverageTracker
    ReconStage --> HeatmapEngine
    ReconStage --> TargetRecord
    GeoreferencedDetectionRecord --> _MockMavlinkConsts
    GeoreferencedDetectionRecord --> _MockMavutil
    GeoreferencedDetectionRecord --> CompanionVisionNode
    GeoreferencedDetectionRecord --> TestMilestone2EdgeVisionAndGeoreferencing
    QRCandidateState --> TestPhase4VisionPerception
    QRCandidateTracker --> TestPhase4VisionPerception
    QRDetectionResult --> _MockMavlinkConsts
    QRDetectionResult --> _MockMavutil
    QRDetectionResult --> CompanionVisionNode
    QRDetectionResult --> TestMilestone2EdgeVisionAndGeoreferencing
    QRDetectionResult --> TestPhase4VisionPerception
    WeChatQRDetector --> _MockMavlinkConsts
    WeChatQRDetector --> _MockMavutil
    WeChatQRDetector --> CompanionVisionNode
    WeChatQRDetector --> TestMilestone2EdgeVisionAndGeoreferencing
    WeChatQRDetector --> TestPhase4VisionPerception
    CoverageStatus --> HeatmapEngine
    LayerACoverageStatus --> HeatmapEngine
    LayerACoverageStatus --> TestPhase4VisionPerception
    LayerBObstacleStatus --> HeatmapEngine
    LayerBObstacleStatus --> TestPhase4VisionPerception
    LayerCTargetStatus --> HeatmapEngine
    LayerCTargetStatus --> TestPhase4VisionPerception
    SpatialCell --> HeatmapEngine
    SpatialCell --> TestPhase4VisionPerception
    SpatialGrid --> HeatmapEngine
    SpatialGrid --> TestPhase4VisionPerception
    TargetStatus --> HeatmapEngine
    CameraState --> CapturedFrame
    CameraState --> TestPhase4VisionPerception
    CapturedFrame --> CapturedFrame
    FrameQualityMetrics --> CapturedFrame
    FrameQualityMetrics --> TestPhase4VisionPerception
    SmartphoneCameraConfig --> _MockMavlinkConsts
    SmartphoneCameraConfig --> _MockMavutil
    SmartphoneCameraConfig --> CompanionVisionNode
    SmartphoneCameraConfig --> CapturedFrame
    SmartphoneCameraConfig --> TestPhase4VisionPerception
    SmartphoneStreamPipeline --> _MockMavlinkConsts
    SmartphoneStreamPipeline --> _MockMavutil
    SmartphoneStreamPipeline --> CompanionVisionNode
    SmartphoneStreamPipeline --> CapturedFrame
    SmartphoneStreamPipeline --> TestPhase4VisionPerception
    StreamSourceType --> CapturedFrame
    StreamSourceType --> TestPhase4VisionPerception
    TargetManager --> HeatmapEngine
    TargetRecord --> HeatmapEngine
    TargetRecord --> ReconStage
    TargetRecord --> ObservationManager
    TelemetrySnapshot --> _MockMavlinkConsts
    TelemetrySnapshot --> _MockMavutil
    TelemetrySnapshot --> CompanionVisionNode
    TelemetrySnapshot --> TestMilestone2EdgeVisionAndGeoreferencing
    TelemetrySnapshot --> TestPhase4VisionPerception
    TelemetrySyncBuffer --> _MockMavlinkConsts
    TelemetrySyncBuffer --> _MockMavutil
    TelemetrySyncBuffer --> CompanionVisionNode
    TelemetrySyncBuffer --> TestMilestone2EdgeVisionAndGeoreferencing
    TelemetrySyncBuffer --> TestPhase4VisionPerception
    TimeSynchronizationService --> TestPhase4VisionPerception
    TimeSyncStatus --> TestPhase4VisionPerception
    TestCircleSearchMission --> CoveragePlanner
    TestMilestone2EdgeVisionAndGeoreferencing --> BrakingKinematics
    TestMilestone2EdgeVisionAndGeoreferencing --> BrakeController
    TestMilestone2EdgeVisionAndGeoreferencing --> CompanionVisionNode
    TestMilestone2EdgeVisionAndGeoreferencing --> CameraIntrinsics3D
    TestMilestone2EdgeVisionAndGeoreferencing --> GeoreferenceResult
    TestMilestone2EdgeVisionAndGeoreferencing --> Georeferencer
    TestMilestone2EdgeVisionAndGeoreferencing --> GeoreferencedDetectionRecord
    TestMilestone2EdgeVisionAndGeoreferencing --> QRDetectionResult
    TestMilestone2EdgeVisionAndGeoreferencing --> WeChatQRDetector
    TestMilestone2EdgeVisionAndGeoreferencing --> TelemetrySnapshot
    TestMilestone2EdgeVisionAndGeoreferencing --> TelemetrySyncBuffer
    TestMilestone2EdgeVisionAndGeoreferencing --> V4L2Config
    TestMilestone2EdgeVisionAndGeoreferencing --> CapturedFrame
    TestMilestone2EdgeVisionAndGeoreferencing --> V4L2CapturePipeline
    TestMissionExecutionValidation --> CoveragePlanner
    TestPhase4VisionPerception --> GeorefHonestyLevel
    TestPhase4VisionPerception --> CameraIntrinsics3D
    TestPhase4VisionPerception --> GeoreferenceResult
    TestPhase4VisionPerception --> Georeferencer
    TestPhase4VisionPerception --> HeatmapEngine
    TestPhase4VisionPerception --> QRCandidateState
    TestPhase4VisionPerception --> QRDetectionResult
    TestPhase4VisionPerception --> QRCandidateTracker
    TestPhase4VisionPerception --> WeChatQRDetector
    TestPhase4VisionPerception --> LayerACoverageStatus
    TestPhase4VisionPerception --> LayerBObstacleStatus
    TestPhase4VisionPerception --> LayerCTargetStatus
    TestPhase4VisionPerception --> SpatialCell
    TestPhase4VisionPerception --> SpatialGrid
    TestPhase4VisionPerception --> CameraState
    TestPhase4VisionPerception --> StreamSourceType
    TestPhase4VisionPerception --> FrameQualityMetrics
    TestPhase4VisionPerception --> SmartphoneCameraConfig
    TestPhase4VisionPerception --> SmartphoneStreamPipeline
    TestPhase4VisionPerception --> TimeSyncStatus
    TestPhase4VisionPerception --> TelemetrySnapshot
    TestPhase4VisionPerception --> TimeSynchronizationService
    TestPhase4VisionPerception --> TelemetrySyncBuffer
    CapturedFrame --> _MockMavlinkConsts
    CapturedFrame --> _MockMavutil
    CapturedFrame --> CompanionVisionNode
    CapturedFrame --> CapturedFrame
    CapturedFrame --> CameraState
    CapturedFrame --> StreamSourceType
    CapturedFrame --> FrameQualityMetrics
    CapturedFrame --> SmartphoneCameraConfig
    CapturedFrame --> SmartphoneStreamPipeline
    CapturedFrame --> TestMilestone2EdgeVisionAndGeoreferencing
    V4L2CapturePipeline --> _MockMavlinkConsts
    V4L2CapturePipeline --> _MockMavutil
    V4L2CapturePipeline --> CompanionVisionNode
    V4L2CapturePipeline --> TestMilestone2EdgeVisionAndGeoreferencing
    V4L2Config --> _MockMavlinkConsts
    V4L2Config --> _MockMavutil
    V4L2Config --> CompanionVisionNode
    V4L2Config --> TestMilestone2EdgeVisionAndGeoreferencing
```

## Relationships

- [[Flight Control & Georeferencing]] (1431 shared connections)
- [[Community 4]] (185 shared connections)
- [[Community 11]] (7 shared connections)
- [[Community 6]] (2 shared connections)
- [[Community 7]] (1 shared connections)
- [[Community 16]] (1 shared connections)
- [[Community 53]] (1 shared connections)

## Source Files

- [C:\Antigravityyyyy\pydrone\Skycon_upgrade\backend\main.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/main.py)
- [backend\brake_controller.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/brake_controller.py)
- [backend\companion_vision_node.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/companion_vision_node.py)
- [backend\config.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/config.py)
- [backend\coverage_planner.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/coverage_planner.py)
- [backend\coverage_tracker.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/coverage_tracker.py)
- [backend\georeferencing.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/georeferencing.py)
- [backend\heatmap_engine.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/heatmap_engine.py)
- [backend\localization.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/localization.py)
- [backend\main.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/main.py)
- [backend\observation_manager.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/observation_manager.py)
- [backend\persistence.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/persistence.py)
- [backend\qr_detector.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/qr_detector.py)
- [backend\spatial_grid.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/spatial_grid.py)
- [backend\stream_capture.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/stream_capture.py)
- [backend\target_manager.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/target_manager.py)
- [backend\telemetry_sync.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/telemetry_sync.py)
- [backend\v4l2_capture.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/backend/v4l2_capture.py)
- [drone_core.py](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/drone_core.py)
- [frontend\src\components\GroundStation\GoogleMapGroundStation.tsx](file:///C:/Antigravityyyyy/pydrone/Skycon_upgrade/frontend/src/components/GroundStation/GoogleMapGroundStation.tsx)

## Audit Trail

- EXTRACTED: 1139 (23%)
- INFERRED: 3714 (77%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*