import { LatLngPoint, HomePoint } from '../types/mission';
import { GroundStationMission, GroundStationWaypoint, MissionType, MissionDrawingTool } from '../types/groundStationMap';
import { missionEngine } from './missionEngine';
import {
  mavlinkService,
  MavlinkMissionItem,
  UploadStatusResponse,
  CommandStatusResponse,
  LatestUploadSummary,
} from './mavlinkService';
import { audioService } from './audioService';
import { geofenceService } from './geofenceService';
import { fetchWithFallback } from './apiClient';
import { systemAlertService } from './systemAlertService';

export type MissionUiPhase =
  | 'IDLE'
  | 'EDITING'
  | 'UPLOADING'
  | 'VERIFIED'
  | 'EXECUTING'
  | 'IN_FLIGHT_AUTO'
  | 'ERROR';

export interface MissionVerificationState {
  uiPhase: MissionUiPhase;
  uploadState: 'IDLE' | 'QUEUED' | 'CLAIMED' | 'UPLOADING' | 'VERIFIED' | 'FAILED';
  verifiedUploadId: string | null;
  expectedCount: number;
  verifiedCount: number;
  errorMessage: string | null;
  uploadStatusDetail: string | null;
  executeCmdId: string | null;
  executeStatus: string | null;
  executeStageMessage: string | null;
  dirty: boolean;
}

export interface CircleMissionPayload {
  mission_type: 'circle';
  center: { lat: number; lon: number };
  radius_m: number;
  laps: number;
  altitude_m: number;
  speed_ms: number;
  direction: 'CW' | 'CCW';
  end_action?: 'RTL' | 'LAND';
}

export interface RectangleMissionPayload {
  mission_type: 'rectangle';
  points: Array<{ lat: number; lon: number; alt: number }>;
  altitude_m: number;
  speed_ms: number;
  end_action?: 'RTL' | 'LAND';
}

export interface WaypointsMissionPayload {
  mission_type: 'waypoints';
  points: Array<{ lat: number; lon: number; alt: number }>;
  altitude_m: number;
  speed_ms: number;
  end_action?: 'RTL' | 'LAND';
}

export type Task1UploadPayload =
  | CircleMissionPayload
  | RectangleMissionPayload
  | WaypointsMissionPayload
  | { mission_type: 'custom'; items: MavlinkMissionItem[] };

export function buildCircleMissionPayload(params: {
  center: { lat: number; lng?: number; lon?: number };
  radiusMeters: number;
  altitudeMeters?: number;
  laps?: number;
  speedMs?: number;
  direction?: 'CW' | 'CCW';
}): CircleMissionPayload {
  const lonVal = params.center.lon ?? params.center.lng ?? 0;
  return {
    mission_type: 'circle',
    center: { lat: Number(params.center.lat), lon: Number(lonVal) },
    radius_m: Math.max(5, Math.min(100, Number(params.radiusMeters || 15))),
    laps: Math.max(1, Math.round(Number(params.laps || 1))),
    altitude_m: Math.max(2, Math.min(50, Number(params.altitudeMeters ?? 7))),
    speed_ms: Math.max(0.5, Math.min(15, Number(params.speedMs ?? 2.0))),
    direction: params.direction === 'CCW' ? 'CCW' : 'CW',
    end_action: 'RTL',
  };
}

export function buildRectangleMissionPayload(params: {
  corners: Array<{ lat: number; lng?: number; lon?: number; alt?: number }>;
  altitudeMeters?: number;
  speedMs?: number;
  closeLoop?: boolean;
}): RectangleMissionPayload {
  const alt = Math.max(2, Math.min(50, Number(params.altitudeMeters ?? 10)));
  const speed = Math.max(0.5, Math.min(15, Number(params.speedMs ?? 3.0)));
  const pts = params.corners.map((c) => ({
    lat: Number(c.lat),
    lon: Number(c.lon ?? c.lng ?? 0),
    alt: Math.max(2, Math.min(50, Number(c.alt ?? alt))),
  }));
  if (params.closeLoop && pts.length >= 4) {
    const first = pts[0];
    const last = pts[pts.length - 1];
    if (Math.abs(first.lat - last.lat) > 1e-7 || Math.abs(first.lon - last.lon) > 1e-7) {
      pts.push({ ...first });
    }
  }
  return {
    mission_type: 'rectangle',
    points: pts,
    altitude_m: alt,
    speed_ms: speed,
    end_action: 'RTL',
  };
}

export function buildWaypointsMissionPayload(params: {
  waypoints: Array<{ lat: number; lng?: number; lon?: number; alt?: number; altitude?: number }>;
  altitudeMeters?: number;
  speedMs?: number;
}): WaypointsMissionPayload {
  const alt = Math.max(2, Math.min(50, Number(params.altitudeMeters ?? 10)));
  const speed = Math.max(0.5, Math.min(15, Number(params.speedMs ?? 3.0)));
  return {
    mission_type: 'waypoints',
    points: params.waypoints.map((w) => ({
      lat: Number(w.lat),
      lon: Number(w.lon ?? w.lng ?? 0),
      alt: Math.max(2, Math.min(50, Number(w.alt ?? w.altitude ?? alt))),
    })),
    altitude_m: alt,
    speed_ms: speed,
    end_action: 'RTL',
  };
}

/**
 * Calculates Haversine distance in meters between two lat/lng coordinates.
 * Reused from GoogleMap.html implementation.
 */
export function calculateHaversineDistance(
  lat1: number,
  lon1: number,
  lat2: number,
  lon2: number
): number {
  const R = 6371e3; // Earth radius in meters
  const phi1 = (lat1 * Math.PI) / 180;
  const phi2 = (lat2 * Math.PI) / 180;
  const deltaPhi = ((lat2 - lat1) * Math.PI) / 180;
  const deltaLambda = ((lon2 - lon1) * Math.PI) / 180;

  const a =
    Math.sin(deltaPhi / 2) * Math.sin(deltaPhi / 2) +
    Math.cos(phi1) * Math.cos(phi2) * Math.sin(deltaLambda / 2) * Math.sin(deltaLambda / 2);
  const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
  return R * c;
}

/**
 * Calculates initial bearing in degrees from point 1 to point 2 (0-360°).
 */
export function calculateBearing(
  lat1: number,
  lon1: number,
  lat2: number,
  lon2: number
): number {
  const phi1 = (lat1 * Math.PI) / 180;
  const phi2 = (lat2 * Math.PI) / 180;
  const deltaLambda = ((lon2 - lon1) * Math.PI) / 180;

  const y = Math.sin(deltaLambda) * Math.cos(phi2);
  const x =
    Math.cos(phi1) * Math.sin(phi2) -
    Math.sin(phi1) * Math.cos(phi2) * Math.cos(deltaLambda);
  const theta = Math.atan2(y, x);
  return (theta * (180 / Math.PI) + 360) % 360;
}

/**
 * Computes destination point given start point, distance (m) and bearing (deg).
 */
export function computeDestination(
  startLat: number,
  startLon: number,
  distanceMeters: number,
  bearingDeg: number
): LatLngPoint {
  const R = 6371e3;
  const delta = distanceMeters / R;
  const theta = (bearingDeg * Math.PI) / 180;
  const phi1 = (startLat * Math.PI) / 180;
  const lambda1 = (startLon * Math.PI) / 180;

  const phi2 = Math.asin(
    Math.sin(phi1) * Math.cos(delta) +
    Math.cos(phi1) * Math.sin(delta) * Math.cos(theta)
  );
  const lambda2 =
    lambda1 +
    Math.atan2(
      Math.sin(theta) * Math.sin(delta) * Math.cos(phi1),
      Math.cos(delta) - Math.sin(phi1) * Math.sin(phi2)
    );

  return {
    lat: (phi2 * 180) / Math.PI,
    lng: (lambda2 * 180) / Math.PI,
  };
}

/**
 * Computes polygon area in square meters using spherical approximation.
 */
export function calculatePolygonArea(coords: LatLngPoint[]): number {
  if (coords.length < 3) return 0;
  const R = 6378137;
  let total = 0;
  for (let i = 0; i < coords.length; i++) {
    const j = (i + 1) % coords.length;
    const p1 = coords[i];
    const p2 = coords[j];
    const radLat1 = (p1.lat * Math.PI) / 180;
    const radLat2 = (p2.lat * Math.PI) / 180;
    const radLon1 = (p1.lng * Math.PI) / 180;
    const radLon2 = (p2.lng * Math.PI) / 180;
    total += (radLon2 - radLon1) * (2 + Math.sin(radLat1) + Math.sin(radLat2));
  }
  return Math.abs((total * R * R) / 2);
}

/**
 * Point in polygon check using ray casting.
 */
export function isPointInPolygon(point: LatLngPoint, polygon: LatLngPoint[]): boolean {
  let inside = false;
  for (let i = 0, j = polygon.length - 1; i < polygon.length; j = i++) {
    const xi = polygon[i].lng, yi = polygon[i].lat;
    const xj = polygon[j].lng, yj = polygon[j].lat;
    const intersect =
      yi > point.lat !== yj > point.lat &&
      point.lng < ((xj - xi) * (point.lat - yi)) / (yj - yi) + xi;
    if (intersect) inside = !inside;
  }
  return inside;
}

export class GroundStationMissionService {
  private currentMission: GroundStationMission | null = null;
  private subscribers: Set<(mission: GroundStationMission | null) => void> = new Set();
  private activeDrawingTool: MissionDrawingTool = 'select';
  private toolSubscribers: Set<(tool: MissionDrawingTool) => void> = new Set();
  private verificationSubscribers: Set<(state: MissionVerificationState) => void> = new Set();

  private editGeneration: number = 0;
  private invalidatedUploadIds: Set<string> = new Set();
  private verificationState: MissionVerificationState = {
    uiPhase: 'IDLE',
    uploadState: 'IDLE',
    verifiedUploadId: null,
    expectedCount: 0,
    verifiedCount: 0,
    errorMessage: null,
    uploadStatusDetail: null,
    executeCmdId: null,
    executeStatus: null,
    executeStageMessage: null,
    dirty: false,
  };

  public subscribe(fn: (mission: GroundStationMission | null) => void): () => void {
    this.subscribers.add(fn);
    fn(this.currentMission);
    return () => this.subscribers.delete(fn);
  }

  public subscribeVerification(fn: (state: MissionVerificationState) => void): () => void {
    this.verificationSubscribers.add(fn);
    fn(this.getVerificationState());
    return () => this.verificationSubscribers.delete(fn);
  }

