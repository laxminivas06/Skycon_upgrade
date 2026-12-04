import { DroneTelemetry, GPSLocation, HomePoint } from '../types/mission';
import {
  MAVLinkPacket,
  MAVLinkCommandAck,
  PixhawkConnectionState,
  PixhawkStatusMessage,
  DiagnosticsLogEntry,
} from '../types/mavlink';
import { fetchWithFallback } from './apiClient';
import { systemAlertService } from './systemAlertService';

type TelemetryListener = (telemetry: DroneTelemetry) => void;
type MAVLinkPacketListener = (packet: MAVLinkPacket) => void;
type ConnectionStateListener = (state: PixhawkConnectionState) => void;
type CloudStateListener = (state: CloudTelemetryState) => void;

export type FlightModeName =
  | 'STABILIZE'
  | 'LOITER'
  | 'RTL'
  | 'GUIDED'
  | 'AUTO'
  | 'LAND'
  | 'ALT_HOLD'
  | 'POSHOLD'
  | 'BRAKE'
  | 'CIRCLE'
  | 'ACRO';

export type UploadLifecycleStatus = 'QUEUED' | 'CLAIMED' | 'UPLOADING' | 'VERIFIED' | 'FAILED';
export type CloudCommandStatus = 'PENDING' | 'CLAIMED' | 'COMPLETED' | 'FAILED' | 'EXPIRED';

export interface StatusTextEntry {
  ts: number;
  severity: number;
  text: string;
}

export interface LatestUploadSummary {
  upload_id: string;
  cmd_id?: string;
  mission_type?: string;
  status: UploadLifecycleStatus | string;
  expected_count: number;
  verified_count: number;
  verified: boolean;
  error_message: string | null;
  updated_at?: number;
}

export interface CloudMissionUploadAck {
  uploadId: string;
  cmdId: string;
  expectedCount: number;
  takeoffAlt?: number;
  firstWpSeq?: number;
  missionType?: string;
  status: UploadLifecycleStatus | string;
}

export interface UploadStatusResponse {
  upload_id: string;
  cmd_id?: string;
  mission_type?: string;
  status: UploadLifecycleStatus;
  expected_count: number;
  verified_count: number;
  verified: boolean;
  error_message: string | null;
  updated_at: number;
}

export interface CloudExecuteAck {
  cmdId: string;
  uploadId: string;
  status: CloudCommandStatus | string;
  takeoffAlt?: number;
  firstWpSeq?: number;
}

export interface CommandStatusResponse {
  cmd_id: string;
  cmd_type: string;
  priority: number;
  status: CloudCommandStatus;
  result: Record<string, any> | null;
  error_message: string | null;
  created_at?: number;
  claimed_at?: number | null;
  completed_at?: number | null;
}

export interface CloudTelemetryState {
  linkAlive: boolean;
  telemetryAgeSec: number;
  connected: boolean;
  mode: string;
  armed: boolean;
  gps: {
    fixType: number;
    satellites: number;
    hdop: number;
    lat: number;
    lon: number;
  };
  altitude: {
    relativeAlt: number;
    amslAlt: number;
    climbRate: number;
  };
  attitude: {
    roll: number;
    pitch: number;
    yaw: number;
  };
  battery: {
    voltage: number;
    current: number;
    remaining: number;
  };
  missionProgress: {
    currentWpSeq: number;
    lastReachedWpSeq: number;
  };
  latestUpload: LatestUploadSummary | null;
  statustextLog: StatusTextEntry[];
}

export interface MavlinkMissionItem {
  seq?: number;
  lat: number;
  lon: number;
  alt: number;
  command?: number;
  frame?: number;
  param1?: number;
  param2?: number;
  param3?: number;
  param4?: number;
  current?: number;
  autocontinue?: number;
  mission_type?: number;
}

export class CloudApiError extends Error {
  public readonly status: number;
  public readonly body: any;

  constructor(message: string, status: number, body?: any) {
    super(message);
    this.name = 'CloudApiError';
    this.status = status;
    this.body = body;
  }
}

export const ARDUPILOT_MODES: Record<number, string> = {
  0: 'STABILIZE',
  1: 'ACRO',
  2: 'ALT_HOLD',
  3: 'AUTO',
  4: 'GUIDED',
  5: 'LOITER',
  6: 'RTL',
  7: 'CIRCLE',
  8: 'POSITION',
  9: 'LAND',
  10: 'OF_LOITER',
  11: 'DRIFT',
  13: 'SPORT',
  14: 'FLIP',
  15: 'AUTOTUNE',
  16: 'POSHOLD',
  17: 'BRAKE',
  18: 'THROW',
  19: 'AVOID_ADSB',
  20: 'GUIDED_NOGPS',
  21: 'SMART_RTL',
  22: 'FLOWHOLD',
  23: 'FOLLOW',
  24: 'ZIGZAG',
  25: 'SYSTEMID',
  26: 'AUTOROTATE',
  27: 'AUTO_RTL',
};

export const ARDUPILOT_MODE_NUMBERS: Record<string, number> = {
  STABILIZE: 0,
  ACRO: 1,
  ALT_HOLD: 2,
  AUTO: 3,
  GUIDED: 4,
  LOITER: 5,
  RTL: 6,
  CIRCLE: 7,
  POSITION: 8,
  LAND: 9,
  OF_LOITER: 10,
  DRIFT: 11,
  SPORT: 13,
  FLIP: 14,
  AUTOTUNE: 15,
  POSHOLD: 16,
  BRAKE: 17,
  THROW: 18,
  AVOID_ADSB: 19,
  GUIDED_NOGPS: 20,
  SMART_RTL: 21,
  FLOWHOLD: 22,
  FOLLOW: 23,
  ZIGZAG: 24,
  SYSTEMID: 25,
  AUTOROTATE: 26,
  AUTO_RTL: 27,
};

export const PX4_MAIN_MODES: Record<number, string> = {
  1: 'MANUAL',
  2: 'ALTITUDE',
  3: 'POSITION',
  4: 'AUTO',
  5: 'ACRO',
  6: 'OFFBOARD',
  7: 'STABILIZED',
  8: 'RATTITUDE',
};

export const PX4_AUTO_SUB_MODES: Record<number, string> = {
  1: 'READY',
  2: 'TAKEOFF',
  3: 'HOLD',
  4: 'MISSION',
  5: 'RTL',
  6: 'LAND',
  7: 'RTGS',
  8: 'FOLLOW',
  9: 'PRECLAND',
};

export function decodePx4FlightMode(mainMode: number, subMode: number): string {
  if (mainMode === 4) {
    if (subMode === 3) return 'LOITER';
    if (subMode === 4) return 'AUTO';
    if (subMode === 5) return 'RTL';
    if (subMode === 6) return 'LAND';
    return `AUTO_${PX4_AUTO_SUB_MODES[subMode] || subMode}`;
  }
  if (mainMode === 2) return 'ALT_HOLD';
  if (mainMode === 3) return 'POSHOLD';
  if (mainMode === 6) return 'GUIDED';
  if (mainMode === 7) return 'STABILIZE';
  return PX4_MAIN_MODES[mainMode] || `PX4_${mainMode}`;
}

