import React, { useState, useEffect, useMemo } from 'react';
import {
  PenTool,
  Trash2,
  Send,
  Play,
  RotateCcw,
  CheckCircle2,
  AlertTriangle,
  MapPin,
  Circle,
  Square,
  Layers,
  RefreshCw,
  ShieldCheck,
  PlaneLanding,
  Pause,
  Wifi,
  Satellite,
  Cpu,
} from 'lucide-react';
import { Card } from '../../ui/Card';
import {
  groundStationMissionService,
  MissionVerificationState,
  MissionUiPhase,
} from '../../services/groundStationMissionService';
import { mavlinkService, CloudTelemetryState } from '../../services/mavlinkService';
import { audioService } from '../../services/audioService';
import { DashboardTelemetryData } from '../../hooks/useDashboardTelemetry';
import { GroundStationMission, MissionDrawingTool } from '../../types/groundStationMap';

export function canAuthorizeAndExecute(params: {
  linkAlive: boolean;
  uploadState: string;
  verifiedUploadId: string | null;
  verifiedCount?: number;
  expectedCount?: number;
  uiPhase?: string;
}): boolean {
  if (!params.linkAlive) return false;
  if (params.uploadState !== 'VERIFIED') return false;
  if (!params.verifiedUploadId || !params.verifiedUploadId.trim()) return false;
  if (
    params.verifiedCount !== undefined &&
    params.expectedCount !== undefined &&
    (params.expectedCount <= 0 || params.verifiedCount !== params.expectedCount)
  ) {
    return false;
  }
  if (params.uiPhase === 'UPLOADING' || params.uiPhase === 'EXECUTING') {
    return false;
  }
  return true;
}

interface ManualMissionControlCardProps {
  telemetry: DashboardTelemetryData;
  onOpenPreflightModal: () => void;
  onUploadWaypoints: () => Promise<boolean | void>;
  onEmergencyRTL: () => void;
  onEmergencyLand?: () => void;
  onLoiterHold?: () => void;
  rtlConfirmPending?: boolean;
  className?: string;
}