  public getVerificationState(): MissionVerificationState {
    return { ...this.verificationState };
  }

  private notifyVerification() {
    const snap = this.getVerificationState();
    this.verificationSubscribers.forEach((fn) => fn(snap));
  }

  public invalidateVerification(errorMessage: string | null = null, keepPhaseIdleWhenEmpty: boolean = true): void {
    this.editGeneration++;
    if (this.verificationState.verifiedUploadId) {
      this.invalidatedUploadIds.add(this.verificationState.verifiedUploadId);
    }
    const hasWps = Boolean(this.currentMission && this.currentMission.waypoints.length > 0);
    if (this.currentMission) {
      this.currentMission.isUploaded = false;
      this.currentMission.verifiedUploadId = null;
      this.currentMission.verifiedCount = 0;
    }
    this.verificationState = {
      ...this.verificationState,
      uiPhase: errorMessage ? 'ERROR' : hasWps ? 'EDITING' : keepPhaseIdleWhenEmpty ? 'IDLE' : 'EDITING',
      uploadState: 'IDLE',
      verifiedUploadId: null,
      verifiedCount: 0,
      expectedCount: 0,
      errorMessage,
      uploadStatusDetail: null,
      executeCmdId: null,
      executeStatus: null,
      executeStageMessage: null,
      dirty: true,
    };
    this.notifyVerification();
    this.notify();
  }

  public hydrateFromTelemetry(
    latestUpload: LatestUploadSummary | null,
    cloudMode: string = '',
    armed: boolean = false
  ): void {
    // Transition into live flight state if Pixhawk enters AUTO armed while executing/verified
    if (
      armed &&
      String(cloudMode || '').toUpperCase() === 'AUTO' &&
      (this.verificationState.uiPhase === 'EXECUTING' || this.verificationState.uiPhase === 'VERIFIED')
    ) {
      this.verificationState = {
        ...this.verificationState,
        uiPhase: 'IN_FLIGHT_AUTO',
        executeStageMessage: 'AUTO mission active on Pixhawk',
      };
      this.notifyVerification();
    }

    if (!latestUpload || !latestUpload.upload_id) return;
    if (this.verificationState.dirty) return;
    if (this.invalidatedUploadIds.has(latestUpload.upload_id)) return;
    if (
      this.verificationState.uploadState === 'UPLOADING' ||
      this.verificationState.uiPhase === 'UPLOADING' ||
      this.verificationState.uiPhase === 'EXECUTING'
    ) {
      return;
    }

    const isServerVerified =
      String(latestUpload.status).toUpperCase() === 'VERIFIED' &&
      latestUpload.verified === true &&
      latestUpload.expected_count > 0 &&
      latestUpload.verified_count === latestUpload.expected_count;

    if (isServerVerified && this.verificationState.verifiedUploadId !== latestUpload.upload_id) {
      this.verificationState = {
        ...this.verificationState,
        uiPhase: armed && String(cloudMode).toUpperCase() === 'AUTO' ? 'IN_FLIGHT_AUTO' : 'VERIFIED',
        uploadState: 'VERIFIED',
        verifiedUploadId: latestUpload.upload_id,
        expectedCount: latestUpload.expected_count,
        verifiedCount: latestUpload.verified_count,
        errorMessage: null,
        uploadStatusDetail: `EEPROM Verified (${latestUpload.verified_count}/${latestUpload.expected_count} WPs)`,
      };
      if (this.currentMission) {
        this.currentMission.isUploaded = true;
        this.currentMission.verifiedUploadId = latestUpload.upload_id;
        this.currentMission.expectedCount = latestUpload.expected_count;
        this.currentMission.verifiedCount = latestUpload.verified_count;
      }
      this.notifyVerification();
      this.notify();
    }
  }

  private notify() {
    this.subscribers.forEach((fn) => fn(this.currentMission));
  }

  public getCurrentMission(): GroundStationMission | null {
    return this.currentMission;
  }

  public clearMission() {
    this.currentMission = null;
    this.invalidateVerification(null, true);
    mavlinkService.clearMissionWaypoints().catch(() => {});
  }

  /**
   * Complete Mission Deletion:
   * 1. Wipes planned waypoints from local GCS memory & invalidates verification.
   * 2. Issues /api/mission/clear to clear cloud verified state and Pixhawk EEPROM.
   * 3. Resets autonomous missionEngine state.
   */
  public async deleteMission(): Promise<{ success: boolean; message: string }> {
    this.currentMission = null;
    this.activeDrawingTool = 'select';
    this.invalidateVerification(null, true);
    this.toolSubscribers.forEach((fn) => fn('select'));

    missionEngine.resetMission();

    let clearError: string | null = null;
    try {
      await mavlinkService.clearMission();
    } catch (e: any) {
      clearError = e?.message || null;
    }

    try {
      fetchWithFallback('/api/missions/active', { method: 'DELETE' }).catch(() => {});
    } catch {}

    audioService.playBeep(420, 100);
    return {
      success: clearError === null,
      message: clearError
        ? `Local path wiped; cloud clear warning: ${clearError}`
        : 'Mission successfully deleted from GCS and Flight Controller (EEPROM cleared).'
    };
  }

  public setDrawingTool(tool: MissionDrawingTool): void {
    const prev = this.activeDrawingTool;
    this.activeDrawingTool = tool;
    this.toolSubscribers.forEach((fn) => fn(tool));
    if (tool !== 'select' && tool !== prev && this.verificationState.verifiedUploadId) {
      this.invalidateVerification(null, false);
    }
  }

  public getDrawingTool(): MissionDrawingTool {
    return this.activeDrawingTool;
  }

  public updateMissionAltitude(alt: number): void {
    if (this.currentMission) {
      this.currentMission.altitude = alt;
      this.currentMission.waypoints.forEach((wp) => {
        if (wp.action !== 'RTL' && wp.action !== 'LAND') {
          wp.altitude = alt;
        }
      });
      this.invalidateVerification(null, false);
    }
    missionEngine.updateSearchAltitude(alt);
  }

  public subscribeDrawingTool(fn: (tool: MissionDrawingTool) => void): () => void {
    this.toolSubscribers.add(fn);
    fn(this.activeDrawingTool);
    return () => this.toolSubscribers.delete(fn);
  }

  // --- Dynamic Circle & Concentric Controls ---
  private circleRadiusMeters: number = 15;
  private circleLaps: number = 1;
  private circleDirection: 'CW' | 'CCW' = 'CW';
  private circleRadiusSubscribers: Set<(radius: number) => void> = new Set();

  public getCircleRadius(): number {
    return this.circleRadiusMeters;
  }

  public getCircleLaps(): number {
    return this.circleLaps;
  }

  public getCircleDirection(): 'CW' | 'CCW' {
    return this.circleDirection;
  }

  public setCircleLaps(laps: number): void {
    const clamped = Math.max(1, Math.min(10, Math.round(laps || 1)));
    this.circleLaps = clamped;
    if (this.currentMission?.missionType === 'CIRCLE' && this.currentMission.geometry?.circleCenter) {
      const c = this.currentMission.geometry.circleCenter;
      const home: HomePoint = {
        latitude: this.currentMission.homePoint.latitude,
        longitude: this.currentMission.homePoint.longitude,
        altitude: this.currentMission.homePoint.altitude || 0,
        isSet: this.currentMission.homePoint.isSet,
        timestamp: Date.now(),
      };
      this.generateCircleMission(
        c,
        this.circleRadiusMeters,
        home,
        this.currentMission.altitude,
        this.currentMission.speed,
        this.circleDirection,
        true,
        clamped
      );
    } else {
      this.invalidateVerification(null, true);
    }
  }

  public setCircleDirection(dir: 'CW' | 'CCW'): void {
    this.circleDirection = dir === 'CCW' ? 'CCW' : 'CW';
    if (this.currentMission?.missionType === 'CIRCLE' && this.currentMission.geometry?.circleCenter) {
      const c = this.currentMission.geometry.circleCenter;
      const home: HomePoint = {
        latitude: this.currentMission.homePoint.latitude,
        longitude: this.currentMission.homePoint.longitude,
        altitude: this.currentMission.homePoint.altitude || 0,
        isSet: this.currentMission.homePoint.isSet,
        timestamp: Date.now(),
      };
      this.generateCircleMission(
        c,
        this.circleRadiusMeters,
        home,
        this.currentMission.altitude,
        this.currentMission.speed,
        this.circleDirection,
        true,
        this.circleLaps
      );
    } else {
      this.invalidateVerification(null, true);
    }
  }

  public setCircleRadius(radius: number): void {
    const clamped = Math.max(5, Math.min(100, Math.round(radius)));
    this.circleRadiusMeters = clamped;
    this.circleRadiusSubscribers.forEach((fn) => fn(clamped));

    if (this.currentMission?.missionType === 'CIRCLE' && this.currentMission.geometry?.circleCenter) {
      const center = this.currentMission.geometry.circleCenter;
      const home: HomePoint = {
        latitude: this.currentMission.homePoint.latitude,
        longitude: this.currentMission.homePoint.longitude,
        altitude: this.currentMission.homePoint.altitude || 0,
        isSet: this.currentMission.homePoint.isSet,
        timestamp: Date.now(),
      };
      const alt = this.currentMission.altitude;
      const spd = this.currentMission.speed;
      this.generateCircleMission(center, clamped, home, alt, spd, this.circleDirection, true, this.circleLaps);
    } else if (this.currentMission?.missionType === 'CONCENTRIC_CIRCLE' && this.currentMission.geometry?.circleCenter) {
      const center = this.currentMission.geometry.circleCenter;
      const home: HomePoint = {
        latitude: this.currentMission.homePoint.latitude,
        longitude: this.currentMission.homePoint.longitude,
        altitude: this.currentMission.homePoint.altitude || 0,
        isSet: this.currentMission.homePoint.isSet,
        timestamp: Date.now(),
      };
      const alt = this.currentMission.altitude;
      const spd = this.currentMission.speed;
      const ring1 = Math.max(3, Math.round(clamped * 0.4));
      const ring2 = Math.max(ring1 + 3, Math.round(clamped * 0.8));
      const ring3 = Math.max(ring2 + 3, clamped);
      this.generateConcentricCircleMission(center, [ring1, ring2, ring3], home, alt, spd);
    } else {
      this.invalidateVerification(null, true);
    }
  }