export function encodePx4FlightMode(modeName: string): { mainMode: number; subMode: number } {
  const m = (modeName || '').toUpperCase();
  if (m === 'MANUAL') return { mainMode: 1, subMode: 0 };
  if (m === 'ALT_HOLD' || m === 'ALTITUDE') return { mainMode: 2, subMode: 0 };
  if (m === 'POSHOLD' || m === 'POSITION') return { mainMode: 3, subMode: 0 };
  if (m === 'LOITER') return { mainMode: 4, subMode: 3 };
  if (m === 'AUTO') return { mainMode: 4, subMode: 4 };
  if (m === 'RTL') return { mainMode: 4, subMode: 5 };
  if (m === 'LAND') return { mainMode: 4, subMode: 6 };
  if (m === 'GUIDED') return { mainMode: 6, subMode: 0 };
  if (m === 'ACRO') return { mainMode: 5, subMode: 0 };
  if (m === 'STABILIZE' || m === 'STABILIZED') return { mainMode: 7, subMode: 0 };
  return { mainMode: 1, subMode: 0 };
}

const SEVERITY_NAMES: Array<PixhawkStatusMessage['severity']> = [
  'EMERGENCY',
  'ALERT',
  'CRITICAL',
  'ERROR',
  'WARNING',
  'NOTICE',
  'INFO',
  'DEBUG',
];

function mapGpsFixType(rawFix: number): GPSLocation['fixType'] {
  if (rawFix >= 6) return 'RTK_FIXED';
  if (rawFix === 5) return 'RTK_FLOAT';
  if (rawFix === 4) return 'DGPS';
  if (rawFix === 3) return '3D_FIX';
  if (rawFix === 2) return '2D_FIX';
  if (rawFix === 1) return 'NO_FIX';
  return 'NO_GPS';
}

function sleep(ms: number, signal?: AbortSignal): Promise<void> {
  return new Promise((resolve, reject) => {
    if (signal?.aborted) {
      reject(new Error('Operation aborted'));
      return;
    }
    const timer = setTimeout(() => {
      if (signal && onAbort) signal.removeEventListener('abort', onAbort);
      resolve();
    }, ms);
    const onAbort = signal
      ? () => {
          clearTimeout(timer);
          reject(new Error('Operation aborted'));
        }
      : null;
    if (signal && onAbort) {
      signal.addEventListener('abort', onAbort, { once: true });
    }
  });
}

function createInitialCloudState(): CloudTelemetryState {
  return {
    linkAlive: false,
    telemetryAgeSec: 999,
    connected: false,
    mode: 'DISCONNECTED',
    armed: false,
    gps: {
      fixType: 0,
      satellites: 0,
      hdop: 99.9,
      lat: 0,
      lon: 0,
    },
    altitude: {
      relativeAlt: 0,
      amslAlt: 0,
      climbRate: 0,
    },
    attitude: {
      roll: 0,
      pitch: 0,
      yaw: 0,
    },
    battery: {
      voltage: 0,
      current: 0,
      remaining: 0,
    },
    missionProgress: {
      currentWpSeq: 0,
      lastReachedWpSeq: 0,
    },
    latestUpload: null,
    statustextLog: [],
  };
}

function createInitialTelemetry(): DroneTelemetry {
  return {
    latitude: 0,
    longitude: 0,
    altitude: 0,
    relativeAltitude: 0,
    altitudeMsl: 0,
    targetAltitude: 10,
    groundSpeed: 0,
    airSpeed: 0,
    verticalSpeed: 0,
    heading: 0,
    magHeading: 0,
    magFieldStrength: 480,
    isCompassHealthy: true,
    isCompassCalibrated: true,
    rcOverrideEnabled: false,
    pitch: 0,
    roll: 0,
    satellitesVisible: 0,
    batteryPercent: 0,
    batteryVoltage: 0,
    batteryCurrent: 0,
    batteryCellCount: 3,
    gps: {
      latitude: 0,
      longitude: 0,
      altitude: 0,
      satellites: 0,
      hdop: 99.9,
      fixType: 'NO_GPS',
      isLocked: false,
    },
    flightMode: 'DISARMED',
    isArmed: false,
    ekfHealthy: false,
    distanceToHome: 0,
    distanceFromHomeMeters: 0,
    searchProgress: 0,
    pixhawkConnected: false,
    runnerConnected: false,
    cameraReady: true,
    timestamp: Date.now(),
  };
}

function createInitialConnectionState(): PixhawkConnectionState {
  return {
    connectionType: 'CLOUD_RELAY',
    phase: 'DISCONNECTED',
    phaseMessage: 'Cloud Relay Standby — polling /api/telemetry at 4 Hz',
    isConnected: false,
    isUsbConnected: false,
    portOrAddress: 'HTTPS Cloud Relay (/api)',
    baudRate: 57600,
    bytesReceived: 0,
    bytesSent: 0,
    lastHeartbeat: 0,
    heartbeatHz: 0,
    packetLossPercent: 0,
    firmwareVersion: 'ArduCopter (Cloud Relay)',
    autopilotType: 'MAV_AUTOPILOT_ARDUPILOT',
    mavlinkVersion: 'MAVLink 2.0 (PyMAVLink via Pi4)',
    isReceivingTelemetry: false,
    ekfHealthy: false,
    preArmChecksPassed: false,
    statusHistory: [],
    vehicleState: 'DISARMED',
    controlMode: 'RC',
    rcSignalDetected: false,
    rcOverrideEnabled: false,
    rcRssi: 0,
    compassHealthy: true,
    compassCalibrated: true,
    magFieldStrength: 480,
    commandAckHistory: [],
    diagnosticsLogs: [],
    isRealHardware: false,
    diagnostics: {
      totalPacketsReceived: 0,
      heartbeatsCount: 0,
      driverType: 'UDP',
    },
  };
}

/**
 * Pure HTTPS Cloud REST MAVLink Service.
 * Zero USB, WebSerial, WebSocket, or browser-side MAVLink binary builders.
 */
class MavlinkService {
  private telemetryListeners: Set<TelemetryListener> = new Set();
  private connectionListeners: Set<ConnectionStateListener> = new Set();
  private packetListeners: Set<MAVLinkPacketListener> = new Set();
  private cloudListeners: Set<CloudStateListener> = new Set();

  private cloudState: CloudTelemetryState = createInitialCloudState();
  private telemetry: DroneTelemetry = createInitialTelemetry();
  private connectionState: PixhawkConnectionState = createInitialConnectionState();

  private homePoint: HomePoint = {
    latitude: 0,
    longitude: 0,
    altitude: 0,
    timestamp: 0,
    isSet: false,
  };
  private homePointManualLock: boolean = false;
  private groundAltitudeOffsetM: number = 0;

