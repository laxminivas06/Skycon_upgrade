import React, { useEffect, useMemo, useState } from 'react';
import {
  AlertOctagon,
  AlertTriangle,
  ArrowUpDown,
  CheckCircle2,
  Download,
  Info,
  LogOut,
  Pause,
  Play,
  RefreshCw,
  Search,
  ShieldAlert,
  Trash2
} from 'lucide-react';
import {
  errorMonitorService,
  ErrorMonitorEntry,
  ErrorSeverity,
  ErrorSource
} from '../../services/errorMonitorService';

interface ErrorMonitorPanelProps {
  onLogout: () => void;
}

type SortOption = 'NEWEST' | 'OLDEST' | 'SEVERITY' | 'FREQUENCY' | 'SOURCE';

const SEVERITY_RANK: Record<ErrorSeverity, number> = {
  CRITICAL: 4,
  ERROR: 3,
  WARNING: 2,
  INFO: 1
};

const SOURCES: ('ALL' | ErrorSource)[] = [
  'ALL',
  'PIXHAWK',
  'GCS_MISSION',
  'GEOFENCE',
  'VISION',
  'BATTERY',
  'COMMUNICATION',
  'RUNTIME',
  'BACKEND'
];

export const ErrorMonitorPanel: React.FC<ErrorMonitorPanelProps> = ({ onLogout }) => {
  const [entries, setEntries] = useState<ErrorMonitorEntry[]>(() => errorMonitorService.getEntries());
  const [isPaused, setIsPaused] = useState<boolean>(() => errorMonitorService.isPaused());
  const [severityFilter, setSeverityFilter] = useState<'ALL' | ErrorSeverity>('ALL');
  const [sourceFilter, setSourceFilter] = useState<'ALL' | ErrorSource>('ALL');
  const [sortBy, setSortBy] = useState<SortOption>('NEWEST');
  const [searchQuery, setSearchQuery] = useState<string>('');
  const [hideResolved, setHideResolved] = useState<boolean>(false);
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [diagStatus, setDiagStatus] = useState<string | null>(null);
  const [isCheckingBackend, setIsCheckingBackend] = useState<boolean>(false);

  useEffect(() => {
    const unsub = errorMonitorService.subscribe((list) => {
      setEntries(list);
      setIsPaused(errorMonitorService.isPaused());
    });
    return () => unsub();
  }, []);

  const counts = useMemo(() => {
    const c = { CRITICAL: 0, ERROR: 0, WARNING: 0, INFO: 0, UNRESOLVED: 0 };
    for (const e of entries) {
      c[e.severity]++;
      if (!e.resolved) c.UNRESOLVED++;
    }
    return c;
  }, [entries]);

  const filteredAndSorted = useMemo(() => {
    const q = searchQuery.trim().toLowerCase();
    const list = entries.filter((e) => {
      if (hideResolved && e.resolved) return false;
      if (severityFilter !== 'ALL' && e.severity !== severityFilter) return false;
      if (sourceFilter !== 'ALL' && e.source !== sourceFilter) return false;
      if (q) {
        const hay = `${e.title} ${e.message} ${e.source} ${e.actionHint || ''} ${e.details || ''}`.toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });

    list.sort((a, b) => {
      switch (sortBy) {
        case 'OLDEST':
          return a.timestamp - b.timestamp;
        case 'SEVERITY': {
          const diff = SEVERITY_RANK[b.severity] - SEVERITY_RANK[a.severity];
          return diff !== 0 ? diff : b.timestamp - a.timestamp;
        }
        case 'FREQUENCY': {
          const diff = b.count - a.count;
          return diff !== 0 ? diff : b.timestamp - a.timestamp;
        }
        case 'SOURCE': {
          const cmp = a.source.localeCompare(b.source);
          return cmp !== 0 ? cmp : b.timestamp - a.timestamp;
        }
        case 'NEWEST':
        default:
          return b.timestamp - a.timestamp;
      }
    });

    return list;
  }, [entries, hideResolved, severityFilter, sourceFilter, sortBy, searchQuery]);

  const selectedEntry = useMemo(
    () => filteredAndSorted.find((e) => e.id === selectedId) || filteredAndSorted[0] || null,
    [filteredAndSorted, selectedId]
  );

  const handleTogglePause = () => {
    errorMonitorService.setPaused(!isPaused);
  };

  const handleRunBackendCheck = async () => {
    setIsCheckingBackend(true);
    setDiagStatus('Probing backend & hardware...');
    const res = await errorMonitorService.runBackendDiagnostics();
    setDiagStatus(res.summary);
    setIsCheckingBackend(false);
  };

  const handleExportJson = () => {
    const blob = new Blob([JSON.stringify(filteredAndSorted, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `skycon-errors-${new Date().toISOString().replace(/[:.]/g, '-')}.json`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const formatTime = (ts: number) => {
    const d = new Date(ts);
    return `${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}:${String(d.getSeconds()).padStart(2, '0')}`;
  };

  const getSeverityBadge = (sev: ErrorSeverity) => {
    switch (sev) {
      case 'CRITICAL':
        return 'bg-rose-500/20 text-rose-300 border-rose-500/60';
      case 'ERROR':
        return 'bg-red-500/20 text-red-300 border-red-500/50';
      case 'WARNING':
        return 'bg-amber-500/20 text-amber-300 border-amber-500/50';
      case 'INFO':
      default:
        return 'bg-sky-500/20 text-sky-300 border-sky-500/50';
    }
  };

  const getSeverityIcon = (sev: ErrorSeverity) => {
    if (sev === 'CRITICAL' || sev === 'ERROR') return <AlertOctagon className="w-4 h-4 shrink-0" />;
    if (sev === 'WARNING') return <AlertTriangle className="w-4 h-4 shrink-0" />;
    return <Info className="w-4 h-4 shrink-0" />;
  };

  return (
    <div className="h-[100dvh] w-full bg-sae-dark text-slate-100 flex flex-col font-sans select-none overflow-hidden">
      {/* Top Bar */}
      <header className="h-14 px-3 sm:px-5 bg-[#0c1322] border-b border-slate-800 flex items-center justify-between gap-2 shrink-0">
        <div className="flex items-center gap-3 min-w-0">
          <div className="w-9 h-9 rounded-lg bg-rose-950/70 border border-rose-500/50 flex items-center justify-center text-rose-400 shrink-0">
            <ShieldAlert className="w-5 h-5" />
          </div>
          <div className="min-w-0">
            <div className="flex items-center gap-2">
              <h1 className="font-orbitron font-black text-sm sm:text-base tracking-wider text-white truncate">
                LIVE ERROR MONITOR
              </h1>
              <span
                className={`px-2 py-0.5 rounded-full text-[10px] font-mono font-bold border flex items-center gap-1.5 ${
                  isPaused
                    ? 'bg-amber-950/60 text-amber-300 border-amber-500/50'
                    : 'bg-emerald-950/60 text-emerald-300 border-emerald-500/50'
                }`}
              >
                <span className={`w-1.5 h-1.5 rounded-full ${isPaused ? 'bg-amber-400' : 'bg-emerald-400 animate-ping'}`} />
                {isPaused ? 'PAUSED' : 'LIVE'}
              </span>
            </div>
            <p className="text-[11px] font-mono text-slate-400 truncate">
              {diagStatus || 'Monitoring Pixhawk, Geofence, Vision, Runtime & Backend Issues'}
            </p>
          </div>
        </div>

        <div className="flex items-center gap-1.5 sm:gap-2 shrink-0">
          <button
            type="button"
            onClick={handleRunBackendCheck}
            disabled={isCheckingBackend}
            className="px-2.5 py-1.5 rounded-lg bg-slate-900 hover:bg-slate-800 border border-slate-700 text-xs font-mono text-sky-300 flex items-center gap-1.5 cursor-pointer disabled:opacity-50"
            title="Probe backend /health and /api/diagnostics/hardware"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${isCheckingBackend ? 'animate-spin' : ''}`} />
            <span className="hidden md:inline">Probe Backend</span>
          </button>

          <button
            type="button"
            onClick={handleTogglePause}
            className="px-2.5 py-1.5 rounded-lg bg-slate-900 hover:bg-slate-800 border border-slate-700 text-xs font-mono text-slate-200 flex items-center gap-1.5 cursor-pointer"
          >
            {isPaused ? <Play className="w-3.5 h-3.5 text-emerald-400" /> : <Pause className="w-3.5 h-3.5 text-amber-400" />}
            <span className="hidden sm:inline">{isPaused ? 'Resume' : 'Pause'}</span>
          </button>

          <button
            type="button"
            onClick={handleExportJson}
            className="px-2.5 py-1.5 rounded-lg bg-slate-900 hover:bg-slate-800 border border-slate-700 text-xs font-mono text-slate-200 flex items-center gap-1.5 cursor-pointer"
            title="Export filtered issues as JSON"
          >
            <Download className="w-3.5 h-3.5" />
            <span className="hidden md:inline">Export</span>
          </button>

          <button
            type="button"
            onClick={() => errorMonitorService.clearAll()}
            className="px-2.5 py-1.5 rounded-lg bg-slate-900 hover:bg-rose-950/60 border border-slate-700 hover:border-rose-500/50 text-xs font-mono text-slate-300 hover:text-rose-300 flex items-center gap-1.5 cursor-pointer"
            title="Clear all logged issues"
          >
            <Trash2 className="w-3.5 h-3.5" />
            <span className="hidden md:inline">Clear</span>
          </button>

          <button
            type="button"
            onClick={onLogout}
            className="px-2.5 py-1.5 rounded-lg bg-slate-900 hover:bg-slate-800 border border-slate-700 text-xs font-mono text-slate-300 flex items-center gap-1.5 cursor-pointer"
            title="Switch Role / Back to Portal"
          >
            <LogOut className="w-3.5 h-3.5" />
            <span className="hidden sm:inline">Switch Role</span>
          </button>
        </div>
      </header>

      {/* Summary KPI Bar */}
      <div className="px-3 sm:px-5 py-2.5 bg-[#090d16] border-b border-slate-800/80 grid grid-cols-2 sm:grid-cols-5 gap-2 shrink-0">
        {(
          [
            { key: 'ALL', label: 'TOTAL / UNRESOLVED', val: `${entries.length} / ${counts.UNRESOLVED}`, cls: 'border-slate-700 text-slate-200' },
            { key: 'CRITICAL', label: 'CRITICAL', val: counts.CRITICAL, cls: 'border-rose-500/50 text-rose-300 bg-rose-950/25' },
            { key: 'ERROR', label: 'ERRORS', val: counts.ERROR, cls: 'border-red-500/40 text-red-300 bg-red-950/20' },
            { key: 'WARNING', label: 'WARNINGS', val: counts.WARNING, cls: 'border-amber-500/40 text-amber-300 bg-amber-950/20' },
            { key: 'INFO', label: 'INFO', val: counts.INFO, cls: 'border-sky-500/40 text-sky-300 bg-sky-950/20' }
          ] as const
        ).map((card) => {
          const active = severityFilter === card.key;
          return (
            <button
              key={card.key}
              type="button"
              onClick={() => setSeverityFilter(card.key)}
              className={`px-3 py-2 rounded-lg border text-left transition cursor-pointer ${card.cls} ${
                active ? 'ring-2 ring-sky-400/70' : 'opacity-85 hover:opacity-100'
              }`}
            >
              <div className="text-[10px] font-mono text-slate-400">{card.label}</div>
              <div className="text-base font-mono font-black">{card.val}</div>
            </button>
          );
        })}
      </div>

      {/* Filter & Sort Controls */}
      <div className="px-3 sm:px-5 py-2 bg-[#0c1322]/70 border-b border-slate-800 flex flex-wrap items-center gap-2 shrink-0">
        <div className="relative flex-1 min-w-[200px]">
          <Search className="w-3.5 h-3.5 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2 pointer-events-none" />
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Search errors, messages, hints..."
            className="w-full bg-slate-950 border border-slate-800 rounded-lg pl-8 pr-3 py-1.5 text-xs font-mono text-slate-200 placeholder:text-slate-500 focus:outline-none focus:border-sky-500"
          />
        </div>

        <select
          value={sourceFilter}
          onChange={(e) => setSourceFilter(e.target.value as 'ALL' | ErrorSource)}
          className="bg-slate-950 border border-slate-800 rounded-lg px-2.5 py-1.5 text-xs font-mono text-slate-200 focus:outline-none focus:border-sky-500"
          aria-label="Filter by source"
        >
          {SOURCES.map((src) => (
            <option key={src} value={src}>
              Source: {src}
            </option>
          ))}
        </select>

        <div className="flex items-center gap-1 bg-slate-950 border border-slate-800 rounded-lg px-2.5 py-1.5">
          <ArrowUpDown className="w-3.5 h-3.5 text-slate-400" />
          <select
            value={sortBy}
            onChange={(e) => setSortBy(e.target.value as SortOption)}
            className="bg-transparent text-xs font-mono text-slate-200 focus:outline-none"
            aria-label="Sort issues"
          >
            <option value="NEWEST" className="bg-slate-950">Sort: Newest First</option>
            <option value="OLDEST" className="bg-slate-950">Sort: Oldest First</option>
            <option value="SEVERITY" className="bg-slate-950">Sort: Severity (High → Low)</option>
            <option value="FREQUENCY" className="bg-slate-950">Sort: Most Frequent</option>
            <option value="SOURCE" className="bg-slate-950">Sort: Source (A → Z)</option>
          </select>
        </div>

        <label className="flex items-center gap-1.5 text-xs font-mono text-slate-300 cursor-pointer px-2">
          <input
            type="checkbox"
            checked={hideResolved}
            onChange={(e) => setHideResolved(e.target.checked)}
            className="accent-emerald-500"
          />
          Hide Resolved
        </label>
      </div>

      {/* Main Split View: Issue Stream + Inspector */}
      <div className="flex-1 min-h-0 flex flex-col lg:flex-row overflow-hidden">
        {/* Issue List */}
        <div className="flex-1 overflow-y-auto p-3 sm:p-4 space-y-2">
          {filteredAndSorted.length === 0 ? (
            <div className="h-full min-h-[220px] flex flex-col items-center justify-center text-center text-slate-500 font-mono text-xs gap-2">
              <CheckCircle2 className="w-8 h-8 text-emerald-500/60" />
              <p className="text-sm text-slate-300 font-bold">No matching issues detected</p>
              <p>Live monitoring is active. Any runtime, Pixhawk, geofence, or vision errors will appear here.</p>
            </div>
          ) : (
            filteredAndSorted.map((item) => {
              const isSelected = selectedEntry?.id === item.id;
              return (
                <div
                  key={item.id}
                  onClick={() => setSelectedId(item.id)}
                  className={`p-3 rounded-xl border transition cursor-pointer ${
                    isSelected
                      ? 'bg-[#111b2e] border-sky-500/70 shadow-lg'
                      : 'bg-[#0c1322]/90 border-slate-800 hover:border-slate-700'
                  } ${item.resolved ? 'opacity-55' : ''}`}
                >
                  <div className="flex items-start justify-between gap-2">
                    <div className="flex items-center flex-wrap gap-1.5 min-w-0">
                      <span className={`px-2 py-0.5 rounded text-[10px] font-mono font-bold border flex items-center gap-1 ${getSeverityBadge(item.severity)}`}>
                        {getSeverityIcon(item.severity)}
                        {item.severity}
                      </span>
                      <span className="px-2 py-0.5 rounded bg-slate-900 border border-slate-700 text-[10px] font-mono text-slate-300">
                        {item.source}
                      </span>
                      {item.count > 1 && (
                        <span className="px-1.5 py-0.5 rounded bg-amber-500/20 border border-amber-500/40 text-[10px] font-mono font-bold text-amber-300">
                          ×{item.count}
                        </span>
                      )}
                      <span className="text-[11px] font-mono font-bold text-white truncate">
                        {item.title}
                      </span>
                    </div>

                    <div className="flex items-center gap-2 shrink-0">
                      <span className="text-[10px] font-mono text-slate-400">
                        {formatTime(item.timestamp)}
                      </span>
                      <button
                        type="button"
                        onClick={(e) => {
                          e.stopPropagation();
                          errorMonitorService.toggleResolved(item.id);
                        }}
                        className={`px-2 py-0.5 rounded text-[10px] font-mono border cursor-pointer ${
                          item.resolved
                            ? 'bg-emerald-950/60 border-emerald-500/50 text-emerald-300'
                            : 'bg-slate-900 border-slate-700 text-slate-300 hover:text-white'
                        }`}
                      >
                        {item.resolved ? 'Resolved' : 'Resolve'}
                      </button>
                    </div>
                  </div>

                  <p className="mt-1.5 text-xs font-mono text-slate-300 break-words line-clamp-2">
                    {item.message}
                  </p>
                </div>
              );
            })
          )}
        </div>

        {/* Issue Inspector Sidebar */}
        <aside className="w-full lg:w-[380px] xl:w-[420px] border-t lg:border-t-0 lg:border-l border-slate-800 bg-[#090d16] p-4 overflow-y-auto shrink-0">
          <h2 className="text-xs font-orbitron font-bold uppercase tracking-wider text-slate-400 mb-3">
            Issue Inspector
          </h2>
          {selectedEntry ? (
            <div className="space-y-3 font-mono text-xs">
              <div className="flex items-center gap-2 flex-wrap">
                <span className={`px-2 py-0.5 rounded text-[10px] font-bold border flex items-center gap-1 ${getSeverityBadge(selectedEntry.severity)}`}>
                  {getSeverityIcon(selectedEntry.severity)}
                  {selectedEntry.severity}
                </span>
                <span className="px-2 py-0.5 rounded bg-slate-900 border border-slate-700 text-[10px] text-slate-300">
                  {selectedEntry.source}
                </span>
                <span className="text-[10px] text-slate-400">
                  {new Date(selectedEntry.timestamp).toLocaleString()}
                </span>
              </div>

              <div>
                <div className="text-[10px] text-slate-500 uppercase">Title</div>
                <div className="text-sm font-bold text-white mt-0.5">{selectedEntry.title}</div>
              </div>

              <div>
                <div className="text-[10px] text-slate-500 uppercase">Message</div>
                <div className="mt-1 p-2.5 rounded-lg bg-slate-950 border border-slate-800 text-slate-200 break-words whitespace-pre-wrap">
                  {selectedEntry.message}
                </div>
              </div>

              {selectedEntry.actionHint && (
                <div>
                  <div className="text-[10px] text-emerald-400 uppercase font-bold">Recommended Action</div>
                  <div className="mt-1 p-2.5 rounded-lg bg-emerald-950/30 border border-emerald-500/40 text-emerald-200 break-words">
                    {selectedEntry.actionHint}
                  </div>
                </div>
              )}

              {selectedEntry.details && (
                <div>
                  <div className="text-[10px] text-slate-500 uppercase">Stack / Location</div>
                  <pre className="mt-1 p-2.5 rounded-lg bg-slate-950 border border-slate-800 text-[11px] text-slate-400 overflow-x-auto whitespace-pre-wrap break-all">
                    {selectedEntry.details}
                  </pre>
                </div>
              )}
            </div>
          ) : (
            <p className="text-xs font-mono text-slate-500">
              Select an issue from the list to inspect details and recommended remedies.
            </p>
          )}
        </aside>
      </div>
    </div>
  );
};