  public increaseCircleRadius(stepMeters: number = 2): number {
    this.setCircleRadius(this.circleRadiusMeters + stepMeters);
    return this.circleRadiusMeters;
  }

  public decreaseCircleRadius(stepMeters: number = 2): number {
    this.setCircleRadius(this.circleRadiusMeters - stepMeters);
    return this.circleRadiusMeters;
  }

  public subscribeCircleRadius(fn: (radius: number) => void): () => void {
    this.circleRadiusSubscribers.add(fn);
    fn(this.circleRadiusMeters);
    return () => this.circleRadiusSubscribers.delete(fn);
  }

  // --- Configurable Shared Mission Parameters ---
  private defaultAltitudeMeters: number = (() => {
    try {
      const stored = localStorage.getItem('skycon_mission_altitude');
      return stored ? Math.max(2, Math.min(25, parseFloat(stored))) : 7;
    } catch {
      return 7;
    }
  })();
  private defaultSpeedMps: number = (() => {
    try {
      const stored = localStorage.getItem('skycon_mission_speed');
      return stored ? Math.max(0.5, Math.min(15, parseFloat(stored))) : 2.0;
    } catch {
      return 2.0;
    }
  })();
  private altitudeSubscribers: Set<(alt: number) => void> = new Set();
  private speedSubscribers: Set<(speed: number) => void> = new Set();

  public getDefaultAltitude(): number {
    return this.defaultAltitudeMeters;
  }

  public setDefaultAltitude(alt: number, syncMission: boolean = true): void {
    const clamped = Math.max(2, Math.min(25, Math.round(alt * 10) / 10));
    this.defaultAltitudeMeters = clamped;
    try {
      localStorage.setItem('skycon_mission_altitude', String(clamped));
    } catch {}

    if (syncMission) {
      this.updateMissionAltitude(clamped);
    } else {
      this.invalidateVerification(null, true);
    }
    this.altitudeSubscribers.forEach((fn) => fn(clamped));
  }

  public subscribeDefaultAltitude(fn: (alt: number) => void): () => void {
    this.altitudeSubscribers.add(fn);
    fn(this.defaultAltitudeMeters);
    return () => this.altitudeSubscribers.delete(fn);
  }

  public getDefaultSpeed(): number {
    return this.defaultSpeedMps;
  }

  public setDefaultSpeed(speed: number): void {
    const clamped = Math.max(0.5, Math.min(15, Math.round(speed * 10) / 10));
    this.defaultSpeedMps = clamped;
    try {
      localStorage.setItem('skycon_mission_speed', String(clamped));
    } catch {}
    if (this.currentMission) {
      this.currentMission.speed = clamped;
      this.currentMission.waypoints.forEach((wp) => {
        wp.speed = clamped;
      });
    }
    this.invalidateVerification(null, true);
    this.speedSubscribers.forEach((fn) => fn(clamped));
  }

  public subscribeDefaultSpeed(fn: (speed: number) => void): () => void {
    this.speedSubscribers.add(fn);
    fn(this.defaultSpeedMps);
    return () => this.speedSubscribers.delete(fn);
  }

  /**
   * Generates mission for ordered WAYPOINTS.
   */
  public generateWaypointMission(
    points: LatLngPoint[],
    homePoint: HomePoint,
    altitude: number,
    speed: number,
    autoReturnToHome: boolean = true
  ): GroundStationMission {
    const validAlt = Math.max(2, Math.min(120, altitude));
    const validSpeed = Math.max(1, Math.min(15, speed));

    const waypoints: GroundStationWaypoint[] = [];
    let cumulativeDistance = 0;
    let prevLat = homePoint.isSet ? homePoint.latitude : (points[0]?.lat || 0);
    let prevLng = homePoint.isSet ? homePoint.longitude : (points[0]?.lng || 0);

    // Transit from Home Point to W1
    points.forEach((pt, index) => {
      const legDist = calculateHaversineDistance(prevLat, prevLng, pt.lat, pt.lng);
      cumulativeDistance += legDist;
      waypoints.push({
        id: `WP_${index + 1}`,
        index: index + 1,
        lat: pt.lat,
        lng: pt.lng,
        altitude: validAlt,
        speed: validSpeed,
        action: 'NAVIGATE',
        name: `Waypoint ${index + 1}`,
        distanceFromPreviousMeters: Math.round(legDist * 10) / 10,
      });
      prevLat = pt.lat;
      prevLng = pt.lng;
    });

    // Optional RTL leg back to Home Point
    if (autoReturnToHome && homePoint.isSet && points.length > 0) {
      const rtlDist = calculateHaversineDistance(prevLat, prevLng, homePoint.latitude, homePoint.longitude);
      cumulativeDistance += rtlDist;
      waypoints.push({
        id: `WP_RTL`,
        index: waypoints.length + 1,
        lat: homePoint.latitude,
        lng: homePoint.longitude,
        altitude: validAlt,
        speed: validSpeed,
        action: 'RTL',
        name: 'Return To Home (RTL)',
        distanceFromPreviousMeters: Math.round(rtlDist * 10) / 10,
      });
    }

    const estimatedDuration = Math.round(
      (cumulativeDistance / validSpeed) + (waypoints.length * 2.5) + (validAlt / 2.0)
    );

    const mission: GroundStationMission = {
      id: `MSN_WP_${Date.now().toString(36).toUpperCase()}`,
      homePoint: {
        latitude: homePoint.latitude,
        longitude: homePoint.longitude,
        altitude: homePoint.altitude || 0,
        isSet: homePoint.isSet,
      },
      missionType: 'WAYPOINTS',
      altitude: validAlt,
      speed: validSpeed,
      waypoints,
      totalDistance: Math.round(cumulativeDistance * 10) / 10,
      estimatedDuration,
      geometry: {
        type: 'point',
        coordinates: points,
      },
      isUploaded: false,
      createdAt: Date.now(),
    };

    this.currentMission = mission;
    this.invalidateVerification(null, false);
    return mission;
  }

  /**
   * Generates a 4-corner Rectangle Perimeter Mission (supports 2 diagonal corners or 4 explicit corners).
   */
  public generateRectangleMission(
    rawCorners: LatLngPoint[],
    homePoint: HomePoint = { latitude: 0, longitude: 0, altitude: 0, timestamp: 0, isSet: false },
    altitude: number = this.defaultAltitudeMeters,
    speed: number = this.defaultSpeedMps,
    closeLoop: boolean = true
  ): GroundStationMission {
    const validAlt = Math.max(2, Math.min(25, altitude || 7));
    const validSpeed = Math.max(0.5, Math.min(15, speed || 2.0));
    let corners: LatLngPoint[] = [];

    if (rawCorners.length === 2) {
      const [p0, p1] = rawCorners;
      corners = [
        { lat: p0.lat, lng: p0.lng },
        { lat: p0.lat, lng: p1.lng },
        { lat: p1.lat, lng: p1.lng },
        { lat: p1.lat, lng: p0.lng },
      ];
    } else if (rawCorners.length >= 3) {
      corners = rawCorners.map((p) => ({ lat: p.lat, lng: p.lng }));
    } else {
      throw new Error('Rectangle mission requires at least 2 diagonal corners or 4 corner points.');
    }

    const waypoints: GroundStationWaypoint[] = [];
    let cumulativeDistance = 0;
    let prevLat = homePoint.isSet ? homePoint.latitude : corners[0].lat;
    let prevLng = homePoint.isSet ? homePoint.longitude : corners[0].lng;

    const perimeterPts = closeLoop && corners.length >= 3 ? [...corners, { ...corners[0] }] : [...corners];
    perimeterPts.forEach((pt, idx) => {
      const legDist = calculateHaversineDistance(prevLat, prevLng, pt.lat, pt.lng);
      cumulativeDistance += legDist;
      waypoints.push({
        id: `RECT_WP_${idx + 1}`,
        index: idx + 1,
        lat: pt.lat,
        lng: pt.lng,
        altitude: validAlt,
        speed: validSpeed,
        action: 'NAVIGATE',
        name: idx < corners.length ? `Corner ${idx + 1}` : 'Return to Corner 1',
        distanceFromPreviousMeters: Math.round(legDist * 10) / 10,
      });
      prevLat = pt.lat;
      prevLng = pt.lng;
    });

    if (homePoint.isSet) {
      const rtlDist = calculateHaversineDistance(prevLat, prevLng, homePoint.latitude, homePoint.longitude);
      cumulativeDistance += rtlDist;
      waypoints.push({
        id: 'RECT_RTL',
        index: waypoints.length + 1,
        lat: homePoint.latitude,
        lng: homePoint.longitude,
        altitude: validAlt,
        speed: validSpeed,
        action: 'RTL',
        name: 'Return To Home (RTL)',
        distanceFromPreviousMeters: Math.round(rtlDist * 10) / 10,
      });
    }

    const estimatedDuration = Math.round(cumulativeDistance / validSpeed + waypoints.length * 1.5 + validAlt / 2.0);
    const mission: GroundStationMission = {
      id: `MSN_RECT_${Date.now().toString(36).toUpperCase()}`,
      homePoint: {
        latitude: homePoint.latitude,
        longitude: homePoint.longitude,
        altitude: homePoint.altitude || 0,
        isSet: homePoint.isSet,
      },
      missionType: 'RECTANGLE',
      altitude: validAlt,
      speed: validSpeed,
      waypoints,
      totalDistance: Math.round(cumulativeDistance * 10) / 10,
      estimatedDuration,
      geometry: {
        type: 'rectangle',
        coordinates: corners,
        areaSquareMeters: calculatePolygonArea(corners),
      },
      isUploaded: false,
      createdAt: Date.now(),
    };

    this.currentMission = mission;
    this.invalidateVerification(null, false);
    return mission;
  }

  public updateWaypointPosition(wpIndex: number, lat: number, lng: number): void {
    if (!this.currentMission) return;
    if (this.currentMission.missionType === 'RECTANGLE' && this.currentMission.geometry?.coordinates) {
      const corners = [...this.currentMission.geometry.coordinates];
      if (wpIndex >= 0 && wpIndex < corners.length) {
        corners[wpIndex] = { lat, lng };
        const home: HomePoint = {
          latitude: this.currentMission.homePoint.latitude,
          longitude: this.currentMission.homePoint.longitude,
          altitude: this.currentMission.homePoint.altitude || 0,
          isSet: this.currentMission.homePoint.isSet,
          timestamp: Date.now(),
        };
        this.generateRectangleMission(corners, home, this.currentMission.altitude, this.currentMission.speed);
        return;
      }
    }
    const wp = this.currentMission.waypoints[wpIndex];
    if (!wp) return;
    wp.lat = lat;
    wp.lng = lng;
    if (this.currentMission.geometry?.coordinates && this.currentMission.geometry.coordinates[wpIndex]) {
      this.currentMission.geometry.coordinates[wpIndex] = { lat, lng };
    }
    this.invalidateVerification(null, false);
  }