  // Non-overlapping 4 Hz telemetry poller state
  private telemetryPollIntervalMs: number = 250;
  private telemetryTimeoutMs: number = 3000;
  private isPollingTelemetry: boolean = false;
  private telemetryTimer: ReturnType<typeof setTimeout> | null = null;
  private pollGeneration: number = 0;
  private inFlightPoll: Promise<CloudTelemetryState> | null = null;
  private seenStatusKeys: Set<string> = new Set();

  constructor() {
    this.logDiagnostic('SYSTEM', 'Cloud Relay MAVLink Client initialized (HTTPS REST JSON only).', 'info');
    if (typeof window !== 'undefined' && typeof fetch === 'function') {
      this.startTelemetryPolling();
    }
  }

  // ---------------------------------------------------------------------------
  // HTTP JSON HELPERS (STRICT ERROR PROPAGATION)
  // ---------------------------------------------------------------------------

  private async requestJson<T = any>(
    endpoint: string,
    options: RequestInit = {},
    timeoutMs: number = 10000
  ): Promise<T> {
    const controller = new AbortController();
    let timedOut = false;
    const timeoutId = setTimeout(() => {
      timedOut = true;
      controller.abort();
    }, timeoutMs);

    const externalSignal = options.signal;
    const onExternalAbort = externalSignal ? () => controller.abort() : null;
    if (externalSignal && onExternalAbort) {
      if (externalSignal.aborted) {
        clearTimeout(timeoutId);
        throw new Error('Request aborted');
      }
      externalSignal.addEventListener('abort', onExternalAbort, { once: true });
    }

    try {
      const headers = new Headers(options.headers || {});
      if (options.body && !headers.has('Content-Type')) {
        headers.set('Content-Type', 'application/json');
      }
      if (!headers.has('Accept')) {
        headers.set('Accept', 'application/json');
      }

      const res = await fetchWithFallback(endpoint, {
        ...options,
        headers,
        signal: controller.signal,
      });

      const rawText = await res.text().catch(() => '');
      let parsed: any = null;
      if (rawText) {
        try {
          parsed = JSON.parse(rawText);
        } catch {
          parsed = null;
        }
      }

      if (!res.ok) {
        const msg =
          (parsed && (parsed.error_message || parsed.error || parsed.message)) ||
          (rawText && !rawText.trim().startsWith('<') ? rawText.trim() : '') ||
          `HTTP ${res.status} ${res.statusText || 'Error'}`.trim();
        throw new CloudApiError(msg, res.status, parsed);
      }

      return (parsed ?? {}) as T;
    } catch (err: any) {
      if (err instanceof CloudApiError) {
        throw err;
      }
      if (timedOut || err?.name === 'AbortError') {
        throw new Error(`Request timeout (${timeoutMs}ms) on ${endpoint}`);
      }
      throw new Error(err?.message || `Network failure calling ${endpoint}`);
    } finally {
      clearTimeout(timeoutId);
      if (externalSignal && onExternalAbort) {
        externalSignal.removeEventListener('abort', onExternalAbort);
      }
    }
  }

  // ---------------------------------------------------------------------------
  // 4 HZ NON-OVERLAPPING CLOUD TELEMETRY POLLER
  // ---------------------------------------------------------------------------

  public startTelemetryPolling(intervalMs: number = 250): void {
    this.telemetryPollIntervalMs = Math.max(100, intervalMs);
    if (this.isPollingTelemetry) return;

    this.isPollingTelemetry = true;
    const myGen = ++this.pollGeneration;

    const loop = async () => {
      if (!this.isPollingTelemetry || this.pollGeneration !== myGen) return;
      try {
        await this.pollTelemetryOnce();
      } finally {
        if (this.isPollingTelemetry && this.pollGeneration === myGen) {
          this.telemetryTimer = setTimeout(loop, this.telemetryPollIntervalMs);
        }
      }
    };

    void loop();
  }

  public stopTelemetryPolling(): void {
    this.isPollingTelemetry = false;
    this.pollGeneration++;
    if (this.telemetryTimer !== null) {
      clearTimeout(this.telemetryTimer);
      this.telemetryTimer = null;
    }
  }

  public async pollTelemetryOnce(): Promise<CloudTelemetryState> {
    if (this.inFlightPoll) {
      return this.inFlightPoll;
    }

    const run = async (): Promise<CloudTelemetryState> => {
      try {
        const snapshot = await this.requestJson<any>(
          '/api/telemetry',
          { method: 'GET', headers: { 'Cache-Control': 'no-cache' } },
          this.telemetryTimeoutMs
        );
        this.applyTelemetrySnapshot(snapshot);
      } catch (err: any) {
        this.handleTelemetryPollFailure(err?.message || 'Cloud telemetry unreachable');
      } finally {
        this.inFlightPoll = null;
      }
      return this.getCloudState();
    };

    this.inFlightPoll = run();
    return this.inFlightPoll;
  }

  private handleTelemetryPollFailure(reason: string): void {
    const hadHeartbeat = this.connectionState.lastHeartbeat > 0;
    this.cloudState = {
      ...this.cloudState,
      linkAlive: false,
      connected: false,
      telemetryAgeSec: 999,
    };
    this.telemetry = {
      ...this.telemetry,
      pixhawkConnected: false,
      timestamp: Date.now(),
    };
    this.connectionState = {
      ...this.connectionState,
      connectionType: 'CLOUD_RELAY',
      isConnected: false,
      isUsbConnected: false,
      isReceivingTelemetry: false,
      isRealHardware: false,
      heartbeatHz: 0,
      phase: hadHeartbeat ? 'CONNECTION_LOST' : 'DISCONNECTED',
      phaseMessage: reason,
      errorMessage: reason,
    };
    this.notifyAll();
  }