export const ManualMissionControlCard: React.FC<ManualMissionControlCardProps> = ({
  telemetry,
  onOpenPreflightModal,
  onUploadWaypoints,
  onEmergencyRTL,
  onEmergencyLand,
  onLoiterHold,
  className = '',
}) => {
  const [mission, setMission] = useState<GroundStationMission | null>(() =>
    groundStationMissionService.getCurrentMission()
  );
  const [verification, setVerification] = useState<MissionVerificationState>(() =>
    groundStationMissionService.getVerificationState()
  );
  const [cloudState, setCloudState] = useState<CloudTelemetryState>(() =>
    mavlinkService.getCloudState()
  );
  const [activeTool, setActiveTool] = useState<MissionDrawingTool>(() =>
    groundStationMissionService.getDrawingTool()
  );
  const [altitude, setAltitude] = useState<number>(() => groundStationMissionService.getDefaultAltitude() || 7);
  const [speed, setSpeed] = useState<number>(() => groundStationMissionService.getDefaultSpeed() || 2.0);
  const [circleRadius, setCircleRadius] = useState<number>(() => groundStationMissionService.getCircleRadius() || 15);
  const [circleLaps, setCircleLaps] = useState<number>(() => groundStationMissionService.getCircleLaps() || 1);
  const [circleDirection, setCircleDirection] = useState<'CW' | 'CCW'>(() =>
    groundStationMissionService.getCircleDirection()
  );
  const [uploadNotice, setUploadNotice] = useState<string | null>(null);

  useEffect(() => {
    const unsubMission = groundStationMissionService.subscribe(setMission);
    const unsubVerify = groundStationMissionService.subscribeVerification(setVerification);
    const unsubCloud = mavlinkService.subscribeCloudState((cs) => {
      setCloudState(cs);
      groundStationMissionService.hydrateFromTelemetry(cs.latestUpload, cs.mode, cs.armed);
    });
    const unsubTool = groundStationMissionService.subscribeDrawingTool(setActiveTool);
    const unsubAlt = groundStationMissionService.subscribeDefaultAltitude((a) => setAltitude(a));
    const unsubSpeed = groundStationMissionService.subscribeDefaultSpeed((s) => setSpeed(s));
    const unsubRadius = groundStationMissionService.subscribeCircleRadius((r) => setCircleRadius(r));
    return () => {
      unsubMission();
      unsubVerify();
      unsubCloud();
      unsubTool();
      unsubAlt();
      unsubSpeed();
      unsubRadius();
    };
  }, []);

  const totalWps = mission?.waypoints.length || 0;

  const totalDistanceMeters = useMemo(() => {
    if (!mission || mission.waypoints.length < 2) return 0;
    let dist = 0;
    for (let i = 1; i < mission.waypoints.length; i++) {
      dist += mission.waypoints[i].distanceFromPreviousMeters || 0;
    }
    return Math.round(dist);
  }, [mission]);

  const estimatedFlightTimeSec = useMemo(() => {
    if (speed <= 0 || totalDistanceMeters <= 0) return 0;
    return Math.round(totalDistanceMeters / speed);
  }, [totalDistanceMeters, speed]);

  const isUploading = verification.uiPhase === 'UPLOADING' || verification.uploadState === 'UPLOADING';
  const isExecuting = verification.uiPhase === 'EXECUTING';

  const isVerifiedBadgeReady =
    verification.uploadState === 'VERIFIED' &&
    Boolean(verification.verifiedUploadId) &&
    verification.expectedCount > 0 &&
    verification.verifiedCount === verification.expectedCount;

  const canExecute = canAuthorizeAndExecute({
    linkAlive: cloudState.linkAlive,
    uploadState: verification.uploadState,
    verifiedUploadId: verification.verifiedUploadId,
    verifiedCount: verification.verifiedCount,
    expectedCount: verification.expectedCount,
    uiPhase: verification.uiPhase,
  });

  const handleToolSelect = (tool: MissionDrawingTool) => {
    const nextTool = activeTool === tool ? 'select' : tool;
    groundStationMissionService.setDrawingTool(nextTool);
    audioService.playBeep(700, 50);
  };

  const getActiveHome = () => ({
    latitude: cloudState.gps.lat || telemetry.latitude || 17.385,
    longitude: cloudState.gps.lon || telemetry.longitude || 78.4867,
    altitude: 0,
    timestamp: Date.now(),
    isSet: true,
  });

  const handleGenerateCircle = () => {
    const center = mission?.geometry?.circleCenter || {
      lat: cloudState.gps.lat || telemetry.latitude || 17.385,
      lng: cloudState.gps.lon || telemetry.longitude || 78.4867,
    };
    groundStationMissionService.generateCircleMission(
      center,
      circleRadius,
      getActiveHome(),
      altitude,
      speed,
      circleDirection,
      true,
      circleLaps
    );
    audioService.playBeep(880, 80);
    setUploadNotice(
      `Circle orbit drafted (R=${circleRadius}m, ${circleLaps} lap, ${circleDirection}) — Re-upload required ✓`
    );
    setTimeout(() => setUploadNotice(null), 3500);
  };

  const handleGenerateRectangle = () => {
    const cLat = cloudState.gps.lat || telemetry.latitude || 17.385;
    const cLon = cloudState.gps.lon || telemetry.longitude || 78.4867;
    const dLat = 12 / 111320;
    const dLon = 12 / (111320 * Math.max(0.2, Math.cos((cLat * Math.PI) / 180)));
    groundStationMissionService.generateRectangleMission(
      [
        { lat: cLat - dLat, lng: cLon - dLon },
        { lat: cLat + dLat, lng: cLon + dLon },
      ],
      getActiveHome(),
      altitude,
      speed
    );
    audioService.playBeep(880, 80);
    setUploadNotice('24m × 24m Rectangle drafted — drag corners on map, then UPLOAD & VERIFY');
    setTimeout(() => setUploadNotice(null), 3500);
  };

  const handleGenerateConcentric = () => {
    const center = mission?.geometry?.circleCenter || {
      lat: cloudState.gps.lat || telemetry.latitude || 17.385,
      lng: cloudState.gps.lon || telemetry.longitude || 78.4867,
    };
    const ring1 = Math.max(5, Math.round(circleRadius * 0.5));
    const ring2 = circleRadius;
    const ring3 = Math.round(circleRadius * 1.5);
    groundStationMissionService.generateConcentricCircleMission(
      center,
      [ring1, ring2, ring3],
      getActiveHome(),
      altitude,
      speed
    );
    audioService.playBeep(920, 80);
    setUploadNotice(`3 concentric rings drafted (${ring1}m, ${ring2}m, ${ring3}m) — Re-upload required`);
    setTimeout(() => setUploadNotice(null), 3500);
  };

  const handleRegenerateWaypoints = () => {
    if (!mission) return;
    if (mission.missionType === 'CIRCLE') {
      handleGenerateCircle();
    } else if (mission.missionType === 'RECTANGLE' && mission.geometry?.coordinates) {
      groundStationMissionService.generateRectangleMission(
        mission.geometry.coordinates,
        getActiveHome(),
        altitude,
        speed
      );
      audioService.playBeep(800, 60);
    } else if (mission.missionType === 'CONCENTRIC_CIRCLE') {
      handleGenerateConcentric();
    } else {
      groundStationMissionService.updateMissionAltitude(altitude);
      audioService.playBeep(800, 60);
    }
  };

  const handleDeleteMission = async () => {
    setUploadNotice('Clearing mission from GCS, Cloud Relay & Pixhawk EEPROM...');
    try {
      const res = await groundStationMissionService.deleteMission();
      setUploadNotice(res.message);
    } catch {
      setUploadNotice('Mission cleared locally');
    } finally {
      setTimeout(() => setUploadNotice(null), 3500);
    }
  };

  const handleUploadClick = async () => {
    if (!mission || mission.waypoints.length === 0) {
      setUploadNotice('No shape or waypoints defined. Draw on the map first.');
      return;
    }
    setUploadNotice(null);
    await onUploadWaypoints();
  };

  const phaseBadgeColor: Record<MissionUiPhase, string> = {
    IDLE: 'bg-slate-800 text-slate-300 border-slate-700',
    EDITING: 'bg-amber-950/80 text-amber-300 border-amber-500/50',
    UPLOADING: 'bg-sky-950/90 text-sky-300 border-sky-500/60 animate-pulse',
    VERIFIED: 'bg-emerald-950/90 text-emerald-300 border-emerald-500/70',
    EXECUTING: 'bg-indigo-950/90 text-indigo-300 border-indigo-400/70 animate-pulse',
    IN_FLIGHT_AUTO: 'bg-emerald-900/90 text-white border-emerald-400',
    ERROR: 'bg-rose-950/90 text-rose-300 border-rose-500/80',
  };

  const gpsHas3DFix = cloudState.gps.fixType >= 3;
  const gpsStrong = gpsHas3DFix && cloudState.gps.satellites >= 10;
  const gpsAmber = gpsHas3DFix && cloudState.gps.satellites < 10;

  return (
    <Card
      title="TASK 1 • CLOUD MISSION CONTROL"
      action={
        <span
          className={`px-2 py-0.5 rounded font-mono text-[10px] font-bold border ${phaseBadgeColor[verification.uiPhase]}`}
        >
          {verification.uiPhase}
        </span>
      }
      className={`shrink-0 bg-[#0E131A] border-[var(--uav-card-border)] shadow-md select-none ${className}`}
      contentClassName="p-3 flex flex-col gap-2.5"
    >
      {/* Mission Verification Header Pill */}
      <div className="flex items-center justify-between text-xs font-mono bg-[#161B22] p-2 rounded-lg border border-slate-800">
        <div className="flex items-center gap-2">
          <span className="text-slate-400 text-[10.5px]">EEPROM:</span>
          {isVerifiedBadgeReady ? (
            <span className="font-black text-emerald-400">
              ✓ EEPROM VERIFIED ({verification.verifiedCount}/{verification.expectedCount} WPs)
            </span>
          ) : isUploading ? (
            <span className="font-bold text-sky-300">
              {verification.uploadStatusDetail || verification.uploadState}
            </span>
          ) : (
            <span className="font-bold text-amber-300">
              {totalWps > 0 ? 'DRAFT (RE-UPLOAD REQUIRED)' : 'NO PATH'}
            </span>
          )}
        </div>
        <div className="text-[11px] font-bold text-slate-300">
          {totalWps} {totalWps === 1 ? 'WP' : 'WPs'}
        </div>
      </div>

      {/* Live Upload / Execution Stage Banner */}
      {isVerifiedBadgeReady && (
        <div className="px-2.5 py-1.5 rounded bg-emerald-950/70 border border-emerald-500/70 text-emerald-200 text-[11px] font-mono flex items-center justify-between gap-2">
          <div className="flex items-center gap-2">
            <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400 shrink-0" />
            <span>
              UPLOADED &amp; VERIFIED ✓ ({verification.verifiedCount}/{verification.expectedCount} WPs)
            </span>
          </div>
          <span className="text-[9.5px] text-emerald-400 font-bold truncate max-w-[110px]">
            {verification.verifiedUploadId}
          </span>
        </div>
      )}

      {isUploading && (
        <div className="px-2.5 py-2 rounded bg-sky-950/80 border border-sky-500/60 text-sky-200 text-[10.5px] font-mono space-y-1">
          <div className="flex items-center gap-2 font-bold">
            <RefreshCw className="w-3.5 h-3.5 text-sky-400 animate-spin shrink-0" />
            <span>{verification.uploadStatusDetail || 'QUEUED -> CLAIMED BY PI -> UPLOADING TO PIXHAWK...'}</span>
          </div>
          <div className="grid grid-cols-4 gap-1 text-[9px] text-center">
            {(['QUEUED', 'CLAIMED', 'UPLOADING', 'VERIFIED'] as const).map((st) => (
              <div
                key={st}
                className={`py-0.5 rounded border ${
                  verification.uploadState === st
                    ? 'bg-sky-500/30 border-sky-400 text-white font-bold'
                    : 'bg-slate-900/70 border-slate-800 text-slate-500'
                }`}
              >
                {st}
              </div>
            ))}
          </div>
        </div>
      )}

      {(verification.uiPhase === 'EXECUTING' || verification.uiPhase === 'IN_FLIGHT_AUTO') &&
        verification.executeStageMessage && (
          <div className="px-2.5 py-1.5 rounded bg-indigo-950/80 border border-indigo-400/70 text-indigo-100 text-[11px] font-mono flex items-center gap-2">
            <ShieldCheck className="w-3.5 h-3.5 text-indigo-300 shrink-0" />
            <span>{verification.executeStageMessage}</span>
          </div>
        )}

      {/* Exact Server / Pixhawk Error Panel */}
      {(verification.uiPhase === 'ERROR' || verification.uploadState === 'FAILED') &&
        verification.errorMessage && (
          <div className="px-2.5 py-2 rounded bg-rose-950/90 border border-rose-500 text-rose-100 text-[11px] font-mono flex items-start gap-2">
            <AlertTriangle className="w-4 h-4 text-rose-400 shrink-0 mt-0.5" />
            <span className="break-words">{verification.errorMessage}</span>
          </div>
        )}

      {uploadNotice && !verification.errorMessage && (
        <div className="px-2.5 py-1.5 rounded bg-sky-950/70 border border-sky-500/50 text-sky-200 text-[10.5px] font-mono flex items-center gap-2">
          <CheckCircle2 className="w-3.5 h-3.5 text-sky-400 shrink-0" />
          <span>{uploadNotice}</span>
        </div>
      )}

      {/* Task 1 Shape & Waypoint Tools */}
      <div className="bg-[#161B22] p-2.5 rounded-lg border border-slate-800 space-y-2">
        <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider block">
          Task 1 Shapes &amp; Map Tools (Edits Require Re-Upload):
        </span>
        <div className="grid grid-cols-2 sm:grid-cols-3 gap-1.5 font-mono text-[10.5px]">
          <button
            type="button"
            onClick={() => handleToolSelect('circle')}
            className={`py-1.5 px-2 rounded font-bold flex items-center justify-center gap-1.5 transition cursor-pointer border ${
              activeTool === 'circle'
                ? 'bg-emerald-600 text-white border-emerald-400 shadow-sm'
                : 'bg-slate-900 border-slate-800 text-slate-300 hover:text-white hover:bg-slate-800'
            }`}
            title="Click map to place Circle center with radius, laps & direction"
          >
            <Circle className="w-3 h-3 text-emerald-400" />
            <span>Circle</span>
          </button>

          <button
            type="button"
            onClick={() => handleToolSelect('rectangle')}
            className={`py-1.5 px-2 rounded font-bold flex items-center justify-center gap-1.5 transition cursor-pointer border ${
              activeTool === 'rectangle'
                ? 'bg-emerald-600 text-white border-emerald-400 shadow-sm'
                : 'bg-slate-900 border-slate-800 text-slate-300 hover:text-white hover:bg-slate-800'
            }`}
            title="Click 2 opposite corners on the map to build 4-corner Rectangle"
          >
            <Square className="w-3 h-3 text-sky-400" />
            <span>Rectangle</span>
          </button>

          <button
            type="button"
            onClick={() => handleToolSelect('point')}
            className={`py-1.5 px-2 rounded font-bold flex items-center justify-center gap-1.5 transition cursor-pointer border ${
              activeTool === 'point'
                ? 'bg-emerald-600 text-white border-emerald-400 shadow-sm'
                : 'bg-slate-900 border-slate-800 text-slate-300 hover:text-white hover:bg-slate-800'
            }`}
            title="Click map sequentially to pin ordered waypoints"
          >
            <MapPin className="w-3 h-3 text-rose-400" />
            <span>Waypoints</span>
          </button>

          <button
            type="button"
            onClick={() => handleToolSelect('concentric_circle')}
            className={`py-1.5 px-2 rounded font-bold flex items-center justify-center gap-1.5 transition cursor-pointer border ${
              activeTool === 'concentric_circle'
                ? 'bg-emerald-600 text-white border-emerald-400 shadow-sm'
                : 'bg-slate-900 border-slate-800 text-slate-400 hover:text-white hover:bg-slate-800'
            }`}
          >
            <Layers className="w-3 h-3 text-amber-400" />
            <span>Circle WPs</span>
          </button>

          <button
            type="button"
            onClick={() => handleToolSelect('draw')}
            className={`py-1.5 px-2 rounded font-bold flex items-center justify-center gap-1.5 transition cursor-pointer border ${
              activeTool === 'draw'
                ? 'bg-emerald-600 text-white border-emerald-400 shadow-sm'
                : 'bg-slate-900 border-slate-800 text-slate-400 hover:text-white hover:bg-slate-800'
            }`}
          >
            <PenTool className="w-3 h-3 text-purple-400" />
            <span>Freehand</span>
          </button>

          <button
            type="button"
            onClick={handleGenerateRectangle}
            className="py-1.5 px-2 rounded font-bold flex items-center justify-center gap-1.5 transition cursor-pointer border bg-slate-900 border-slate-800 text-sky-300 hover:text-white hover:bg-slate-800"
            title="Quick 24m x 24m Rectangle around current GPS"
          >
            <Square className="w-3 h-3 text-sky-400" />
            <span>Quick Rect</span>
          </button>
        </div>

        {/* Dynamic Circle Controls: Radius (5-100m), Laps, Direction (CW/CCW) */}
        {(activeTool === 'circle' ||
          activeTool === 'concentric_circle' ||
          mission?.missionType === 'CIRCLE') && (
          <div className="pt-2 border-t border-slate-800/80 font-mono text-[10.5px] space-y-2">
            <div className="flex justify-between text-slate-400">
              <span>Orbit Radius:</span>
              <span className="font-bold text-white">
                {circleRadius}m (Dia: {circleRadius * 2}m)
              </span>
            </div>
            <input
              type="range"
              min={5}
              max={100}
              step={1}
              value={circleRadius}
              onChange={(e) => {
                const r = Number(e.target.value);
                setCircleRadius(r);
                groundStationMissionService.setCircleRadius(r);
              }}
              className="w-full accent-emerald-500 cursor-pointer h-1.5 bg-slate-800 rounded-lg appearance-none"
            />
            <div className="grid grid-cols-2 gap-2">
              <label className="flex items-center justify-between bg-slate-900 border border-slate-700 rounded px-2 py-1 text-[10px]">
                <span className="text-slate-400">Laps:</span>
                <input
                  type="number"
                  min={1}
                  max={5}
                  value={circleLaps}
                  onChange={(e) => {
                    const nextLaps = Math.max(1, Math.min(5, Number(e.target.value) || 1));
                    setCircleLaps(nextLaps);
                    groundStationMissionService.setCircleLaps(nextLaps);
                  }}
                  className="w-12 bg-transparent text-right text-white font-bold focus:outline-none"
                />
              </label>
              <div className="flex rounded overflow-hidden border border-slate-700">
                {(['CW', 'CCW'] as const).map((dir) => (
                  <button
                    key={dir}
                    type="button"
                    onClick={() => {
                      setCircleDirection(dir);
                      groundStationMissionService.setCircleDirection(dir);
                    }}
                    className={`flex-1 py-1 text-[10px] font-bold cursor-pointer ${
                      circleDirection === dir
                        ? 'bg-emerald-600 text-white'
                        : 'bg-slate-900 text-slate-400 hover:text-white'
                    }`}
                  >
                    {dir}
                  </button>
                ))}
              </div>
            </div>
            <div className="flex gap-2">
              <button
                type="button"
                onClick={handleGenerateCircle}
                className="flex-1 py-1 px-2 rounded bg-emerald-950/80 hover:bg-emerald-900 border border-emerald-500/50 text-emerald-300 font-bold text-[10px] cursor-pointer"
              >
                ● Generate Circle
              </button>
              <button
                type="button"
                onClick={handleGenerateConcentric}
                className="flex-1 py-1 px-2 rounded bg-amber-950/80 hover:bg-amber-900 border border-amber-500/50 text-amber-300 font-bold text-[10px] cursor-pointer"
              >
                ◎ 3-Ring Orbits
              </button>
            </div>
          </div>
        )}
      </div>

      {/* Altitude & Cruise Speed Configuration (Changes auto-invalidate verification) */}
      <div className="grid grid-cols-2 gap-2 bg-[#161B22] p-2 rounded-lg border border-slate-800 font-mono">
        <div>
          <span className="text-[10px] text-slate-400 block">CRUISE ALTITUDE (2-25m):</span>
          <div className="flex items-center gap-1 pt-1">
            <input
              type="number"
              min={2}
              max={25}
              value={altitude}
              onChange={(e) => {
                const val = Math.max(2, Math.min(25, Number(e.target.value) || 7));
                setAltitude(val);
                groundStationMissionService.setDefaultAltitude(val, true);
              }}
              className="w-16 px-2 py-0.5 rounded bg-slate-900 border border-slate-700 text-white font-bold text-xs"
            />
            <span className="text-slate-400 text-xs">m</span>
          </div>
        </div>
        <div>
          <span className="text-[10px] text-slate-400 block">CRUISE SPEED:</span>
          <div className="flex items-center gap-1 pt-1">
            <input
              type="number"
              min={0.5}
              max={15}
              step={0.5}
              value={speed}
              onChange={(e) => {
                const val = Math.max(0.5, Math.min(15, Number(e.target.value) || 2.0));
                setSpeed(val);
                groundStationMissionService.setDefaultSpeed(val);
              }}
              className="w-16 px-2 py-0.5 rounded bg-slate-900 border border-slate-700 text-white font-bold text-xs"
            />
            <span className="text-slate-400 text-xs">m/s</span>
          </div>
        </div>
      </div>

      {/* Mission Preview Metrics */}
      <div className="bg-[#10141B] p-2 rounded border border-slate-800/80 font-mono text-[10px] flex items-center justify-between text-slate-300">
        <div>
          <span className="text-slate-500 block text-[8.5px]">DISTANCE:</span>
          <span className="font-bold text-sky-300 text-[11px]">{totalDistanceMeters} m</span>
        </div>
        <div>
          <span className="text-slate-500 block text-[8.5px]">EST. TIME:</span>
          <span className="font-bold text-emerald-300 text-[11px]">
            {Math.floor(estimatedFlightTimeSec / 60)}m {estimatedFlightTimeSec % 60}s
          </span>
        </div>
        <div>
          <span className="text-slate-500 block text-[8.5px]">TYPE / WPs:</span>
          <span className="font-bold text-amber-300 text-[11px]">
            {mission?.missionType || 'NONE'} ({totalWps})
          </span>
        </div>
      </div>

      {/* Upload / Regenerate / Clear Controls */}
      <div className="grid grid-cols-3 gap-1.5 font-mono text-[10px]">
        <button
          type="button"
          onClick={handleRegenerateWaypoints}
          disabled={totalWps === 0 || isUploading}
          className="py-1.5 px-2 rounded bg-slate-900 hover:bg-slate-800 border border-slate-700 text-slate-300 font-bold flex items-center justify-center gap-1 transition cursor-pointer disabled:opacity-40"
        >
          <RefreshCw className="w-3 h-3 text-sky-400" />
          <span>REGENERATE</span>
        </button>

        <button
          type="button"
          onClick={handleDeleteMission}
          disabled={(totalWps === 0 && !mission && !verification.verifiedUploadId) || isUploading}
          className="py-1.5 px-2 rounded bg-red-950/40 hover:bg-red-900/60 border border-red-500/60 text-red-400 hover:text-white font-bold flex items-center justify-center gap-1 transition cursor-pointer disabled:opacity-40"
        >
          <Trash2 className="w-3 h-3" />
          <span>CLEAR</span>
        </button>

        <button
          type="button"
          onClick={handleUploadClick}
          disabled={isUploading || totalWps === 0}
          className="py-1.5 px-2 rounded bg-emerald-700 hover:bg-emerald-600 text-white font-bold flex items-center justify-center gap-1 transition cursor-pointer disabled:opacity-40 shadow-sm"
        >
          <Send className={`w-3 h-3 ${isUploading ? 'animate-bounce' : ''}`} />
          <span>{isUploading ? 'VERIFYING...' : 'UPLOAD'}</span>
        </button>
      </div>

      {/* Pre-Flight Checklist Pills directly above AUTHORIZE & EXECUTE MISSION */}
      <div className="grid grid-cols-2 gap-1.5 font-mono text-[9.5px] bg-[#121820] p-2 rounded-lg border border-slate-800">
        <div
          className={`px-2 py-1 rounded border flex items-center justify-between gap-1 ${
            cloudState.linkAlive
              ? 'bg-emerald-950/50 border-emerald-500/40 text-emerald-300'
              : 'bg-rose-950/60 border-rose-500/60 text-rose-300'
          }`}
        >
          <span className="flex items-center gap-1">
            <Wifi className="w-3 h-3" /> Cloud/Pi:
          </span>
          <span className="font-bold">
            {cloudState.linkAlive ? `Online (${cloudState.telemetryAgeSec.toFixed(1)}s)` : 'Offline'}
          </span>
        </div>

        <div
          className={`px-2 py-1 rounded border flex items-center justify-between gap-1 ${
            gpsStrong
              ? 'bg-emerald-950/50 border-emerald-500/40 text-emerald-300'
              : gpsAmber
                ? 'bg-amber-950/60 border-amber-500/60 text-amber-300'
                : 'bg-rose-950/60 border-rose-500/60 text-rose-300'
          }`}
        >
          <span className="flex items-center gap-1">
            <Satellite className="w-3 h-3" /> GPS:
          </span>
          <span className="font-bold">
            {gpsHas3DFix ? `3D (${cloudState.gps.satellites} sats)` : 'No 3D Fix'}
          </span>
        </div>

        <div
          className={`px-2 py-1 rounded border flex items-center justify-between gap-1 ${
            isVerifiedBadgeReady
              ? 'bg-emerald-950/50 border-emerald-500/40 text-emerald-300'
              : 'bg-amber-950/50 border-amber-500/50 text-amber-300'
          }`}
        >
          <span className="flex items-center gap-1">
            <Cpu className="w-3 h-3" /> EEPROM:
          </span>
          <span className="font-bold">
            {isVerifiedBadgeReady
              ? `Verified (${verification.verifiedCount}/${verification.expectedCount})`
              : 'Not Uploaded'}
          </span>
        </div>

        <div className="px-2 py-1 rounded border bg-slate-900/90 border-slate-700 text-slate-200 flex items-center justify-between gap-1">
          <span className="truncate font-bold">{cloudState.mode}</span>
          <span className={cloudState.armed ? 'text-rose-400 font-black' : 'text-emerald-400 font-bold'}>
            {cloudState.armed ? 'ARMED' : 'SAFE'} · WP#{cloudState.missionProgress.currentWpSeq || 0}
          </span>
        </div>
      </div>

      {/* Strict Pre-Flight Gated Execute Button */}
      <button
        type="button"
        onClick={onOpenPreflightModal}
        disabled={!canExecute}
        className={`w-full py-2.5 px-3 rounded-lg font-sans font-black text-[11px] tracking-wider uppercase flex items-center justify-center gap-2 transition active:scale-95 shadow-md ${
          canExecute
            ? 'bg-emerald-600 hover:bg-emerald-500 text-white shadow-emerald-950/50 cursor-pointer'
            : 'bg-slate-800/60 text-slate-500 border border-slate-700/60 cursor-not-allowed'
        }`}
        title={
          canExecute
            ? 'Execute EEPROM-verified mission atomically on Raspberry Pi 4'
            : 'Requires Live Cloud/Pi Link (<5s) and EEPROM Verified mission before execution'
        }
      >
        <Play className="w-3.5 h-3.5 fill-current" />
        <span>
          {isExecuting ? 'EXECUTING ON PI 4...' : 'AUTHORIZE & EXECUTE MISSION'}
        </span>
      </button>

      {/* Always-On Priority-1 Safety Bar (Enabled whenever linkAlive === true) */}
      <div className="pt-1 border-t border-slate-800 grid grid-cols-3 gap-1.5 font-mono text-[10.5px]">
        <button
          type="button"
          disabled={!cloudState.linkAlive}
          onClick={onEmergencyRTL}
          className="py-2 px-2 rounded-lg font-bold flex items-center justify-center gap-1 transition cursor-pointer bg-amber-950/80 hover:bg-amber-900 border border-amber-500/60 text-amber-200 disabled:opacity-40 disabled:cursor-not-allowed"
          title="Priority-1 Return To Launch (Always active while linkAlive)"
        >
          <RotateCcw className="w-3.5 h-3.5 text-amber-400" />
          <span>RTL</span>
        </button>

        <button
          type="button"
          disabled={!cloudState.linkAlive}
          onClick={() => {
            if (onEmergencyLand) {
              onEmergencyLand();
            } else {
              mavlinkService.sendLand().catch(() => {});
            }
          }}
          className="py-2 px-2 rounded-lg font-bold flex items-center justify-center gap-1 transition cursor-pointer bg-rose-950/80 hover:bg-rose-900 border border-rose-500/60 text-rose-200 disabled:opacity-40 disabled:cursor-not-allowed"
          title="Priority-1 Immediate Vertical LAND"
        >
          <PlaneLanding className="w-3.5 h-3.5 text-rose-400" />
          <span>LAND</span>
        </button>

        <button
          type="button"
          disabled={!cloudState.linkAlive}
          onClick={() => {
            if (onLoiterHold) {
              onLoiterHold();
            } else {
              mavlinkService.setFlightMode('LOITER').catch(() => {});
            }
          }}
          className="py-2 px-2 rounded-lg font-bold flex items-center justify-center gap-1 transition cursor-pointer bg-sky-950/80 hover:bg-sky-900 border border-sky-500/60 text-sky-200 disabled:opacity-40 disabled:cursor-not-allowed"
          title="Priority-1 Position Hold (LOITER)"
        >
          <Pause className="w-3.5 h-3.5 text-sky-400" />
          <span>LOITER</span>
        </button>
      </div>
    </Card>
  );
};

export default ManualMissionControlCard;