  /**
   * Generates mission for a continuous PATH / POLYLINE.
   * Preserves drawn vertex order, calculates directional headings,
   * and subdivides long stretches if needed.
   */
  public generatePathMission(
    pathPoints: LatLngPoint[],
    homePoint: HomePoint,
    altitude: number,
    speed: number,
    maxSegmentSpacingMeters: number = 30,
    autoReturnToHome: boolean = true
  ): GroundStationMission {
    const validAlt = Math.max(2, Math.min(120, altitude));
    const validSpeed = Math.max(1, Math.min(15, speed));

    if (pathPoints.length < 2) {
      throw new Error('Path mission requires at least 2 points.');
    }

    // Interpolate points along path if segment exceeds maxSegmentSpacingMeters
    const interpolated: LatLngPoint[] = [];
    for (let i = 0; i < pathPoints.length - 1; i++) {
      const p1 = pathPoints[i];
      const p2 = pathPoints[i + 1];
      interpolated.push(p1);

      const segmentDist = calculateHaversineDistance(p1.lat, p1.lng, p2.lat, p2.lng);
      if (segmentDist > maxSegmentSpacingMeters) {
        const numDivisions = Math.ceil(segmentDist / maxSegmentSpacingMeters);
        for (let step = 1; step < numDivisions; step++) {
          const ratio = step / numDivisions;
          interpolated.push({
            lat: p1.lat + (p2.lat - p1.lat) * ratio,
            lng: p1.lng + (p2.lng - p1.lng) * ratio,
          });
        }
      }
    }
    interpolated.push(pathPoints[pathPoints.length - 1]);

    const waypoints: GroundStationWaypoint[] = [];
    let cumulativeDistance = 0;
    let prevLat = homePoint.isSet ? homePoint.latitude : interpolated[0].lat;
    let prevLng = homePoint.isSet ? homePoint.longitude : interpolated[0].lng;

    interpolated.forEach((pt, idx) => {
      const legDist = calculateHaversineDistance(prevLat, prevLng, pt.lat, pt.lng);
      cumulativeDistance += legDist;
      waypoints.push({
        id: `PATH_WP_${idx + 1}`,
        index: idx + 1,
        lat: pt.lat,
        lng: pt.lng,
        altitude: validAlt,
        speed: validSpeed,
        action: 'NAVIGATE',
        name: idx === 0 ? 'Path Start' : idx === interpolated.length - 1 ? 'Path Finish' : `Path Pt ${idx + 1}`,
        distanceFromPreviousMeters: Math.round(legDist * 10) / 10,
      });
      prevLat = pt.lat;
      prevLng = pt.lng;
    });

    if (autoReturnToHome && homePoint.isSet) {
      const rtlDist = calculateHaversineDistance(prevLat, prevLng, homePoint.latitude, homePoint.longitude);
      cumulativeDistance += rtlDist;
      waypoints.push({
        id: `PATH_RTL`,
        index: waypoints.length + 1,
        lat: homePoint.latitude,
        lng: homePoint.longitude,
        altitude: validAlt,
        speed: validSpeed,
        action: 'RTL',
        name: 'Return To Home (RTL)',
        distanceFromPreviousMeters: Math.round(rtlDist * 10) / 10,
      });
    }

    const estimatedDuration = Math.round(
      (cumulativeDistance / validSpeed) + (waypoints.length * 1.5) + (validAlt / 2.0)
    );

    const mission: GroundStationMission = {
      id: `MSN_PATH_${Date.now().toString(36).toUpperCase()}`,
      homePoint: {
        latitude: homePoint.latitude,
        longitude: homePoint.longitude,
        altitude: homePoint.altitude || 0,
        isSet: homePoint.isSet,
      },
      missionType: 'PATH',
      altitude: validAlt,
      speed: validSpeed,
      waypoints,
      totalDistance: Math.round(cumulativeDistance * 10) / 10,
      estimatedDuration,
      geometry: {
        type: 'path',
        coordinates: pathPoints,
      },
      isUploaded: false,
      createdAt: Date.now(),
    };

    this.currentMission = mission;
    this.invalidateVerification(null, false);
    return mission;
  }

  /**
   * Generates mission for a CIRCLE ORBIT or circular survey.
   * Waypoint count is dynamically derived from radius to achieve smooth flight arc.
   */
  public generateCircleMission(
    center: LatLngPoint,
    radiusMeters: number = this.circleRadiusMeters,
    homePoint: HomePoint,
    altitude: number = 7,
    speed: number = 2.0,
    direction: 'CW' | 'CCW' = this.circleDirection,
    autoReturnToHome: boolean = true,
    laps: number = this.circleLaps
  ): GroundStationMission {
    const validAlt = Math.max(2, Math.min(25, altitude || 7));
    const validSpeed = Math.max(0.5, Math.min(15, speed || 2.0));
    const validRadius = Math.max(5, Math.min(100, radiusMeters));
    const validLaps = Math.max(1, Math.round(laps || 1));
    this.circleRadiusMeters = validRadius;
    this.circleDirection = direction;
    this.circleLaps = validLaps;

    const numWaypoints = 12;

    const homeBearing = homePoint.isSet
      ? calculateBearing(homePoint.latitude, homePoint.longitude, center.lat, center.lng)
      : 0;

    const waypoints: GroundStationWaypoint[] = [];
    let cumulativeDistance = 0;
    let prevLat = homePoint.isSet ? homePoint.latitude : center.lat;
    let prevLng = homePoint.isSet ? homePoint.longitude : center.lng;

    const circleCoords: LatLngPoint[] = [];

    for (let lap = 0; lap < validLaps; lap++) {
      for (let i = 0; i < numWaypoints; i++) {
        const stepAngle = (360 / numWaypoints) * i;
        const angle =
          direction === 'CW'
            ? (homeBearing + stepAngle) % 360
            : (homeBearing - stepAngle + 360) % 360;

        const wpPos = computeDestination(center.lat, center.lng, validRadius, angle);
        if (lap === 0) {
          circleCoords.push(wpPos);
        }

        const legDist = calculateHaversineDistance(prevLat, prevLng, wpPos.lat, wpPos.lng);
        cumulativeDistance += legDist;

        waypoints.push({
          id: `CIRC_L${lap + 1}_WP_${i + 1}`,
          index: waypoints.length + 1,
          lat: wpPos.lat,
          lng: wpPos.lng,
          altitude: validAlt,
          speed: validSpeed,
          action: 'ORBIT',
          name: lap === 0 && i === 0 ? 'Orbit Entry' : `Lap ${lap + 1} Pt ${i + 1}`,
          distanceFromPreviousMeters: Math.round(legDist * 10) / 10,
        });

        prevLat = wpPos.lat;
        prevLng = wpPos.lng;
      }
    }

    if (autoReturnToHome && homePoint.isSet) {
      const rtlDist = calculateHaversineDistance(prevLat, prevLng, homePoint.latitude, homePoint.longitude);
      cumulativeDistance += rtlDist;
      waypoints.push({
        id: `CIRC_RTL`,
        index: waypoints.length + 1,
        lat: homePoint.latitude,
        lng: homePoint.longitude,
        altitude: validAlt,
        speed: validSpeed,
        action: 'RTL',
        name: 'Return To Home (RTL)',
        distanceFromPreviousMeters: Math.round(rtlDist * 10) / 10,
      });
    }

    const estimatedDuration = Math.round(
      cumulativeDistance / validSpeed + waypoints.length * 1.0 + validAlt / 2.0
    );

    const mission: GroundStationMission = {
      id: `MSN_CIRC_${Date.now().toString(36).toUpperCase()}`,
      homePoint: {
        latitude: homePoint.latitude,
        longitude: homePoint.longitude,
        altitude: homePoint.altitude || 0,
        isSet: homePoint.isSet,
      },
      missionType: 'CIRCLE',
      altitude: validAlt,
      speed: validSpeed,
      waypoints,
      totalDistance: Math.round(cumulativeDistance * 10) / 10,
      estimatedDuration,
      geometry: {
        type: 'circle',
        circleCenter: center,
        circleRadiusMeters: validRadius,
        circleDirection: direction,
        laps: validLaps,
        areaSquareMeters: Math.PI * validRadius * validRadius,
        coordinates: circleCoords,
      },
      isUploaded: false,
      createdAt: Date.now(),
    };

    this.currentMission = mission;
    this.invalidateVerification(null, false);
    return mission;
  }