  private applyTelemetrySnapshot(raw: any): void {
    const inner =
      (raw?.telemetry && typeof raw.telemetry === 'object' ? raw.telemetry : null) ||
      (raw?.data && typeof raw.data === 'object' ? raw.data : null) ||
      raw ||
      {};

    const rawAge = raw?.telemetry_age_sec ?? inner?.telemetry_age_sec;
    const telemetryAgeSec =
      typeof rawAge === 'number' && Number.isFinite(rawAge)
        ? rawAge
        : typeof rawAge === 'string' && rawAge !== '' && Number.isFinite(Number(rawAge))
          ? Number(rawAge)
          : 999;

    const rawLinkAlive = Boolean(raw?.link_alive ?? inner?.link_alive ?? inner?.connected);
    const linkAlive = rawLinkAlive && telemetryAgeSec <= 5.0;
    const connected = linkAlive;

    const mode = String(
      inner.flight_mode || inner.mode || (linkAlive ? 'STABILIZE' : 'DISCONNECTED')
    ).toUpperCase();
    const armed = Boolean(inner.armed ?? inner.is_armed ?? false);

    const fixType = Number(inner.gps_fix_type ?? inner.fix_type ?? 0) || 0;
    const satellites = Number(inner.satellites ?? inner.satellites_visible ?? 0) || 0;
    const rawHdop = Number(inner.hdop ?? 99.9);
    const hdop = Number.isFinite(rawHdop) ? rawHdop : 99.9;
    const lat = Number(inner.lat ?? 0) || 0;
    const lon = Number(inner.lon ?? 0) || 0;

    const rawRelativeAlt = Number(
      inner.relative_alt ?? inner.altitude_m ?? inner.relative_altitude_m ?? 0
    ) || 0;
    const relativeAlt = rawRelativeAlt - this.groundAltitudeOffsetM;
    const amslAlt = Number(inner.alt_amsl ?? inner.alt_msl ?? inner.alt ?? rawRelativeAlt) || 0;
    const climbRate = Number(inner.climb_rate ?? inner.climb ?? 0) || 0;

    const roll = Number(inner.roll ?? 0) || 0;
    const pitch = Number(inner.pitch ?? 0) || 0;
    const yaw = Number(inner.yaw ?? inner.heading ?? 0) || 0;
    const heading = Number(inner.heading ?? yaw ?? 0) || 0;
    const groundSpeed = Number(inner.ground_speed ?? inner.groundspeed ?? 0) || 0;
    const airSpeed = Number(inner.airspeed ?? 0) || 0;

    const rawVolt = Number(inner.voltage_battery ?? 0) || 0;
    const voltage = rawVolt > 100 ? Math.round((rawVolt / 1000) * 100) / 100 : rawVolt;
    const current = Number(inner.current_battery ?? 0) || 0;
    const rawRem = inner.battery_remaining;
    const remaining =
      typeof rawRem === 'number' && Number.isFinite(rawRem) && rawRem >= 0
        ? rawRem
        : voltage > 0
          ? this.calculateLiPoPercentage(voltage)
          : 0;

    const currentWpSeq = Number(inner.current_wp_seq ?? inner.current_mission_seq ?? 0) || 0;
    const lastReachedWpSeq = Number(inner.last_reached_wp_seq ?? 0) || 0;

    // Normalize latest_upload
    const rawUpload = raw?.latest_upload ?? inner?.latest_upload ?? null;
    let latestUpload: LatestUploadSummary | null = null;
    if (rawUpload && typeof rawUpload === 'object' && rawUpload.upload_id) {
      const exp = Number(rawUpload.expected_count ?? 0) || 0;
      const ver = Number(rawUpload.verified_count ?? 0) || 0;
      const upStatus = String(rawUpload.status || 'QUEUED').toUpperCase();
      latestUpload = {
        upload_id: String(rawUpload.upload_id),
        cmd_id: rawUpload.cmd_id ? String(rawUpload.cmd_id) : undefined,
        mission_type: rawUpload.mission_type ? String(rawUpload.mission_type) : undefined,
        status: upStatus,
        expected_count: exp,
        verified_count: ver,
        verified: Boolean(rawUpload.verified === true && upStatus === 'VERIFIED' && ver === exp && exp > 0),
        error_message: rawUpload.error_message ?? rawUpload.error ?? null,
        updated_at: typeof rawUpload.updated_at === 'number' ? rawUpload.updated_at : undefined,
      };
    }

    // Deduplicate STATUSTEXT entries by `ts + text`
    const incomingStatusList: any[] = Array.isArray(inner.statustext_log)
      ? inner.statustext_log
      : Array.isArray(raw?.statustext_log)
        ? raw.statustext_log
        : [];

    const mergedLog: StatusTextEntry[] = [...this.cloudState.statustextLog];
    const newEntries: StatusTextEntry[] = [];

    for (const rawItem of incomingStatusList) {
      if (!rawItem || typeof rawItem.text !== 'string') continue;
      const text = rawItem.text.trim();
      if (!text) continue;
      const ts = typeof rawItem.ts === 'number' && Number.isFinite(rawItem.ts) ? rawItem.ts : Date.now() / 1000;
      const severity =
        typeof rawItem.severity === 'number' && Number.isFinite(rawItem.severity) ? rawItem.severity : 6;
      const key = `${ts}::${text}`;
      if (!this.seenStatusKeys.has(key)) {
        this.seenStatusKeys.add(key);
        const entry: StatusTextEntry = { ts, severity, text };
        mergedLog.push(entry);
        newEntries.push(entry);
      }
    }

    if (mergedLog.length > 100) {
      mergedLog.splice(0, mergedLog.length - 100);
    }

    this.cloudState = {
      linkAlive,
      telemetryAgeSec,
      connected,
      mode,
      armed,
      gps: {
        fixType,
        satellites,
        hdop,
        lat,
        lon,
      },
      altitude: {
        relativeAlt,
        amslAlt,
        climbRate,
      },
      attitude: {
        roll,
        pitch,
        yaw,
      },
      battery: {
        voltage,
        current,
        remaining,
      },
      missionProgress: {
        currentWpSeq,
        lastReachedWpSeq,
      },
      latestUpload,
      statustextLog: mergedLog,
    };

    const gpsValidCoords = Math.abs(lat) > 0.001 && Math.abs(lon) > 0.001;
    const isGpsLocked = fixType >= 3 && gpsValidCoords;

    // Auto-sync Home Point when companion telemetry reports valid GPS or explicit home
    const homeLat = Number(inner.home_lat ?? 0) || 0;
    const homeLon = Number(inner.home_lon ?? 0) || 0;
    if (!this.homePointManualLock) {
      if (Math.abs(homeLat) > 0.001 && Math.abs(homeLon) > 0.001) {
        this.homePoint = {
          latitude: homeLat,
          longitude: homeLon,
          altitude: Number(inner.home_alt ?? amslAlt ?? 0) || 0,
          timestamp: Date.now(),
          isSet: true,
        };
      } else if (!this.homePoint.isSet && isGpsLocked) {
        this.homePoint = {
          latitude: lat,
          longitude: lon,
          altitude: amslAlt,
          timestamp: Date.now(),
          isSet: true,
        };
      }
    }

    const nowMs = Date.now();
    this.telemetry = {
      ...this.telemetry,
      latitude: lat,
      longitude: lon,
      altitude: relativeAlt,
      relativeAltitude: relativeAlt,
      altitudeMsl: amslAlt,
      groundSpeed,
      airSpeed,
      verticalSpeed: climbRate,
      heading,
      roll,
      pitch,
      satellitesVisible: satellites,
      batteryPercent: remaining >= 0 ? remaining : 0,
      batteryVoltage: voltage,
      batteryCurrent: current,
      flightMode: linkAlive ? mode : 'DISCONNECTED',
      isArmed: armed,
      ekfHealthy: Boolean(inner.ekf_healthy ?? isGpsLocked),
      rcConnected: Boolean(inner.rc_connected),
      rcFailsafe: Boolean(inner.rc_failsafe),
      rcSignalDetected: Boolean(inner.rc_connected),
      rcOverrideEnabled: Boolean(inner.rc_override_active),
      rcRssi: Number(inner.rc_rssi ?? 0) || 0,
      pixhawkConnected: linkAlive,
      gps: {
        latitude: lat,
        longitude: lon,
        altitude: amslAlt,
        satellites,
        hdop,
        fixType: mapGpsFixType(fixType),
        isLocked: isGpsLocked,
        lastUpdated: gpsValidCoords ? nowMs : this.telemetry.gps.lastUpdated,
      },
      timestamp: nowMs,
    };

    // Update PixhawkConnectionState & statusHistory from merged STATUSTEXT
    const statusHistory: PixhawkStatusMessage[] = mergedLog
      .slice()
      .reverse()
      .map((entry, idx) => ({
        id: `ST_${Math.round(entry.ts * 1000)}_${idx}`,
        timestamp: entry.ts > 1e12 ? entry.ts : entry.ts * 1000,
        severity: SEVERITY_NAMES[Math.min(7, Math.max(0, entry.severity))] || 'INFO',
        severityLevel: entry.severity,
        text: entry.text,
      }));

    const latestWarn = mergedLog
      .slice()
      .reverse()
      .find((e) => e.severity <= 4 || /prearm|arm:/i.test(e.text));

    const prevHeartbeat = this.connectionState.lastHeartbeat;
    this.connectionState = {
      ...this.connectionState,
      connectionType: 'CLOUD_RELAY',
      phase: linkAlive ? 'TELEMETRY_ACTIVE' : prevHeartbeat > 0 ? 'CONNECTION_LOST' : 'DISCONNECTED',
      phaseMessage: linkAlive
        ? `Cloud Relay Active (${telemetryAgeSec.toFixed(1)}s age)`
        : telemetryAgeSec < 999
          ? `Cloud Relay Stale (${telemetryAgeSec.toFixed(1)}s > 5.0s)`
          : 'Awaiting Raspberry Pi 4 Cloud Telemetry',
      isConnected: linkAlive,
      isUsbConnected: false,
      isReceivingTelemetry: linkAlive,
      isRealHardware: linkAlive,
      lastHeartbeat: linkAlive ? nowMs - Math.min(4900, Math.max(0, telemetryAgeSec * 1000)) : prevHeartbeat,
      heartbeatHz: linkAlive ? 4 : 0,
      ekfHealthy: Boolean(inner.ekf_healthy ?? isGpsLocked),
      preArmChecksPassed: !latestWarn,
      preArmFailReason: latestWarn?.text || this.connectionState.preArmFailReason,
      latestStatusMessage: statusHistory[0],
      statusHistory,
      vehicleState: armed ? 'ARMED' : 'DISARMED',
      rcSignalDetected: Boolean(inner.rc_connected),
      rcOverrideEnabled: Boolean(inner.rc_override_active),
      rcRssi: Number(inner.rc_rssi ?? 0) || 0,
      errorMessage: linkAlive ? undefined : 'Cloud telemetry link offline or stale',
    };

    // Surface brand-new critical STATUSTEXT entries into diagnostic & alert logs
    for (const entry of newEntries) {
      const level: DiagnosticsLogEntry['level'] =
        entry.severity <= 3 ? 'error' : entry.severity === 4 ? 'warn' : 'info';
      this.logDiagnostic('MAVLINK', `[STATUSTEXT S${entry.severity}] ${entry.text}`, level);
      if (entry.severity <= 4) {
        systemAlertService.pushAlert({
          title: entry.severity <= 3 ? 'PIXHAWK CRITICAL MESSAGE' : 'PIXHAWK WARNING',
          message: entry.text,
          severity: entry.severity <= 3 ? 'CRITICAL' : 'WARNING',
          source: 'PIXHAWK',
        });
      }
    }

    this.notifyAll();
  }

