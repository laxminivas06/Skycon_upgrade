/**
 * SAE INDIA — Live Error & Issue Monitor Service
 *
 * Aggregates real-time errors, warnings, and operational notices from:
 * 1. systemAlertService (Pixhawk, Geofence, Battery, Vision, GCS Mission, Comms)
 * 2. eventLogService (MAVLink, Mission Engine, Box/QR detections, Custom Routes)
 * 3. Browser Runtime (window.error, unhandledrejection, console.error, console.warn)
 * 4. Backend / Hardware Diagnostics (/health & /api/diagnostics/hardware)
 */

import { systemAlertService, SystemAlertItem } from './systemAlertService';
import { eventLogService, GroundStationLogEvent } from './eventLogService';
import { fetchWithFallback } from './apiClient';

export type ErrorSeverity = 'CRITICAL' | 'ERROR' | 'WARNING' | 'INFO';
export type ErrorSource =
  | 'PIXHAWK'
  | 'GCS_MISSION'
  | 'GEOFENCE'
  | 'BATTERY'
  | 'VISION'
  | 'COMMUNICATION'
  | 'RUNTIME'
  | 'BACKEND';

export interface ErrorMonitorEntry {
  id: string;
  title: string;
  message: string;
  severity: ErrorSeverity;
  source: ErrorSource;
  timestamp: number;
  count: number;
  resolved: boolean;
  actionHint?: string;
  details?: string;
}

type ErrorListener = (entries: ErrorMonitorEntry[]) => void;

const MAX_ENTRIES = 300;
const DEDUPE_WINDOW_MS = 2500;

class ErrorMonitorService {
  private entries: ErrorMonitorEntry[] = [];
  private listeners: Set<ErrorListener> = new Set();
  private seenSourceIds: Set<string> = new Set();
  private paused = false;
  private initialized = false;
  private isHandlingConsole = false;

  constructor() {
    this.init();
  }

  public init() {
    if (this.initialized || typeof window === 'undefined') return;
    this.initialized = true;

    // 1. Subscribe to SystemAlertService (Pixhawk, Geofence, Battery, Vision, Comms)
    systemAlertService.subscribe((alerts: SystemAlertItem[]) => {
      for (let i = alerts.length - 1; i >= 0; i--) {
        const a = alerts[i];
        const key = `SYS_${a.id}`;
        if (this.seenSourceIds.has(key)) continue;
        this.seenSourceIds.add(key);

        const severity: ErrorSeverity =
          a.severity === 'NOTICE' ? 'INFO' : (a.severity as ErrorSeverity);

        this.pushEntry({
          title: a.title,
          message: a.message,
          severity,
          source: a.source,
          timestamp: a.timestamp,
          actionHint: a.actionHint
        });
      }
    });

    // 2. Subscribe to EventLogService (capture errors, warnings, and mission events)
    eventLogService.subscribeEvents((events: GroundStationLogEvent[]) => {
      for (let i = events.length - 1; i >= 0; i--) {
        const ev = events[i];
        const key = `EVT_${ev.id}`;
        if (this.seenSourceIds.has(key)) continue;
        this.seenSourceIds.add(key);

        if (ev.type !== 'error' && ev.type !== 'warn') continue;

        this.pushEntry({
          title: ev.type === 'error' ? 'MISSION / TELEMETRY ERROR' : 'MISSION WARNING',
          message: ev.message,
          severity: ev.type === 'error' ? 'ERROR' : 'WARNING',
          source: this.inferSourceFromMessage(ev.message),
          timestamp: ev.timestamp
        });
      }
    });

    // 3. Global runtime error & unhandled promise rejection listeners
    window.addEventListener('error', (event: ErrorEvent) => {
      this.pushEntry({
        title: 'RUNTIME EXCEPTION',
        message: event.message || 'Uncaught JavaScript error',
        severity: 'ERROR',
        source: 'RUNTIME',
        timestamp: Date.now(),
        details: event.filename
          ? `${event.filename}:${event.lineno}:${event.colno}`
          : undefined
      });
    });

    window.addEventListener('unhandledrejection', (event: PromiseRejectionEvent) => {
      const reason = event.reason;
      const msg =
        reason instanceof Error
          ? reason.message
          : typeof reason === 'string'
          ? reason
          : JSON.stringify(reason || 'Unhandled promise rejection');

      this.pushEntry({
        title: 'UNHANDLED PROMISE REJECTION',
        message: msg,
        severity: 'ERROR',
        source: this.inferSourceFromMessage(msg, 'RUNTIME'),
        timestamp: Date.now(),
        details: reason instanceof Error ? reason.stack : undefined
      });
    });

    // 4. Intercept console.error and console.warn safely
    const origError = console.error.bind(console);
    const origWarn = console.warn.bind(console);

    console.error = (...args: any[]) => {
      origError(...args);
      if (this.isHandlingConsole) return;
      this.isHandlingConsole = true;
      try {
        const text = this.formatConsoleArgs(args);
        if (text) {
          this.pushEntry({
            title: 'CONSOLE ERROR',
            message: text,
            severity: 'ERROR',
            source: this.inferSourceFromMessage(text, 'RUNTIME'),
            timestamp: Date.now()
          });
        }
      } finally {
        this.isHandlingConsole = false;
      }
    };

    console.warn = (...args: any[]) => {
      origWarn(...args);
      if (this.isHandlingConsole) return;
      this.isHandlingConsole = true;
      try {
        const text = this.formatConsoleArgs(args);
        if (text) {
          this.pushEntry({
            title: 'CONSOLE WARNING',
            message: text,
            severity: 'WARNING',
            source: this.inferSourceFromMessage(text, 'RUNTIME'),
            timestamp: Date.now()
          });
        }
      } finally {
        this.isHandlingConsole = false;
      }
    };
  }