  /**
   * Generates mission for CONCENTRIC CIRCULAR ORBITS.
   * Creates expanding or contracting circular rings around a central coordinate.
   * Ring radii in meters (e.g. [5, 10, 15] or [8, 16, 24]).
   */
  public generateConcentricCircleMission(
    center: LatLngPoint,
    ringRadiiMeters: number[] = [6, 12, 18],
    homePoint: HomePoint,
    altitude: number = 5,
    speed: number = 4.0,
    direction: 'CW' | 'CCW' = 'CW',
    autoReturnToHome: boolean = true
  ): GroundStationMission {
    const validAlt = Math.max(2, Math.min(120, altitude));
    const validSpeed = Math.max(1, Math.min(15, speed));
    const sanitizedRadii = ringRadiiMeters.length > 0 ? ringRadiiMeters : [6, 12, 18];

    const homeBearing = homePoint.isSet
      ? calculateBearing(homePoint.latitude, homePoint.longitude, center.lat, center.lng)
      : 0;

    const waypoints: GroundStationWaypoint[] = [];
    let cumulativeDistance = 0;
    let prevLat = homePoint.isSet ? homePoint.latitude : center.lat;
    let prevLng = homePoint.isSet ? homePoint.longitude : center.lng;
    const allCoords: LatLngPoint[] = [];

    let globalWpIndex = 1;

    sanitizedRadii.forEach((radius, ringIdx) => {
      const validRadius = Math.max(3, Math.min(500, radius));
      const circumference = 2 * Math.PI * validRadius;
      // 8 to 24 points per ring depending on radius
      const numPoints = Math.max(8, Math.min(24, Math.round(circumference / 12)));

      for (let i = 0; i <= numPoints; i++) {
        const stepAngle = (360 / numPoints) * i;
        const angle = direction === 'CW'
          ? (homeBearing + stepAngle) % 360
          : (homeBearing - stepAngle + 360) % 360;

        const wpPos = computeDestination(center.lat, center.lng, validRadius, angle);
        allCoords.push(wpPos);

        const legDist = calculateHaversineDistance(prevLat, prevLng, wpPos.lat, wpPos.lng);
        cumulativeDistance += legDist;

        waypoints.push({
          id: `CONC_R${ringIdx + 1}_WP_${i + 1}`,
          index: globalWpIndex++,
          lat: wpPos.lat,
          lng: wpPos.lng,
          altitude: validAlt,
          speed: validSpeed,
          action: 'ORBIT',
          name: `Ring ${ringIdx + 1} (${validRadius}m) - Pt ${i + 1}`,
          distanceFromPreviousMeters: Math.round(legDist * 10) / 10,
        });

        prevLat = wpPos.lat;
        prevLng = wpPos.lng;
      }
    });

    if (autoReturnToHome && homePoint.isSet) {
      const rtlDist = calculateHaversineDistance(prevLat, prevLng, homePoint.latitude, homePoint.longitude);
      cumulativeDistance += rtlDist;
      waypoints.push({
        id: `CONC_RTL`,
        index: globalWpIndex,
        lat: homePoint.latitude,
        lng: homePoint.longitude,
        altitude: validAlt,
        speed: validSpeed,
        action: 'RTL',
        name: 'Return To Home (RTL)',
        distanceFromPreviousMeters: Math.round(rtlDist * 10) / 10,
      });
    }

    const estimatedDuration = Math.round(
      (cumulativeDistance / validSpeed) + (waypoints.length * 1.2) + (validAlt / 2.0)
    );

    const maxRadius = Math.max(...sanitizedRadii);

    const mission: GroundStationMission = {
      id: `MSN_CONC_${Date.now().toString(36).toUpperCase()}`,
      homePoint: {
        latitude: homePoint.latitude,
        longitude: homePoint.longitude,
        altitude: homePoint.altitude || 0,
        isSet: homePoint.isSet,
      },
      missionType: 'CIRCLE',
      altitude: validAlt,
      speed: validSpeed,
      waypoints,
      totalDistance: Math.round(cumulativeDistance * 10) / 10,
      estimatedDuration,
      geometry: {
        type: 'circle',
        circleCenter: center,
        circleRadiusMeters: maxRadius,
        areaSquareMeters: Math.PI * maxRadius * maxRadius,
        coordinates: allCoords,
      },
      isUploaded: false,
      createdAt: Date.now(),
    };

    this.currentMission = mission;
    this.invalidateVerification(null, false);
    return mission;
  }