  public ingestCompanionTelemetry(telem: any): void {
    this.applyTelemetrySnapshot(telem);
  }

  // ---------------------------------------------------------------------------
  // STRICT CLOUD RELAY MISSION & COMMAND REST METHODS
  // ---------------------------------------------------------------------------

  public async uploadMission(payload: Record<string, any>): Promise<CloudMissionUploadAck> {
    const res = await this.requestJson<any>('/api/mission/upload', {
      method: 'POST',
      body: JSON.stringify(payload),
    });
    const inner = res?.data && typeof res.data === 'object' ? { ...res.data, ...res } : res;
    if (!inner?.upload_id) {
      throw new Error(inner?.error || 'Server did not return upload_id for mission upload');
    }
    this.logDiagnostic(
      'MAVLINK',
      `Mission queued (${inner.upload_id}, expected ${inner.expected_count} WPs)`,
      'info'
    );
    return {
      uploadId: String(inner.upload_id),
      cmdId: String(inner.cmd_id || ''),
      expectedCount: Number(inner.expected_count ?? inner.waypointCount ?? 0),
      takeoffAlt: typeof inner.takeoff_alt === 'number' ? inner.takeoff_alt : undefined,
      firstWpSeq: typeof inner.first_wp_seq === 'number' ? inner.first_wp_seq : undefined,
      missionType: inner.mission_type ? String(inner.mission_type) : undefined,
      status: String(inner.status || 'QUEUED').toUpperCase(),
    };
  }

  public async getUploadStatus(uploadId: string): Promise<UploadStatusResponse> {
    if (!uploadId) {
      throw new Error('getUploadStatus requires a valid uploadId');
    }
    const res = await this.requestJson<any>(
      `/api/mission/upload-status/${encodeURIComponent(uploadId)}`,
      { method: 'GET', headers: { 'Cache-Control': 'no-cache' } }
    );
    const inner = res?.data && typeof res.data === 'object' ? { ...res.data, ...res } : res;
    const status = String(inner.status || 'FAILED').toUpperCase() as UploadLifecycleStatus;
    const expectedCount = Number(inner.expected_count ?? inner.waypointCount ?? 0) || 0;
    const verifiedCount = Number(inner.verified_count ?? 0) || 0;
    const rawVerified = Boolean(inner.verified);
    return {
      upload_id: String(inner.upload_id || uploadId),
      cmd_id: inner.cmd_id ? String(inner.cmd_id) : undefined,
      mission_type: inner.mission_type ? String(inner.mission_type) : undefined,
      status,
      expected_count: expectedCount,
      verified_count: verifiedCount,
      verified: rawVerified,
      error_message: inner.error_message ?? inner.error ?? null,
      updated_at: typeof inner.updated_at === 'number' ? inner.updated_at : Date.now() / 1000,
    };
  }