  private formatConsoleArgs(args: any[]): string {
    return args
      .map((a) => {
        if (a instanceof Error) return `${a.name}: ${a.message}`;
        if (typeof a === 'string') return a;
        try {
          return JSON.stringify(a);
        } catch {
          return String(a);
        }
      })
      .join(' ')
      .trim();
  }

  private inferSourceFromMessage(msg: string, fallback: ErrorSource = 'GCS_MISSION'): ErrorSource {
    const lower = msg.toLowerCase();
    if (lower.includes('pixhawk') || lower.includes('mavlink') || lower.includes('pre-arm') || lower.includes('arming')) {
      return 'PIXHAWK';
    }
    if (lower.includes('geofence') || lower.includes('boundary') || lower.includes('perimeter')) {
      return 'GEOFENCE';
    }
    if (lower.includes('camera') || lower.includes('qr') || lower.includes('vision') || lower.includes('getusermedia')) {
      return 'VISION';
    }
    if (lower.includes('battery') || lower.includes('voltage')) {
      return 'BATTERY';
    }
    if (lower.includes('websocket') || lower.includes('ws://') || lower.includes('wss://') || lower.includes('fetch') || lower.includes('network')) {
      return 'COMMUNICATION';
    }
    return fallback;
  }

  public pushEntry(item: {
    title: string;
    message: string;
    severity: ErrorSeverity;
    source: ErrorSource;
    timestamp?: number;
    actionHint?: string;
    details?: string;
  }) {
    if (this.paused || !item.message) return;

    const now = item.timestamp || Date.now();
    const existing = this.entries.find(
      (e) =>
        e.message === item.message &&
        e.source === item.source &&
        Math.abs(now - e.timestamp) < DEDUPE_WINDOW_MS
    );

    if (existing) {
      existing.count += 1;
      existing.timestamp = now;
      existing.resolved = false;
      this.notify();
      return;
    }

    const entry: ErrorMonitorEntry = {
      id: `ERR_${now}_${Math.floor(Math.random() * 10000)}`,
      title: item.title,
      message: item.message,
      severity: item.severity,
      source: item.source,
      timestamp: now,
      count: 1,
      resolved: false,
      actionHint: item.actionHint,
      details: item.details
    };

    this.entries = [entry, ...this.entries.slice(0, MAX_ENTRIES - 1)];
    this.notify();
  }

  public async runBackendDiagnostics(): Promise<{ ok: boolean; summary: string }> {
    try {
      const healthRes = await fetchWithFallback('/health');
      if (!healthRes.ok) {
        this.pushEntry({
          title: 'BACKEND HEALTH CHECK FAILED',
          message: `/health returned HTTP ${healthRes.status}`,
          severity: 'ERROR',
          source: 'BACKEND',
          actionHint: 'Verify backend server is running and reachable.'
        });
        return { ok: false, summary: `Backend HTTP ${healthRes.status}` };
      }

      const diagRes = await fetchWithFallback('/api/diagnostics/hardware');
      if (diagRes.ok) {
        const json = await diagRes.json();
        const subsystems = json?.data?.subsystems || {};
        let issueCount = 0;

        Object.entries(subsystems).forEach(([name, sub]: [string, any]) => {
          const issues: string[] = Array.isArray(sub?.issues) ? sub.issues : [];
          issues.forEach((issueText) => {
            issueCount++;
            this.pushEntry({
              title: `HARDWARE AUDIT: ${name.toUpperCase()}`,
              message: issueText,
              severity: sub?.status === 'CRITICAL' ? 'CRITICAL' : 'WARNING',
              source: name.includes('pixhawk')
                ? 'PIXHAWK'
                : name.includes('camera')
                ? 'VISION'
                : 'BACKEND'
            });
          });
        });

        return {
          ok: true,
          summary: issueCount === 0 ? 'All backend subsystems healthy' : `Logged ${issueCount} hardware issue(s)`
        };
      }

      return { ok: true, summary: 'Backend /health OK (no hardware audit endpoint)' };
    } catch (err: any) {
      this.pushEntry({
        title: 'BACKEND UNREACHABLE',
        message: err?.message || 'Failed to reach backend /health endpoint',
        severity: 'ERROR',
        source: 'BACKEND',
        actionHint: 'Check Wi-Fi, Ethernet, or PythonAnywhere connectivity.'
      });
      return { ok: false, summary: err?.message || 'Backend unreachable' };
    }
  }

  public getEntries(): ErrorMonitorEntry[] {
    return [...this.entries];
  }

  public isPaused(): boolean {
    return this.paused;
  }

  public setPaused(paused: boolean) {
    this.paused = paused;
    this.notify();
  }

  public toggleResolved(id: string) {
    this.entries = this.entries.map((e) =>
      e.id === id ? { ...e, resolved: !e.resolved } : e
    );
    this.notify();
  }

  public clearAll() {
    this.entries = [];
    this.notify();
  }

  public subscribe(listener: ErrorListener): () => void {
    this.listeners.add(listener);
    listener(this.getEntries());
    return () => this.listeners.delete(listener);
  }

  private notify() {
    const snapshot = this.getEntries();
    this.listeners.forEach((fn) => fn(snapshot));
  }
}

export const errorMonitorService = new ErrorMonitorService();