  /**
   * AERORECON Section 4: MODE B — AUTONOMOUS SEARCH MISSION
   * Generates a validated, executable search mission from 4 configurable values:
   * 1. Search Altitude: default 10m (safe envelope 5m–50m)
   * 2. Search Radius: 5m, 10m, 50m, or custom
   * 3. Search Algorithm:
   *    A. Tangential / Circular Search
   *    B. Spiral Search (Archimedean expanding spiral)
   * 4. Mission Time Limit: duration in minutes
   * 
   * Calculates search distance, return-to-launch distance, and reserves safe return time.
   */
  public generateAutonomousSearchMission(
    center: LatLngPoint,
    radiusMeters: number = 10,
    algorithm: 'TANGENTIAL_CIRCULAR' | 'SPIRAL' | 'RECTANGULAR_SPIRAL' | 'SQUARE_SPIRAL' | 'BOUSTROPHEDON' | 'INWARD_SPIRAL' | 'EXPANDING_SPIRAL' | 'PERIMETER' | 'MANUAL_WAYPOINTS' = 'BOUSTROPHEDON',
    homePoint: HomePoint = { latitude: 0, longitude: 0, altitude: 0, timestamp: 0, isSet: false },
    altitude: number = 5,
    timeLimitMinutes: number = 4,
    speed: number = 4.0,
    boundaryDimensions?: { width: number; height: number }
  ): {
    mission: GroundStationMission;
    searchDuration: number;
    returnDuration: number;
    totalDuration: number;
    isFeasible: boolean;
    feasibilityReason?: string;
  } {
    const validAlt = Math.max(2, Math.min(50, altitude || 5));
    const validRadius = Math.max(5, Math.min(500, radiusMeters || 10));
    const validSpeed = Math.max(1, Math.min(10, speed || 4.0));

    const homeLat = homePoint && homePoint.isSet ? homePoint.latitude : center.lat;
    const homeLon = homePoint && homePoint.isSet ? homePoint.longitude : center.lng;

    const waypoints: GroundStationWaypoint[] = [];
    const boundaryCoords: LatLngPoint[] = [];
    let cumulativeDistance = 0;
    let prevLat = homeLat;
    let prevLng = homeLon;

    // Calculate adaptive lane spacing from camera horizontal FOV (68 deg) and 25% overlap
    const gw = 2.0 * validAlt * Math.tan((68.0 * Math.PI / 180.0) / 2.0);
    const laneSpacing = Math.max(2.5, gw * 0.75);

    let boundaryArea = 0;
    const isRectOrSquare = algorithm === 'RECTANGULAR_SPIRAL' || algorithm === 'SQUARE_SPIRAL';
    const widthMeters = boundaryDimensions?.width || (algorithm === 'SQUARE_SPIRAL' ? validRadius * 2 : validRadius * 2.4);
    const heightMeters = boundaryDimensions?.height || (algorithm === 'SQUARE_SPIRAL' ? validRadius * 2 : validRadius * 1.6);

    if (isRectOrSquare) {
      boundaryArea = widthMeters * heightMeters;
      const hw = widthMeters / 2.0;
      const hh = heightMeters / 2.0;
      const rEarth = 6378137.0;
      const dLatHalf = (hh / rEarth) * (180.0 / Math.PI);
      const dLonHalf = (hw / (rEarth * Math.cos(center.lat * Math.PI / 180.0))) * (180.0 / Math.PI);

      boundaryCoords.push(
        { lat: center.lat - dLatHalf, lng: center.lng - dLonHalf },
        { lat: center.lat + dLatHalf, lng: center.lng - dLonHalf },
        { lat: center.lat + dLatHalf, lng: center.lng + dLonHalf },
        { lat: center.lat - dLatHalf, lng: center.lng + dLonHalf },
        { lat: center.lat - dLatHalf, lng: center.lng - dLonHalf }
      );

      const effW = Math.max(4.0, widthMeters - 4.0);
      const effH = Math.max(4.0, heightMeters - 4.0);
      const aspect = effH / Math.max(1.0, effW);

      let curW = Math.min(effW, laneSpacing);
      let curH = Math.min(effH, laneSpacing * aspect);
      let k = 1;

      while (curW <= effW || curH <= effH) {
        const curHw = Math.min(effW, curW) / 2.0;
        const curHh = Math.min(effH, curH) / 2.0;

        const loopCorners: [number, number][] = [
          [-curHw, -curHh],
          [-curHw, curHh],
          [curHw, curHh],
          [curHw, -curHh]
        ];

        for (const [dx, dy] of loopCorners) {
          const dLat = (dy / rEarth) * (180.0 / Math.PI);
          const dLon = (dx / (rEarth * Math.cos(center.lat * Math.PI / 180.0))) * (180.0 / Math.PI);
          const wpPos = { lat: center.lat + dLat, lng: center.lng + dLon };

          const legDist = calculateHaversineDistance(prevLat, prevLng, wpPos.lat, wpPos.lng);
          cumulativeDistance += legDist;

          waypoints.push({
            id: 'RECT_SPRL_' + k,
            index: k,
            lat: Number(wpPos.lat.toFixed(7)),
            lng: Number(wpPos.lng.toFixed(7)),
            altitude: validAlt,
            speed: validSpeed,
            action: 'NAVIGATE',
            name: 'Rect Sweep Pt ' + k,
            distanceFromPreviousMeters: Math.round(legDist * 10) / 10
          });

          prevLat = wpPos.lat;
          prevLng = wpPos.lng;
          k++;
        }

        curW += laneSpacing;
        curH += laneSpacing * aspect;
      }
    } else if (algorithm === 'BOUSTROPHEDON') {
      boundaryArea = widthMeters * heightMeters;
      const hw = widthMeters / 2.0;
      const hh = heightMeters / 2.0;
      const rEarth = 6378137.0;
      const dLatHalf = (hh / rEarth) * (180.0 / Math.PI);
      const dLonHalf = (hw / (rEarth * Math.cos(center.lat * Math.PI / 180.0))) * (180.0 / Math.PI);

      boundaryCoords.push(
        { lat: center.lat - dLatHalf, lng: center.lng - dLonHalf },
        { lat: center.lat + dLatHalf, lng: center.lng - dLonHalf },
        { lat: center.lat + dLatHalf, lng: center.lng + dLonHalf },
        { lat: center.lat - dLatHalf, lng: center.lng + dLonHalf },
        { lat: center.lat - dLatHalf, lng: center.lng - dLonHalf }
      );

      const numLanes = Math.max(2, Math.ceil(heightMeters / laneSpacing));
      const actualSpacing = heightMeters / (numLanes + 1);
      let k = 1;

      for (let i = 1; i <= numLanes; i++) {
        const y = -hh + i * actualSpacing;
        const isLeftToRight = (i % 2 === 1);
        const xStart = isLeftToRight ? -hw + 1.5 : hw - 1.5;
        const xEnd = isLeftToRight ? hw - 1.5 : -hw + 1.5;

        const pts = [
          { x: xStart, y },
          { x: xEnd, y }
        ];

        for (const pt of pts) {
          const dLat = (pt.y / rEarth) * (180.0 / Math.PI);
          const dLon = (pt.x / (rEarth * Math.cos(center.lat * Math.PI / 180.0))) * (180.0 / Math.PI);
          const wpPos = { lat: center.lat + dLat, lng: center.lng + dLon };

          const legDist = calculateHaversineDistance(prevLat, prevLng, wpPos.lat, wpPos.lng);
          cumulativeDistance += legDist;

          waypoints.push({
            id: 'BOUST_' + k,
            index: k,
            lat: Number(wpPos.lat.toFixed(7)),
            lng: Number(wpPos.lng.toFixed(7)),
            altitude: validAlt,
            speed: validSpeed,
            action: 'NAVIGATE',
            name: `Lane ${i} Pt ${k}`,
            distanceFromPreviousMeters: Math.round(legDist * 10) / 10
          });

          prevLat = wpPos.lat;
          prevLng = wpPos.lng;
          k++;
        }
      }
    } else if (algorithm === 'PERIMETER') {
      boundaryArea = widthMeters * heightMeters;
      const hw = widthMeters / 2.0;
      const hh = heightMeters / 2.0;
      const rEarth = 6378137.0;
      const dLatHalf = (hh / rEarth) * (180.0 / Math.PI);
      const dLonHalf = (hw / (rEarth * Math.cos(center.lat * Math.PI / 180.0))) * (180.0 / Math.PI);

      boundaryCoords.push(
        { lat: center.lat - dLatHalf, lng: center.lng - dLonHalf },
        { lat: center.lat + dLatHalf, lng: center.lng - dLonHalf },
        { lat: center.lat + dLatHalf, lng: center.lng + dLonHalf },
        { lat: center.lat - dLatHalf, lng: center.lng + dLonHalf },
        { lat: center.lat - dLatHalf, lng: center.lng - dLonHalf }
      );

      const perimeterCorners = [
        { lat: center.lat - dLatHalf, lng: center.lng - dLonHalf },
        { lat: center.lat + dLatHalf, lng: center.lng - dLonHalf },
        { lat: center.lat + dLatHalf, lng: center.lng + dLonHalf },
        { lat: center.lat - dLatHalf, lng: center.lng + dLonHalf },
        { lat: center.lat - dLatHalf, lng: center.lng - dLonHalf }
      ];

      perimeterCorners.forEach((pt, k) => {
        const legDist = calculateHaversineDistance(prevLat, prevLng, pt.lat, pt.lng);
        cumulativeDistance += legDist;
        waypoints.push({
          id: 'PERIM_' + (k + 1),
          index: k + 1,
          lat: Number(pt.lat.toFixed(7)),
          lng: Number(pt.lng.toFixed(7)),
          altitude: validAlt,
          speed: validSpeed,
          action: 'NAVIGATE',
          name: `Perimeter Corner ${k + 1}`,
          distanceFromPreviousMeters: Math.round(legDist * 10) / 10
        });
        prevLat = pt.lat;
        prevLng = pt.lng;
      });
    } else if (algorithm === 'TANGENTIAL_CIRCULAR') {
      boundaryArea = Math.PI * validRadius * validRadius;
      const boundaryPoints = 32;
      for (let b = 0; b <= boundaryPoints; b++) {
        const bAngle = (360 / boundaryPoints) * b;
        boundaryCoords.push(computeDestination(center.lat, center.lng, validRadius, bAngle));
      }

      const homeBearing = homePoint && homePoint.isSet
        ? calculateBearing(homeLat, homeLon, center.lat, center.lng)
        : 0;

      const circumference = 2 * Math.PI * validRadius;
      const numWaypoints = Math.max(8, Math.min(24, Math.round(circumference / 12)));

      for (let i = 0; i <= numWaypoints; i++) {
        const stepAngle = (360 / numWaypoints) * i;
        const angle = (homeBearing + stepAngle) % 360;
        const wpPos = computeDestination(center.lat, center.lng, validRadius, angle);

        const legDist = calculateHaversineDistance(prevLat, prevLng, wpPos.lat, wpPos.lng);
        cumulativeDistance += legDist;

        waypoints.push({
          id: 'TANG_WP_' + (i + 1),
          index: i + 1,
          lat: Number(wpPos.lat.toFixed(7)),
          lng: Number(wpPos.lng.toFixed(7)),
          altitude: validAlt,
          speed: validSpeed,
          action: 'ORBIT',
          name: i === 0 ? 'Tangential Entry' : i === numWaypoints ? 'Orbit Final' : 'Circle Pt ' + (i + 1),
          distanceFromPreviousMeters: Math.round(legDist * 10) / 10
        });

        prevLat = wpPos.lat;
        prevLng = wpPos.lng;
      }
    } else {
      boundaryArea = Math.PI * validRadius * validRadius;
      const boundaryPoints = 32;
      for (let b = 0; b <= boundaryPoints; b++) {
        const bAngle = (360 / boundaryPoints) * b;
        boundaryCoords.push(computeDestination(center.lat, center.lng, validRadius, bAngle));
      }

      const effectiveRadius = Math.max(4.0, validRadius - 2.0);
      const bArchimedes = laneSpacing / (2.0 * Math.PI);
      const maxTheta = effectiveRadius / bArchimedes;
      const thetaStep = Math.PI / 6.0;
      const isInward = algorithm === 'INWARD_SPIRAL';
      let curTheta = isInward ? maxTheta : Math.PI / 4.0;
      let k = 1;

      while (isInward ? (curTheta >= Math.PI / 4.0 - 0.05) : (curTheta <= maxTheta + 0.1)) {
        const r = Math.min(effectiveRadius, bArchimedes * curTheta);
        const dx = r * Math.sin(curTheta);
        const dy = r * Math.cos(curTheta);

        const rEarth = 6378137.0;
        const dLat = (dy / rEarth) * (180.0 / Math.PI);
        const dLon = (dx / (rEarth * Math.cos(center.lat * Math.PI / 180.0))) * (180.0 / Math.PI);
        const wpPos = { lat: center.lat + dLat, lng: center.lng + dLon };

        const legDist = calculateHaversineDistance(prevLat, prevLng, wpPos.lat, wpPos.lng);
        cumulativeDistance += legDist;

        waypoints.push({
          id: (isInward ? 'IN_SPRL_WP_' : 'SPRL_WP_') + k,
          index: k,
          lat: Number(wpPos.lat.toFixed(7)),
          lng: Number(wpPos.lng.toFixed(7)),
          altitude: validAlt,
          speed: validSpeed,
          action: 'NAVIGATE',
          name: isInward
            ? (k === 1 ? 'Inward Perimeter Entry' : `Inward Ring ${Math.ceil(k / 12)}`)
            : (k === 1 ? 'Spiral Origin' : `Spiral Loop ${Math.ceil(k / 12)}`),
          distanceFromPreviousMeters: Math.round(legDist * 10) / 10
        });

        prevLat = wpPos.lat;
        prevLng = wpPos.lng;
        if (isInward) {
          curTheta -= thetaStep;
        } else {
          curTheta += thetaStep;
        }
        k++;
      }
    }

    const rtlDist = calculateHaversineDistance(prevLat, prevLng, homeLat, homeLon);
    cumulativeDistance += rtlDist;

    waypoints.push({
      id: 'AUTO_RTL',
      index: waypoints.length + 1,
      lat: Number(homeLat.toFixed(7)),
      lng: Number(homeLon.toFixed(7)),
      altitude: validAlt,
      speed: validSpeed,
      action: 'RTL',
      name: 'Return To Launch (RTL)',
      distanceFromPreviousMeters: Math.round(rtlDist * 10) / 10
    });

    const searchDuration = Math.round(
      ((cumulativeDistance - rtlDist) / validSpeed) + (waypoints.length * 1.2) + (validAlt / 2.0)
    );
    const returnDuration = Math.round((rtlDist / (validSpeed * 1.2)) + (validAlt / 1.5) + 30);
    const totalDuration = searchDuration + returnDuration;

    const timeLimitSeconds = (timeLimitMinutes || 4) * 60;
    const isFeasible = timeLimitSeconds >= totalDuration && totalDuration <= 240;
    const feasibilityReason = isFeasible
      ? undefined
      : 'Estimated flight duration (' + Math.ceil(totalDuration) + 's) exceeds ' + timeLimitMinutes + 'm target (240s). Suggest increasing altitude or reducing boundary.';

    const mission: GroundStationMission = {
      id: 'MSN_AUTO_' + Date.now().toString(36).toUpperCase(),
      homePoint: {
        latitude: homeLat,
        longitude: homeLon,
        altitude: homePoint && homePoint.altitude ? homePoint.altitude : 0,
        isSet: homePoint ? homePoint.isSet : false
      },
      missionType: 'SEARCH',
      altitude: validAlt,
      speed: validSpeed,
      waypoints,
      totalDistance: Math.round(cumulativeDistance * 10) / 10,
      estimatedDuration: totalDuration,
      geometry: {
        type: isRectOrSquare ? 'polygon' : 'circle',
        circleCenter: center,
        circleRadiusMeters: validRadius,
        areaSquareMeters: Math.round(boundaryArea),
        coordinates: boundaryCoords
      },
      isUploaded: false,
      createdAt: Date.now()
    };

    this.currentMission = mission;
    this.invalidateVerification(null, false);

    return {
      mission,
      searchDuration,
      returnDuration,
      totalDuration,
      isFeasible,
      feasibilityReason
    };
  }