  public async pollUploadUntilSettled(
    uploadId: string,
    options: {
      intervalMs?: number;
      timeoutMs?: number;
      onProgress?: (status: UploadStatusResponse) => void;
      signal?: AbortSignal;
    } = {}
  ): Promise<UploadStatusResponse> {
    const intervalMs = options.intervalMs ?? 500;
    const timeoutMs = options.timeoutMs ?? 40000;
    const deadline = Date.now() + timeoutMs;

    while (true) {
      if (options.signal?.aborted) {
        throw new Error('Mission upload status polling aborted');
      }

      const st = await this.getUploadStatus(uploadId);

      if (st.status === 'VERIFIED') {
        const countMatches =
          st.verified === true &&
          st.expected_count > 0 &&
          st.verified_count === st.expected_count;

        if (!countMatches) {
          const mismatchMsg =
            st.error_message ||
            `EEPROM verification mismatch: expected ${st.expected_count} WPs, verified ${st.verified_count}`;
          const failed: UploadStatusResponse = {
            ...st,
            status: 'FAILED',
            verified: false,
            error_message: mismatchMsg,
          };
          options.onProgress?.(failed);
          return failed;
        }
        options.onProgress?.(st);
        return st;
      }

      if (st.status === 'FAILED') {
        const failed: UploadStatusResponse = {
          ...st,
          verified: false,
          error_message: st.error_message || 'Pixhawk mission upload failed',
        };
        options.onProgress?.(failed);
        return failed;
      }

      options.onProgress?.(st);

      if (Date.now() >= deadline) {
        throw new Error(`Mission upload verification timed out after ${Math.round(timeoutMs / 1000)}s`);
      }

      await sleep(Math.min(intervalMs, Math.max(10, deadline - Date.now())), options.signal);
    }
  }

  public async executeMission(uploadId: string): Promise<CloudExecuteAck> {
    if (!uploadId || !uploadId.trim()) {
      throw new Error('Cannot execute mission: no EEPROM-verified upload_id available');
    }
    const res = await this.requestJson<any>('/api/mission/execute', {
      method: 'POST',
      body: JSON.stringify({ upload_id: uploadId }),
    });
    const inner = res?.data && typeof res.data === 'object' ? { ...res.data, ...res } : res;
    if (!inner?.cmd_id) {
      throw new Error(inner?.error || 'Server rejected execute request without cmd_id');
    }
    return {
      cmdId: String(inner.cmd_id),
      uploadId: String(inner.upload_id || uploadId),
      status: String(inner.status || 'PENDING').toUpperCase(),
      takeoffAlt: typeof inner.takeoff_alt === 'number' ? inner.takeoff_alt : undefined,
      firstWpSeq: typeof inner.first_wp_seq === 'number' ? inner.first_wp_seq : undefined,
    };
  }

  public async getCommandStatus(cmdId: string): Promise<CommandStatusResponse> {
    if (!cmdId) {
      throw new Error('getCommandStatus requires a valid cmdId');
    }
    const res = await this.requestJson<any>(
      `/api/command/status/${encodeURIComponent(cmdId)}`,
      { method: 'GET', headers: { 'Cache-Control': 'no-cache' } }
    );
    const inner = res?.data && typeof res.data === 'object' ? { ...res.data, ...res } : res;
    return {
      cmd_id: String(inner.cmd_id || cmdId),
      cmd_type: String(inner.cmd_type || ''),
      priority: Number(inner.priority ?? 10),
      status: String(inner.status || 'PENDING').toUpperCase() as CloudCommandStatus,
      result: inner.result && typeof inner.result === 'object' ? inner.result : null,
      error_message: inner.error_message ?? inner.error ?? null,
      created_at: inner.created_at,
      claimed_at: inner.claimed_at,
      completed_at: inner.completed_at,
    };
  }

  public async pollCommandUntilSettled(
    cmdId: string,
    options: {
      intervalMs?: number;
      timeoutMs?: number;
      onProgress?: (status: CommandStatusResponse) => void;
      signal?: AbortSignal;
    } = {}
  ): Promise<CommandStatusResponse> {
    const intervalMs = options.intervalMs ?? 500;
    const timeoutMs = options.timeoutMs ?? 45000;
    const deadline = Date.now() + timeoutMs;

    while (true) {
      if (options.signal?.aborted) {
        throw new Error('Command status polling aborted');
      }

      const cmdStatus = await this.getCommandStatus(cmdId);
      options.onProgress?.(cmdStatus);

      if (
        cmdStatus.status === 'COMPLETED' ||
        cmdStatus.status === 'FAILED' ||
        cmdStatus.status === 'EXPIRED'
      ) {
        return cmdStatus;
      }

      if (Date.now() >= deadline) {
        throw new Error(`Command ${cmdId} timed out after ${Math.round(timeoutMs / 1000)}s`);
      }

      await sleep(Math.min(intervalMs, Math.max(10, deadline - Date.now())), options.signal);
    }
  }

  // ---------------------------------------------------------------------------
  // HIGH-PRIORITY SAFETY COMMANDS (PRIORITY 1, NEVER GATED BY UPLOAD STATE)
  // ---------------------------------------------------------------------------

  public async sendRtl(reason: string = 'Operator Emergency RTL'): Promise<any> {
    this.logDiagnostic('MAVLINK', `Dispatching Priority-1 RTL: ${reason}`, 'warn');
    return await this.requestJson('/api/command/rtl', {
      method: 'POST',
      body: JSON.stringify({ emergency: true, reason }),
    });
  }

  public async sendLand(): Promise<any> {
    this.logDiagnostic('MAVLINK', 'Dispatching Priority-1 LAND command', 'warn');
    return await this.requestJson('/api/command/land', {
      method: 'POST',
      body: JSON.stringify({}),
    });
  }

  public async sendDisarm(force: boolean = false): Promise<any> {
    this.logDiagnostic('MAVLINK', `Dispatching Priority-1 DISARM (force=${force})`, 'warn');
    return await this.requestJson('/api/command/disarm', {
      method: 'POST',
      body: JSON.stringify({ force }),
    });
  }

  public async setFlightMode(modeName: FlightModeName | string): Promise<boolean> {
    const mode = String(modeName || '').toUpperCase();
    if (!mode) {
      throw new Error('Flight mode name is required');
    }
    this.logDiagnostic('MAVLINK', `Requesting Priority-1 mode switch to ${mode}`, 'info');
    const res = await this.requestJson<any>('/api/command/set-mode', {
      method: 'POST',
      body: JSON.stringify({ mode }),
    });
    return Boolean(res?.ok !== false && res?.success !== false);
  }

  public async clearMission(): Promise<any> {
    this.logDiagnostic('MAVLINK', 'Clearing Pixhawk EEPROM & cloud verified uploads', 'info');
    return await this.requestJson('/api/mission/clear', {
      method: 'POST',
      body: JSON.stringify({}),
    });
  }

  // ---------------------------------------------------------------------------
  // SUBSCRIPTIONS & STATE ACCESSORS
  // ---------------------------------------------------------------------------

  public subscribeTelemetry(fn: TelemetryListener): () => void {
    this.telemetryListeners.add(fn);
    fn(this.getTelemetry());
    return () => this.telemetryListeners.delete(fn);
  }

  public subscribeConnection(fn: ConnectionStateListener): () => void {
    this.connectionListeners.add(fn);
    fn(this.getConnectionState());
    return () => this.connectionListeners.delete(fn);
  }

