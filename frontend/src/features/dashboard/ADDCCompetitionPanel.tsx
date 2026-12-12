import React, { useEffect, useState } from 'react';
import { fetchWithFallback } from '../../services/apiClient';
import { mavlinkService } from '../../services/mavlinkService';

interface PrepCheckItem {
  ok: boolean;
  detail: string;
}

interface SupervisorStatusResponse {
  ok: boolean;
  readiness?: {
    ready: boolean;
    armed: boolean;
    state: string;
    checks: Record<string, PrepCheckItem>;
  };
  status?: {
    state: string;
    expected_mode: string | null;
    abort_reason: string | null;
    elapsed_s: number;
    hard_rtl_s: number;
    decoded_digits: string | null;
    decoded_raw_payload: string | null;
  };
}

interface RunSummary {
  run_id: string;
  evidence_count: number;
}

interface ADDCCompetitionPanelProps {
  isOpen: boolean;
  onClose: () => void;
}

export const ADDCCompetitionPanel: React.FC<ADDCCompetitionPanelProps> = ({ isOpen, onClose }) => {
  const [supData, setSupData] = useState<SupervisorStatusResponse | null>(null);
  const [prepRemaining, setPrepRemaining] = useState<number>(120);
  const [groundDigits, setGroundDigits] = useState<string>('');
  const [uavFirst, setUavFirst] = useState<boolean>(true);
  const [runs, setRuns] = useState<RunSummary[]>([]);
  const [selectedRunId, setSelectedRunId] = useState<string>('');
  const [replayData, setReplayData] = useState<any | null>(null);
  const [replayIdx, setReplayIdx] = useState<number>(0);
  const [coverageNote, setCoverageNote] = useState<string>('');
  const [actionError, setActionError] = useState<string | null>(null);

  useEffect(() => {
    if (!isOpen) return;
    let cancelled = false;
    const poll = async () => {
      try {
        const res = await fetchWithFallback('/api/supervisor/status');
        if (res.ok && !cancelled) {
          setSupData(await res.json());
        }
      } catch {
        // Ignore transient poll errors while offline
      }
    };
    poll();
    const id = window.setInterval(poll, 500);
    return () => {
      cancelled = true;
      window.clearInterval(id);
    };
  }, [isOpen]);

  useEffect(() => {
    if (!isOpen) return;
    const id = window.setInterval(() => {
      setPrepRemaining((s) => (s > 0 ? s - 1 : 0));
    }, 1000);
    return () => window.clearInterval(id);
  }, [isOpen]);

  useEffect(() => {
    if (!isOpen) return;
    fetchWithFallback('/api/runs')
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => {
        if (d?.runs) {
          setRuns(d.runs);
          if (!selectedRunId && d.runs.length > 0) setSelectedRunId(d.runs[0].run_id);
        }
      })
      .catch(() => {});
  }, [isOpen, selectedRunId]);

  if (!isOpen) return null;

  const readiness = supData?.readiness;
  const status = supData?.status;
  const uavDigits = status?.decoded_digits || '--';
  const cleanGround = groundDigits.replace(/\D/g, '').slice(0, 2).padEnd(2, '-');
  const combinedCode = uavFirst ? `${uavDigits}${cleanGround}` : `${cleanGround}${uavDigits}`;
  const elapsed = status?.elapsed_s || 0;
  const hardRtl = status?.hard_rtl_s || 260;

  const handleStart = async () => {
    setActionError(null);
    try {
      const res = await fetchWithFallback('/api/supervisor/start', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({}),
      });
      const body = await res.json();
      if (!body.ok) setActionError(body.error || 'START rejected');
    } catch (e: any) {
      setActionError(e?.message || 'START failed');
    }
  };

  const handleAbort = async () => {
    await fetchWithFallback('/api/supervisor/abort', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ reason: 'Operator ABORT from ADDC Console' }),
    }).catch(() => {});
  };

  const handlePreviewCoverage = async () => {
    try {
      const res = await fetchWithFallback('/api/navigation/coverage-preview', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({}),
      });
      const data = await res.json();
      setCoverageNote(
        `Lanes: ${data.lane_count} | Spacing: ${data.lane_spacing_m}m | Eff Alt: ${data.effective_alt_m}m | Est: ${data.estimated_time_s}s` +
          (data.warnings?.length ? ` | WARN: ${data.warnings.join('; ')}` : '')
      );
    } catch {
      setCoverageNote('Coverage preview unavailable');
    }
  };

  const handleDownloadWaypoints = async () => {
    const res = await fetchWithFallback('/api/navigation/coverage-download', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({}),
    });
    const text = await res.text();
    const blob = new Blob([text], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'skycon_coverage.waypoints';
    a.click();
    URL.revokeObjectURL(url);
  };

  const handleLoadReplay = async () => {
    if (!selectedRunId) return;
    const res = await fetchWithFallback(`/api/runs/${encodeURIComponent(selectedRunId)}`);
    if (res.ok) {
      const d = await res.json();
      setReplayData(d);
      setReplayIdx(0);
    }
  };

  const replaySample = replayData?.telemetry?.[replayIdx];

  return (
    <div className="fixed inset-0 z-50 bg-black/85 backdrop-blur-sm flex items-center justify-center p-3 overflow-y-auto">
      <div className="bg-[#0D1117] border border-sky-500/60 rounded-xl w-full max-w-5xl text-slate-100 shadow-2xl p-4 space-y-4 max-h-[92vh] overflow-y-auto">
        <div className="flex items-center justify-between border-b border-slate-800 pb-3">
          <div>
            <h2 className="text-lg font-extrabold tracking-wide text-sky-400">
              SKYCON ADDC 2026 — LOCAL-FIRST MISSION CONSOLE
            </h2>
            <p className="text-xs text-amber-400 font-semibold">
              RC TRANSMITTER IS THE PRIMARY EMERGENCY CONTROL — Manual switch takeover immediately aborts autonomy.
            </p>
          </div>
          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={handleAbort}
              className="px-4 py-2 rounded-lg bg-rose-600 hover:bg-rose-500 font-extrabold text-xs tracking-wider cursor-pointer"
            >
              ABORT
            </button>
            <button
              type="button"
              onClick={() => mavlinkService.sendRtl('ADDC Console RTL')}
              className="px-4 py-2 rounded-lg bg-amber-600 hover:bg-amber-500 font-extrabold text-xs tracking-wider cursor-pointer"
            >
              RTL
            </button>
            <button
              type="button"
              onClick={onClose}
              className="px-3 py-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-xs font-bold cursor-pointer"
            >
              CLOSE
            </button>
          </div>
        </div>

        {/* Clocks & State */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-3 text-xs font-mono">
          <div className="p-3 rounded-lg bg-[#161B22] border border-slate-800">
            <div className="text-slate-400">SUPERVISOR STATE</div>
            <div className="text-base font-bold text-sky-400">{status?.state || 'CONNECTING'}</div>
            {status?.abort_reason && <div className="text-rose-400 mt-1">{status.abort_reason}</div>}
          </div>
          <div className="p-3 rounded-lg bg-[#161B22] border border-slate-800">
            <div className="text-slate-400">2-MIN PREP COUNTDOWN</div>
            <div className="text-base font-bold text-emerald-400">
              {Math.floor(prepRemaining / 60)}:{String(prepRemaining % 60).padStart(2, '0')}
            </div>
          </div>
          <div className="p-3 rounded-lg bg-[#161B22] border border-slate-800">
            <div className="text-slate-400">5-MIN MISSION CLOCK (HARD RTL @ {hardRtl}s)</div>
            <div className={`text-base font-bold ${elapsed >= hardRtl ? 'text-rose-400' : 'text-amber-300'}`}>
              {elapsed.toFixed(1)}s / 300s
            </div>
          </div>
        </div>

        {/* PREP Checklist + START */}
        <div className="p-3 rounded-lg bg-[#161B22] border border-slate-800 space-y-2">
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold uppercase tracking-wider text-slate-300">
              Pre-Flight Readiness (PREP)
            </span>
            <button
              type="button"
              disabled={!readiness?.ready}
              onClick={handleStart}
              className={`px-4 py-1.5 rounded-lg text-xs font-extrabold tracking-wider ${
                readiness?.ready
                  ? 'bg-emerald-600 hover:bg-emerald-500 text-white cursor-pointer'
                  : 'bg-slate-800 text-slate-500 cursor-not-allowed'
              }`}
            >
              START MISSION
            </button>
          </div>
          {actionError && <div className="text-xs text-rose-400 font-semibold">{actionError}</div>}
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-2 text-[11px] font-mono">
            {readiness &&
              Object.entries(readiness.checks).map(([k, v]) => (
                <div
                  key={k}
                  className={`p-2 rounded border ${
                    v.ok ? 'border-emerald-600/50 bg-emerald-950/30' : 'border-rose-600/60 bg-rose-950/30'
                  }`}
                >
                  <div className="font-bold uppercase">{k}</div>
                  <div className={v.ok ? 'text-emerald-300' : 'text-rose-300'}>
                    {v.ok ? 'PASS' : 'FAIL'} — {v.detail}
                  </div>
                </div>
              ))}
          </div>
        </div>

        {/* Digits Combiner Panel (Judge Demo) */}
        <div className="p-3 rounded-lg bg-[#161B22] border border-slate-800 space-y-3">
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold uppercase tracking-wider text-slate-300">
              4-Digit Intelligence Lock Combiner
            </span>
            <button
              type="button"
              onClick={() => setUavFirst((v) => !v)}
              className="px-3 py-1 rounded bg-slate-800 hover:bg-slate-700 text-xs font-bold cursor-pointer"
            >
              Order: {uavFirst ? 'UAV + GROUND' : 'GROUND + UAV'} (Swap)
            </button>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 items-center font-mono">
            <div className="p-3 rounded bg-[#0D1117] border border-slate-800 text-center">
              <div className="text-[11px] text-slate-400">UAV QR DIGITS</div>
              <div className="text-3xl font-black text-emerald-400 tracking-widest">{uavDigits}</div>
              <div className="text-[10px] text-slate-500">
                Raw: {status?.decoded_raw_payload || 'none'}
              </div>
            </div>
            <div className="p-3 rounded bg-[#0D1117] border border-slate-800 text-center">
              <div className="text-[11px] text-slate-400">GROUND OPERATIVE DIGITS</div>
              <input
                type="text"
                maxLength={2}
                value={groundDigits}
                onChange={(e) => setGroundDigits(e.target.value.replace(/\D/g, '').slice(0, 2))}
                placeholder="00"
                className="mt-1 w-24 text-center text-2xl font-black bg-slate-900 border border-slate-700 rounded py-1 text-sky-300"
              />
            </div>
            <div className="p-3 rounded bg-sky-950/40 border border-sky-500/60 text-center">
              <div className="text-[11px] text-sky-300">COMBINED LOCK CODE</div>
              <div className="text-3xl font-black text-white tracking-[0.25em]">{combinedCode}</div>
            </div>
          </div>
        </div>

        {/* Coverage Planner + After-Action Report + Replay */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          <div className="p-3 rounded-lg bg-[#161B22] border border-slate-800 space-y-2 text-xs">
            <div className="font-bold uppercase tracking-wider text-slate-300">
              Coverage Search & After-Action Report
            </div>
            <div className="flex flex-wrap gap-2">
              <button
                type="button"
                onClick={handlePreviewCoverage}
                className="px-3 py-1.5 rounded bg-sky-700 hover:bg-sky-600 font-bold cursor-pointer"
              >
                Preview Coverage Pattern
              </button>
              <button
                type="button"
                onClick={handleDownloadWaypoints}
                className="px-3 py-1.5 rounded bg-slate-700 hover:bg-slate-600 font-bold cursor-pointer"
              >
                Download .waypoints
              </button>
              <a
                href="/api/reports/after-action/latest"
                target="_blank"
                rel="noreferrer"
                className="px-3 py-1.5 rounded bg-emerald-700 hover:bg-emerald-600 font-bold inline-block"
              >
                Open After-Action Report
              </a>
            </div>
            {coverageNote && <div className="text-[11px] font-mono text-sky-300">{coverageNote}</div>}
          </div>

          <div className="p-3 rounded-lg bg-[#161B22] border border-slate-800 space-y-2 text-xs">
            <div className="font-bold uppercase tracking-wider text-slate-300">Run Replay Mode</div>
            <div className="flex gap-2">
              <select
                value={selectedRunId}
                onChange={(e) => setSelectedRunId(e.target.value)}
                className="flex-1 bg-slate-900 border border-slate-700 rounded px-2 py-1 text-xs"
              >
                {runs.length === 0 && <option value="">No logged runs yet</option>}
                {runs.map((r) => (
                  <option key={r.run_id} value={r.run_id}>
                    {r.run_id} ({r.evidence_count} evidence)
                  </option>
                ))}
              </select>
              <button
                type="button"
                onClick={handleLoadReplay}
                className="px-3 py-1 rounded bg-slate-700 hover:bg-slate-600 font-bold cursor-pointer"
              >
                Load Run
              </button>
            </div>
            {replayData?.telemetry?.length > 0 && (
              <div className="space-y-1 font-mono text-[11px]">
                <input
                  type="range"
                  min={0}
                  max={replayData.telemetry.length - 1}
                  value={replayIdx}
                  onChange={(e) => setReplayIdx(Number(e.target.value))}
                  className="w-full"
                />
                {replaySample && (
                  <div className="text-slate-300">
                    Sample {replayIdx + 1}/{replayData.telemetry.length}: Mode={replaySample.mode} | Alt=
                    {replaySample.relative_alt}m | Spd={replaySample.ground_speed}m/s
                  </div>
                )}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