  /**
   * Generates mission for a POLYGON SURVEY / GRID COVERAGE.
   * Generates transect survey lanes (lawnmower pattern) clipped to the polygon boundary.
   */
  public generatePolygonGridMission(
    polygonCoords: LatLngPoint[],
    homePoint: HomePoint,
    altitude: number,
    speed: number,
    laneSpacingMeters: number = 8.0,
    autoReturnToHome: boolean = true
  ): GroundStationMission {
    const validAlt = Math.max(2, Math.min(120, altitude));
    const validSpeed = Math.max(1, Math.min(15, speed));
    const validSpacing = Math.max(3, Math.min(50, laneSpacingMeters));

    if (polygonCoords.length < 3) {
      throw new Error('Polygon survey requires at least 3 boundary vertices.');
    }

    // Determine bounding box
    let minLat = 90, maxLat = -90, minLng = 180, maxLng = -180;
    polygonCoords.forEach((p) => {
      minLat = Math.min(minLat, p.lat);
      maxLat = Math.max(maxLat, p.lat);
      minLng = Math.min(minLng, p.lng);
      maxLng = Math.max(maxLng, p.lng);
    });

    const latSpanMeters = calculateHaversineDistance(minLat, minLng, maxLat, minLng);
    const numLanes = Math.max(2, Math.min(40, Math.ceil(latSpanMeters / validSpacing)));

    const latStep = (maxLat - minLat) / (numLanes + 1);
    const surveyPoints: LatLngPoint[] = [];

    // Sample longitude resolution across bounding box
    const numSamples = 60;
    const lngStep = (maxLng - minLng) / numSamples;

    let sweepEast = true;
    for (let lane = 1; lane <= numLanes; lane++) {
      const laneLat = minLat + latStep * lane;
      const insidePointsInLane: LatLngPoint[] = [];

      for (let s = 0; s <= numSamples; s++) {
        const testLng = minLng + lngStep * s;
        const testPt: LatLngPoint = { lat: laneLat, lng: testLng };
        if (isPointInPolygon(testPt, polygonCoords)) {
          insidePointsInLane.push(testPt);
        }
      }

      if (insidePointsInLane.length >= 2) {
        const entry = insidePointsInLane[0];
        const exit = insidePointsInLane[insidePointsInLane.length - 1];

        if (sweepEast) {
          surveyPoints.push(entry);
          surveyPoints.push(exit);
        } else {
          surveyPoints.push(exit);
          surveyPoints.push(entry);
        }
        sweepEast = !sweepEast;
      }
    }

    // Fallback if shape is too thin: use vertices
    const rawRoutePoints = surveyPoints.length >= 2 ? surveyPoints : polygonCoords;
    // Cap at 145 waypoints to strictly guarantee <150 total items including takeoff and RTL (AUD-13)
    const routePoints = rawRoutePoints.length > 145 ? rawRoutePoints.slice(0, 145) : rawRoutePoints;

    const waypoints: GroundStationWaypoint[] = [];
    let cumulativeDistance = 0;
    let prevLat = homePoint.isSet ? homePoint.latitude : routePoints[0].lat;
    let prevLng = homePoint.isSet ? homePoint.longitude : routePoints[0].lng;

    routePoints.forEach((pt, idx) => {
      const legDist = calculateHaversineDistance(prevLat, prevLng, pt.lat, pt.lng);
      cumulativeDistance += legDist;
      waypoints.push({
        id: `SURVEY_WP_${idx + 1}`,
        index: idx + 1,
        lat: pt.lat,
        lng: pt.lng,
        altitude: validAlt,
        speed: validSpeed,
        action: 'SURVEY_PASS',
        name: idx === 0 ? 'Survey Entry' : idx === routePoints.length - 1 ? 'Survey Exit' : `Survey Waypoint ${idx + 1}`,
        distanceFromPreviousMeters: Math.round(legDist * 10) / 10,
      });
      prevLat = pt.lat;
      prevLng = pt.lng;
    });

    if (autoReturnToHome && homePoint.isSet) {
      const rtlDist = calculateHaversineDistance(prevLat, prevLng, homePoint.latitude, homePoint.longitude);
      cumulativeDistance += rtlDist;
      waypoints.push({
        id: `SURVEY_RTL`,
        index: waypoints.length + 1,
        lat: homePoint.latitude,
        lng: homePoint.longitude,
        altitude: validAlt,
        speed: validSpeed,
        action: 'RTL',
        name: 'Return To Home (RTL)',
        distanceFromPreviousMeters: Math.round(rtlDist * 10) / 10,
      });
    }

    const areaSquareMeters = calculatePolygonArea(polygonCoords);
    const estimatedDuration = Math.round(
      (cumulativeDistance / validSpeed) + (waypoints.length * 2.0) + (validAlt / 2.0)
    );

    const mission: GroundStationMission = {
      id: `MSN_SURVEY_${Date.now().toString(36).toUpperCase()}`,
      homePoint: {
        latitude: homePoint.latitude,
        longitude: homePoint.longitude,
        altitude: homePoint.altitude || 0,
        isSet: homePoint.isSet,
      },
      missionType: 'POLYGON_GRID',
      altitude: validAlt,
      speed: validSpeed,
      waypoints,
      totalDistance: Math.round(cumulativeDistance * 10) / 10,
      estimatedDuration,
      geometry: {
        type: 'polygon',
        coordinates: polygonCoords,
        areaSquareMeters,
      },
      isUploaded: false,
      createdAt: Date.now(),
    };

    this.currentMission = mission;
    this.invalidateVerification(null, false);
    return mission;
  }

  /**
   * Configures Pixhawk flight controller for autonomous boundary and search pattern:
   * Sets ArduPilot flight mode to GUIDED, updates cruising altitude and speed,
   * commits the boundary geofence coordinates without traditional waypoint missions.
   */
  public async configureFlightControllerSearchArea(
    boundaryCoords: LatLngPoint[],
    searchAltitude: number = 5,
    flightSpeed: number = 4.0
  ): Promise<{ success: boolean; message: string }> {
    try {
      // 1. Prepare flight controller in GUIDED mode
      await mavlinkService.setFlightMode('GUIDED');

      // 2. Set cruising optical altitude
      await mavlinkService.setTargetAltitude(searchAltitude);

      // 3. Commit search boundary to geofence service
      if (boundaryCoords && boundaryCoords.length >= 3) {
        geofenceService.setCustomPolygon(boundaryCoords);
        missionEngine.updateMissionConfig({
          searchAltitude,
          flightSpeedMs: flightSpeed,
          searchBoundary: {
            type: 'POLYGON',
            coordinates: boundaryCoords,
            areaSquareMeters: 6400,
            label: 'Confirmed Search Boundary'
          }
        });
      }

      // 4. Update missionEngine configuration
      missionEngine.setMissionDuration(240); // 4-minute window

      if (this.currentMission) {
        this.invalidateVerification(null, false);
      }

      audioService.playBeep(920, 100);
      return {
        success: true,
        message: `Search boundary geofence committed at ${searchAltitude}m. Click UPLOAD TO PIXHAWK for EEPROM verification.`
      };
    } catch (err: any) {
      return {
        success: false,
        message: `Flight Controller configuration failed: ${err?.message || 'Check Cloud Relay link'}`
      };
    }
  }

  /**
   * Builds a Step 1 POST /api/mission/upload payload from either a GroundStationMission
   * or an explicit Step 1 shape object.
   */
  public buildMissionUploadPayload(
    plan?: GroundStationMission | Task1UploadPayload | null
  ): Task1UploadPayload {
    if (plan && 'mission_type' in plan) {
      return plan;
    }

    const target = (plan as GroundStationMission | null) || this.currentMission;
    if (!target) {
      throw new Error('No mission defined to upload.');
    }

    const alt = Math.max(2, Math.min(25, Number(target.altitude || this.defaultAltitudeMeters || 7)));
    const speed = Math.max(0.5, Math.min(15, Number(target.speed || this.defaultSpeedMps || 2.0)));

    if (target.missionType === 'CIRCLE' && target.geometry?.circleCenter) {
      return buildCircleMissionPayload({
        center: target.geometry.circleCenter,
        radiusMeters: target.geometry.circleRadiusMeters || this.circleRadiusMeters || 15,
        altitudeMeters: alt,
        laps: target.geometry.laps || this.circleLaps || 1,
        speedMs: speed,
        direction: target.geometry.circleDirection || this.circleDirection || 'CW',
      });
    }

    if (target.missionType === 'RECTANGLE') {
      const corners =
        target.geometry?.coordinates && target.geometry.coordinates.length >= 2
          ? target.geometry.coordinates
          : target.waypoints.filter((w) => w.action !== 'RTL' && w.action !== 'LAND');
      return buildRectangleMissionPayload({
        corners,
        altitudeMeters: alt,
        speedMs: speed,
        closeLoop: true,
      });
    }

    const navWps = target.waypoints.filter((w) => w.action !== 'RTL' && w.action !== 'LAND');
    if (navWps.length === 0) {
      throw new Error('Mission has no navigable waypoints.');
    }
    return buildWaypointsMissionPayload({
      waypoints: navWps,
      altitudeMeters: alt,
      speedMs: speed,
    });
  }