  public subscribePackets(fn: MAVLinkPacketListener): () => void {
    this.packetListeners.add(fn);
    return () => this.packetListeners.delete(fn);
  }

  public subscribeCloudState(fn: CloudStateListener): () => void {
    this.cloudListeners.add(fn);
    fn(this.getCloudState());
    return () => this.cloudListeners.delete(fn);
  }

  public getTelemetry(): DroneTelemetry {
    return {
      ...this.telemetry,
      gps: { ...this.telemetry.gps },
    };
  }

  public getConnectionState(): PixhawkConnectionState {
    return {
      ...this.connectionState,
      statusHistory: [...this.connectionState.statusHistory],
      commandAckHistory: [...this.connectionState.commandAckHistory],
      diagnosticsLogs: [...this.connectionState.diagnosticsLogs],
    };
  }

  public getCloudState(): CloudTelemetryState {
    return {
      ...this.cloudState,
      gps: { ...this.cloudState.gps },
      altitude: { ...this.cloudState.altitude },
      attitude: { ...this.cloudState.attitude },
      battery: { ...this.cloudState.battery },
      missionProgress: { ...this.cloudState.missionProgress },
      latestUpload: this.cloudState.latestUpload ? { ...this.cloudState.latestUpload } : null,
      statustextLog: [...this.cloudState.statustextLog],
    };
  }

  public resetCloudStateForTests(): void {
    this.stopTelemetryPolling();
    this.seenStatusKeys.clear();
    this.cloudState = createInitialCloudState();
    this.telemetry = createInitialTelemetry();
    this.connectionState = createInitialConnectionState();
    this.homePoint = { latitude: 0, longitude: 0, altitude: 0, timestamp: 0, isSet: false };
    this.homePointManualLock = false;
  }

  // ---------------------------------------------------------------------------
  // LEGACY & COMPATIBILITY SHIMS FOR SHARED DASHBOARD PANELS (CLOUD-ONLY)
  // ---------------------------------------------------------------------------

  public getHomePoint(): HomePoint {
    return { ...this.homePoint };
  }

  public async setHomePoint(lat?: number, lon?: number, alt?: number): Promise<HomePoint> {
    const t = this.telemetry;
    const targetLat = lat ?? t.latitude;
    const targetLon = lon ?? t.longitude;
    const targetAlt = alt ?? t.altitudeMsl ?? 0;

    if (Math.abs(targetLat) > 0.001 && Math.abs(targetLon) > 0.001) {
      this.homePointManualLock = true;
      this.homePoint = {
        latitude: targetLat,
        longitude: targetLon,
        altitude: targetAlt,
        timestamp: Date.now(),
        isSet: true,
      };
    }
    return this.getHomePoint();
  }

  public clearHomePoint(): void {
    this.homePointManualLock = false;
    this.homePoint = { latitude: 0, longitude: 0, altitude: 0, timestamp: 0, isSet: false };
  }

  public calibrateGroundAltitude(): void {
    this.groundAltitudeOffsetM = Number(this.cloudState.altitude.relativeAlt) || 0;
  }

  public isModePositionDependent(modeName?: string): boolean {
    const m = (modeName || this.cloudState.mode || '').toUpperCase();
    return ['LOITER', 'AUTO', 'GUIDED', 'RTL', 'SMART_RTL', 'POSHOLD', 'CIRCLE'].includes(m);
  }

  public explainPreArmFailure(raw: string): string {
    const lower = (raw || '').toLowerCase();
    if (lower.includes('pitch') || lower.includes('roll')) {
      return 'Move RC Pitch/Roll sticks to center neutral before arming.';
    }
    if (lower.includes('3d fix') || lower.includes('gps')) {
      return 'Wait for GPS 3D Fix with >= 10 satellites outdoors.';
    }
    if (lower.includes('compass') || lower.includes('mag')) {
      return 'Compass calibration or magnetic interference detected.';
    }
    if (lower.includes('ekf')) {
      return 'Wait for EKF position variance to settle (< 1.0).';
    }
    if (lower.includes('safety')) {
      return 'Press the physical GPS safety switch until solid LED.';
    }
    return raw;
  }

  public evaluatePreArmSafety(): { passed: boolean; reason?: string } {
    if (!this.cloudState.linkAlive) {
      return { passed: false, reason: 'Cloud/Pi telemetry link offline (> 5s)' };
    }
    if (this.cloudState.gps.fixType < 3) {
      return { passed: false, reason: 'GPS 3D Fix required' };
    }
    if (this.connectionState.preArmFailReason) {
      return { passed: false, reason: this.connectionState.preArmFailReason };
    }
    return { passed: true };
  }

  public isTransportConnected(): boolean {
    return this.cloudState.linkAlive;
  }

  public async connectHardware(_baudRate: number = 57600): Promise<boolean> {
    return await this.syncTelemetry();
  }

  public async connectPi(): Promise<boolean> {
    return await this.syncTelemetry();
  }

  public async syncTelemetry(): Promise<boolean> {
    const st = await this.pollTelemetryOnce();
    return st.linkAlive;
  }

  public async scanUsbDevices(): Promise<any[]> {
    return [];
  }

  public async requestUsbPermission(): Promise<boolean> {
    return false;
  }

  public async disconnect(): Promise<void> {
    this.stopTelemetryPolling();
  }

  public async switchToSimulationMode(): Promise<void> {
    this.logDiagnostic('SYSTEM', 'Browser simulation disabled in Cloud-Only mode; use Pi SITL relay.', 'warn');
  }

  public async requestMavlinkDataStreams(): Promise<boolean> {
    return await this.syncTelemetry();
  }

  public clearLastModeChangeError(): void {
    this.connectionState = {
      ...this.connectionState,
      errorMessage: undefined,
    };
    this.notifyAll();
  }

  public getPendingMissionItems(): MavlinkMissionItem[] {
    return [];
  }

  public async commandRTL(reason?: string): Promise<boolean> {
    await this.sendRtl(reason);
    return true;
  }

  public async commandLand(): Promise<boolean> {
    await this.sendLand();
    return true;
  }

  public async sendDisarmCommand(force: boolean = false): Promise<boolean> {
    await this.sendDisarm(force);
    return true;
  }

  public async sendArmCommand(force: boolean = false): Promise<boolean> {
    const res = await this.requestJson<any>('/api/command/arm', {
      method: 'POST',
      body: JSON.stringify({ force }),
    });
    return Boolean(res?.ok !== false && res?.success !== false);
  }

  public async armDrone(force: boolean = false): Promise<boolean> {
    return await this.sendArmCommand(force);
  }

  public async disarmDrone(force: boolean = false): Promise<boolean> {
    return await this.sendDisarmCommand(force);
  }

  public async commandTakeoff(targetAltMeters: number = 5): Promise<boolean> {
    const res = await this.requestJson<any>('/api/command/takeoff', {
      method: 'POST',
      body: JSON.stringify({ altitude: targetAltMeters }),
    });
    return Boolean(res?.ok !== false && res?.success !== false);
  }

  public async setTargetAltitude(targetAltMeters: number): Promise<boolean> {
    this.telemetry = { ...this.telemetry, targetAltitude: targetAltMeters };
    this.notifyAll();
    return true;
  }

  public async commandVerticalAltitude(targetAltitudeMeters: number): Promise<boolean> {
    const res = await this.requestJson<any>('/api/command/altitude', {
      method: 'POST',
      body: JSON.stringify({ altitude: targetAltitudeMeters }),
    });
    return Boolean(res?.ok !== false && res?.success !== false);
  }

  public async nudgeVerticalAltitude(deltaMeters: number): Promise<boolean> {
    const target = Math.max(2, Math.min(50, (this.cloudState.altitude.relativeAlt || 5) + deltaMeters));
    return await this.commandVerticalAltitude(target);
  }

  public async flyToPosition(
    lat: number,
    lon: number,
    alt: number,
    groundSpeedMps: number = 2.0
  ): Promise<boolean> {
    const res = await this.requestJson<any>('/api/command/reposition', {
      method: 'POST',
      body: JSON.stringify({ lat, lon, alt, speed: groundSpeedMps }),
    });
    return Boolean(res?.ok !== false && res?.success !== false);
  }

  public async commandOrbit(
    _radiusMeters: number,
    _velocityMps: number,
    _lat: number,
    _lon: number,
    _alt: number
  ): Promise<boolean> {
    this.logDiagnostic('MAVLINK', 'Use AUTO Circle mission upload instead of GUIDED orbit.', 'warn');
    return false;
  }

  public async setCurrentMissionItem(seq: number = 2): Promise<boolean> {
    const res = await this.requestJson<any>('/api/mission/set-current', {
      method: 'POST',
      body: JSON.stringify({ seq }),
    });
    return Boolean(res?.ok !== false && res?.success !== false);
  }

  public async commandStartMission(): Promise<boolean> {
    const res = await this.requestJson<any>('/api/mission/start-px', {
      method: 'POST',
      body: JSON.stringify({}),
    });
    return Boolean(res?.ok !== false && res?.success !== false);
  }

  public async commandStartSearch(): Promise<boolean> {
    return await this.setFlightMode('AUTO');
  }

  public async commandHold(): Promise<boolean> {
    return await this.setFlightMode('LOITER');
  }

  public async commandManualMove(_direction: 'FORWARD' | 'BACKWARD' | 'LEFT' | 'RIGHT' | 'HOLD'): Promise<boolean> {
    return false;
  }

  public async sendConditionYaw(
    angle: number,
    rate: number = 25,
    direction: number = 1,
    relative: number = 0
  ): Promise<boolean> {
    const res = await this.requestJson<any>('/api/command/yaw', {
      method: 'POST',
      body: JSON.stringify({ angle, rate, direction, relative }),
    });
    return Boolean(res?.ok !== false && res?.success !== false);
  }

  public async sendStatusText(text: string, severity: number = 6): Promise<boolean> {
    const entry: StatusTextEntry = { ts: Date.now() / 1000, severity, text };
    this.cloudState = {
      ...this.cloudState,
      statustextLog: [...this.cloudState.statustextLog.slice(-99), entry],
    };
    this.notifyAll();
    return true;
  }

  public async sendMavlinkCommandLong(
    command: number,
    param1: number = 0,
    param2: number = 0,
    param3: number = 0,
    param4: number = 0
  ): Promise<MAVLinkCommandAck | null> {
    if (command === 115) {
      await this.sendConditionYaw(param1, param2, param3, param4);
    }
    return null;
  }

  public async setPixhawkParameter(
    _paramId: string,
    _value: number
  ): Promise<{ success: boolean; message: string; confirmedValue?: number }> {
    return {
      success: false,
      message: 'Parameter writes must be executed over Raspberry Pi Cloud Sync.',
    };
  }

  public async clearMissionWaypoints(): Promise<{ success: boolean; message: string }> {
    try {
      await this.clearMission();
      return { success: true, message: 'Mission clear queued for Raspberry Pi 4' };
    } catch (err: any) {
      return { success: false, message: err?.message || 'Mission clear failed' };
    }
  }

  public async uploadMissionWaypoints(
    items: MavlinkMissionItem[],
    _waitConfirm: boolean = true,
    onProgress?: (stage: string, current: number, total: number) => void
  ): Promise<{ success: boolean; message: string; upload_id?: string; verified_count?: number; expected_count?: number }> {
    try {
      onProgress?.('QUEUING', 0, items.length);
      const ack = await this.uploadMission({ mission_type: 'custom', items });
      const settled = await this.pollUploadUntilSettled(ack.uploadId, {
        onProgress: (st) => {
          onProgress?.(st.status, st.verified_count, st.expected_count);
        },
      });
      if (settled.status === 'VERIFIED' && settled.verified && settled.verified_count === settled.expected_count) {
        return {
          success: true,
          upload_id: settled.upload_id,
          verified_count: settled.verified_count,
          expected_count: settled.expected_count,
          message: `Verified ${settled.verified_count}/${settled.expected_count} WPs in Pixhawk EEPROM`,
        };
      }
      return {
        success: false,
        upload_id: settled.upload_id,
        verified_count: settled.verified_count,
        expected_count: settled.expected_count,
        message: settled.error_message || 'Pixhawk EEPROM verification failed',
      };
    } catch (err: any) {
      return {
        success: false,
        message: err?.message || 'Cloud mission upload failed',
      };
    }
  }

  public toggleRCOverride(): boolean {
    return Boolean(this.telemetry.rcOverrideEnabled);
  }

  public logDiagnostic(
    tag: DiagnosticsLogEntry['tag'],
    message: string,
    level: DiagnosticsLogEntry['level'] = 'info'
  ): void {
    const entry: DiagnosticsLogEntry = {
      id: `DIAG_${Date.now()}_${Math.random().toString(36).slice(2, 6)}`,
      timestamp: Date.now(),
      tag,
      message,
      level,
    };
    this.connectionState.diagnosticsLogs = [
      entry,
      ...this.connectionState.diagnosticsLogs.slice(0, 99),
    ];
  }

  public calculateLiPoPercentage(voltage: number, cellCount: number = 3): number {
    if (!voltage || voltage <= 0) return 0;
    const minV = cellCount * 3.3;
    const maxV = cellCount * 4.2;
    const pct = ((voltage - minV) / (maxV - minV)) * 100;
    return Math.round(Math.max(0, Math.min(100, pct)));
  }

  private notifyAll(): void {
    const cloudSnap = this.getCloudState();
    const telemSnap = this.getTelemetry();
    const connSnap = this.getConnectionState();
    this.cloudListeners.forEach((fn) => fn(cloudSnap));
    this.telemetryListeners.forEach((fn) => fn(telemSnap));
    this.connectionListeners.forEach((fn) => fn(connSnap));
  }
}

export const mavlinkService = new MavlinkService();
export default mavlinkService;