  /**
   * Deterministic Cloud Upload & Mandatory Pixhawk EEPROM Read-Back Verification.
   */
  public async uploadGroundStationMission(
    plan?: GroundStationMission | Task1UploadPayload | null,
    onProgress?: (status: UploadStatusResponse) => void
  ): Promise<{
    ok: boolean;
    uploadId?: string;
    verifiedCount?: number;
    expectedCount?: number;
    error?: string;
  }> {
    let payload: Task1UploadPayload;
    try {
      payload = this.buildMissionUploadPayload(plan);
    } catch (err: any) {
      const msg = err?.message || 'Invalid mission geometry';
      this.verificationState = {
        ...this.verificationState,
        uiPhase: 'ERROR',
        uploadState: 'FAILED',
        verifiedUploadId: null,
        verifiedCount: 0,
        errorMessage: msg,
      };
      this.notifyVerification();
      return { ok: false, error: msg };
    }

    const startGeneration = this.editGeneration;
    this.invalidatedUploadIds.clear();
    if (this.currentMission) {
      this.currentMission.isUploaded = false;
      this.currentMission.verifiedUploadId = null;
      this.currentMission.verifiedCount = 0;
    }
    this.verificationState = {
      ...this.verificationState,
      uiPhase: 'UPLOADING',
      uploadState: 'QUEUED',
      verifiedUploadId: null,
      verifiedCount: 0,
      expectedCount: 0,
      errorMessage: null,
      uploadStatusDetail: 'QUEUED FOR PI 4...',
      executeCmdId: null,
      executeStatus: null,
      executeStageMessage: null,
      dirty: false,
    };
    this.notifyVerification();
    this.notify();

    try {
      const ack = await mavlinkService.uploadMission(payload);

      if (this.editGeneration !== startGeneration) {
        return { ok: false, error: 'Mission edited during upload; please re-upload updated plan.' };
      }

      this.verificationState = {
        ...this.verificationState,
        uiPhase: 'UPLOADING',
        uploadState: 'QUEUED',
        expectedCount: ack.expectedCount,
        uploadStatusDetail: `QUEUED (${ack.uploadId}, 0/${ack.expectedCount} WPs)`,
      };
      this.notifyVerification();

      const settled = await mavlinkService.pollUploadUntilSettled(ack.uploadId, {
        intervalMs: 500,
        timeoutMs: 40000,
        onProgress: (st) => {
          if (this.editGeneration !== startGeneration) return;
          const labelMap: Record<string, string> = {
            QUEUED: 'QUEUED',
            CLAIMED: 'CLAIMED BY PI',
            UPLOADING: `UPLOADING TO PIXHAWK (${st.verified_count}/${st.expected_count})`,
            VERIFIED: `VERIFIED EEPROM (${st.verified_count}/${st.expected_count})`,
            FAILED: st.error_message || 'UPLOAD FAILED',
          };
          this.verificationState = {
            ...this.verificationState,
            uploadState: st.status === 'VERIFIED' && st.verified ? 'VERIFIED' : st.status,
            expectedCount: st.expected_count,
            verifiedCount: st.verified_count,
            uploadStatusDetail: labelMap[st.status] || st.status,
          };
          this.notifyVerification();
          onProgress?.(st);
        },
      });

      if (this.editGeneration !== startGeneration) {
        return { ok: false, error: 'Mission modified while upload was in progress; please re-upload.' };
      }

      const isVerifiedMatch =
        settled.status === 'VERIFIED' &&
        settled.verified === true &&
        settled.expected_count > 0 &&
        settled.verified_count === settled.expected_count;

      if (!isVerifiedMatch) {
        const errMsg =
          settled.error_message ||
          `EEPROM read-back mismatch (${settled.verified_count}/${settled.expected_count} WPs)`;
        this.verificationState = {
          ...this.verificationState,
          uiPhase: 'ERROR',
          uploadState: 'FAILED',
          verifiedUploadId: null,
          verifiedCount: 0,
          expectedCount: settled.expected_count,
          errorMessage: errMsg,
          uploadStatusDetail: errMsg,
        };
        if (this.currentMission) {
          this.currentMission.isUploaded = false;
          this.currentMission.verifiedUploadId = null;
          this.currentMission.verifiedCount = 0;
        }
        this.notifyVerification();
        this.notify();
        return {
          ok: false,
          uploadId: settled.upload_id,
          verifiedCount: settled.verified_count,
          expectedCount: settled.expected_count,
          error: errMsg,
        };
      }

      this.verificationState = {
        ...this.verificationState,
        uiPhase: 'VERIFIED',
        uploadState: 'VERIFIED',
        verifiedUploadId: settled.upload_id,
        verifiedCount: settled.verified_count,
        expectedCount: settled.expected_count,
        errorMessage: null,
        uploadStatusDetail: `✓ EEPROM VERIFIED (${settled.verified_count}/${settled.expected_count} WPs)`,
        dirty: false,
      };
      if (this.currentMission) {
        this.currentMission.isUploaded = true;
        this.currentMission.verifiedUploadId = settled.upload_id;
        this.currentMission.expectedCount = settled.expected_count;
        this.currentMission.verifiedCount = settled.verified_count;
        missionEngine.updateSearchAltitude(this.currentMission.altitude);
        missionEngine.setMissionDuration(Math.max(120, this.currentMission.estimatedDuration + 60));
      }
      this.notifyVerification();
      this.notify();

      audioService.playBeep(880, 150);
      audioService.triggerHaptic('medium');
      return {
        ok: true,
        uploadId: settled.upload_id,
        verifiedCount: settled.verified_count,
        expectedCount: settled.expected_count,
      };
    } catch (err: any) {
      const msg = err?.message || 'Mission upload failed';
      if (this.editGeneration === startGeneration) {
        this.verificationState = {
          ...this.verificationState,
          uiPhase: 'ERROR',
          uploadState: 'FAILED',
          verifiedUploadId: null,
          verifiedCount: 0,
          errorMessage: msg,
          uploadStatusDetail: msg,
        };
        if (this.currentMission) {
          this.currentMission.isUploaded = false;
          this.currentMission.verifiedUploadId = null;
          this.currentMission.verifiedCount = 0;
        }
        this.notifyVerification();
        this.notify();
      }
      return { ok: false, error: msg };
    }
  }

  /**
   * Backward-compatible wrapper returning `{ success, message }` for UI cards.
   */
  public async uploadMissionToDrone(
    onProgress?: (stage: string, current: number, total: number) => void
  ): Promise<{ success: boolean; message: string; uploadId?: string }> {
    const res = await this.uploadGroundStationMission(this.currentMission, (st) => {
      onProgress?.(st.status, st.verified_count, st.expected_count);
    });
    if (res.ok) {
      return {
        success: true,
        uploadId: res.uploadId,
        message: `✓ EEPROM VERIFIED (${res.verifiedCount}/${res.expectedCount} WPs stored in Pixhawk)`,
      };
    }
    return {
      success: false,
      uploadId: res.uploadId,
      message: res.error || 'Mission upload failed',
    };
  }

  /**
   * Single Atomic Cloud Mission Execution (NEVER runs browser GUIDED loops or fallbacks).
   */
  public async executeVerifiedMission(
    uploadId: string | null | undefined,
    onStageUpdate?: (stage: { status: string; message: string; cmdId?: string }) => void
  ): Promise<{ ok: boolean; cmdId?: string; result?: Record<string, any> | null; error?: string }> {
    if (!uploadId || !uploadId.trim()) {
      const err = 'Cannot execute mission: no EEPROM-verified upload_id. Upload & verify mission first.';
      return { ok: false, error: err };
    }

    this.verificationState = {
      ...this.verificationState,
      uiPhase: 'EXECUTING',
      executeStatus: 'PENDING',
      executeStageMessage: 'PENDING -> Sending EXECUTE_MISSION to Cloud Relay...',
      errorMessage: null,
    };
    this.notifyVerification();
    onStageUpdate?.({ status: 'PENDING', message: 'PENDING -> Sending EXECUTE_MISSION...' });

    try {
      const execAck = await mavlinkService.executeMission(uploadId);
      this.verificationState = {
        ...this.verificationState,
        executeCmdId: execAck.cmdId,
        executeStatus: execAck.status,
        executeStageMessage: 'PENDING -> Awaiting Raspberry Pi 4 atomic executor...',
      };
      this.notifyVerification();

      const settled: CommandStatusResponse = await mavlinkService.pollCommandUntilSettled(
        execAck.cmdId,
        {
          intervalMs: 500,
          timeoutMs: 45000,
          onProgress: (cmdSt) => {
            const cloud = mavlinkService.getCloudState();
            let stageLabel = String(cmdSt.status);
            if (cmdSt.status === 'PENDING') {
              stageLabel = 'PENDING -> Queued for Raspberry Pi 4';
            } else if (cmdSt.status === 'CLAIMED') {
              if (cloud.mode === 'AUTO' && cloud.armed) {
                stageLabel = `AUTO WP #${cloud.missionProgress.currentWpSeq || 2}`;
              } else if (cloud.armed && cloud.altitude.relativeAlt >= 0.8) {
                stageLabel = `CLIMBING (${cloud.altitude.relativeAlt.toFixed(1)}m)`;
              } else if (cloud.armed) {
                stageLabel = 'ARMED -> Taking Off';
              } else if (cloud.mode === 'GUIDED') {
                stageLabel = 'GUIDED -> Arming & Takeoff on Pi 4';
              } else {
                stageLabel = 'CLAIMED -> Pi 4 starting atomic launch';
              }
            } else if (cmdSt.status === 'COMPLETED') {
              stageLabel = `AUTO WP #${cloud.missionProgress.currentWpSeq || 2} (Active)`;
            } else if (cmdSt.status === 'FAILED' || cmdSt.status === 'EXPIRED') {
              stageLabel = cmdSt.error_message || `Execution ${cmdSt.status}`;
            }

            this.verificationState = {
              ...this.verificationState,
              executeStatus: cmdSt.status,
              executeStageMessage: stageLabel,
            };
            this.notifyVerification();
            onStageUpdate?.({ status: cmdSt.status, message: stageLabel, cmdId: cmdSt.cmd_id });
          },
        }
      );

      if (settled.status === 'COMPLETED') {
        this.verificationState = {
          ...this.verificationState,
          uiPhase: 'IN_FLIGHT_AUTO',
          executeStatus: 'COMPLETED',
          executeStageMessage: 'IN_FLIGHT_AUTO (Pixhawk executing uploaded mission)',
          errorMessage: null,
        };
        this.notifyVerification();
        audioService.playBeep(988, 200);
        return {
          ok: true,
          cmdId: settled.cmd_id,
          result: settled.result,
        };
      }

      const exactErr =
        settled.error_message ||
        settled.result?.error ||
        `Pixhawk execution ${settled.status.toLowerCase()}`;

      this.verificationState = {
        ...this.verificationState,
        uiPhase: 'ERROR',
        executeStatus: settled.status,
        executeStageMessage: exactErr,
        errorMessage: exactErr,
      };
      this.notifyVerification();
      systemAlertService.pushAlert({
        title: 'MISSION EXECUTION FAILED',
        message: exactErr,
        severity: 'CRITICAL',
        source: 'PIXHAWK',
      });
      return {
        ok: false,
        cmdId: settled.cmd_id,
        result: settled.result,
        error: exactErr,
      };
    } catch (err: any) {
      const exactErr = err?.message || 'Mission execution request rejected by Cloud Relay';
      this.verificationState = {
        ...this.verificationState,
        uiPhase: 'ERROR',
        executeStatus: 'FAILED',
        executeStageMessage: exactErr,
        errorMessage: exactErr,
      };
      this.notifyVerification();
      systemAlertService.pushAlert({
        title: 'MISSION EXECUTION REJECTED',
        message: exactErr,
        severity: 'CRITICAL',
        source: 'COMMUNICATION',
      });
      return {
        ok: false,
        error: exactErr,
      };
    }
  }

  /**
   * Backward-compatible execute helper routing strictly through single atomic Cloud execute.
   */
  public async startGroundStationMission(
    _forceBypass: boolean = false
  ): Promise<{ success: boolean; message: string }> {
    const vState = this.verificationState;
    const uploadId = vState.verifiedUploadId || this.currentMission?.verifiedUploadId;
    if (vState.uploadState !== 'VERIFIED' || !uploadId) {
      return {
        success: false,
        message: 'Mission is not EEPROM verified. Click UPLOAD & VERIFY before executing.',
      };
    }

    const res = await this.executeVerifiedMission(uploadId);
    if (res.ok) {
      return {
        success: true,
        message: 'Atomic launch sequence completed — Pixhawk executing mission in AUTO mode ✓',
      };
    }
    return {
      success: false,
      message: res.error || 'Atomic mission execution failed',
    };
  }

  public stopGuidedSequencer(): void {
    // No browser-side GUIDED loop exists in Cloud-Only architecture.
  }
}

export const groundStationMissionService = new GroundStationMissionService();

export async function uploadGroundStationMission(
  plan?: GroundStationMission | Task1UploadPayload | null,
  onProgress?: (status: UploadStatusResponse) => void
) {
  return await groundStationMissionService.uploadGroundStationMission(plan, onProgress);
}

export async function executeVerifiedMission(
  uploadId: string | null | undefined,
  onStageUpdate?: (stage: { status: string; message: string; cmdId?: string }) => void
) {
  return await groundStationMissionService.executeVerifiedMission(uploadId, onStageUpdate);
}
