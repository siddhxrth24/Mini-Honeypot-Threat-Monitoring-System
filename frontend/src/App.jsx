import React, { useCallback, useEffect, useState } from 'react';
import { Shield } from 'lucide-react';
import {
  fetchEvents,
  fetchStats,
  fetchSuspiciousIPs,
  fetchTrends,
} from './services/api';
import OverviewCards from './components/OverviewCards';
import AttackCharts from './components/AttackCharts';
import SimulationPanel from './components/SimulationPanel';
import LiveActivityTable from './components/LiveActivityTable';
import SuspiciousIPTable from './components/SuspiciousIPTable';
import EventInvestigation from './components/EventInvestigation';
import IPDetailModal from './components/IPDetailModal';

export default function App() {
  const [stats, setStats] = useState(null);
  const [trends, setTrends] = useState(null);
  const [liveEvents, setLiveEvents] = useState([]);
  const [suspiciousIPs, setSuspiciousIPs] = useState([]);
  const [pollIntervalMs, setPollIntervalMs] = useState(5000);
  const [selectedIP, setSelectedIP] = useState(null);
  const [refreshKey, setRefreshKey] = useState(0);
  const [apiError, setApiError] = useState(null);

  const loadDashboardData = useCallback(async () => {
    try {
      const [statsData, trendsData, eventsData, suspData] = await Promise.all([
        fetchStats(),
        fetchTrends(),
        fetchEvents({ limit: 20 }),
        fetchSuspiciousIPs(),
      ]);
      setStats(statsData);
      setTrends(trendsData);
      setLiveEvents(eventsData.events || []);
      setSuspiciousIPs(suspData || []);
      setApiError(null);
    } catch (err) {
      setApiError('Unable to reach backend API. Ensure FastAPI is running on port 8000.');
    }
  }, []);

  useEffect(() => {
    loadDashboardData();
    const timer = setInterval(loadDashboardData, pollIntervalMs);
    return () => clearInterval(timer);
  }, [loadDashboardData, pollIntervalMs]);

  const handleSimulated = () => {
    loadDashboardData();
    setRefreshKey((k) => k + 1);
  };

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100">
      <header className="border-b border-slate-800/80 bg-slate-900/60 backdrop-blur sticky top-0 z-30">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="p-2 rounded-lg bg-sky-500/10 border border-sky-500/20">
              <Shield className="w-5 h-5 text-sky-400" />
            </div>
            <div>
              <h1 className="text-base sm:text-lg font-bold tracking-tight text-slate-100">
                Mini Honeypot & Threat Monitoring System
              </h1>
              <p className="text-xs text-slate-400">
                Simulated SSH Honeypot Telemetry & SOC Analytics
              </p>
            </div>
          </div>
          <span className="text-xs px-2.5 py-1 rounded-full bg-slate-800 text-slate-300 border border-slate-700">
            Local Simulation Mode
          </span>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 py-6 space-y-6">
        {apiError && (
          <div className="bg-red-500/10 border border-red-500/30 text-red-300 text-xs rounded-xl px-4 py-3">
            {apiError}
          </div>
        )}

        <OverviewCards stats={stats} />
        <SimulationPanel onSimulated={handleSimulated} />
        <AttackCharts trends={trends} />
        <LiveActivityTable
          events={liveEvents}
          pollIntervalMs={pollIntervalMs}
          onPollIntervalChange={setPollIntervalMs}
          onSelectIP={setSelectedIP}
        />
        <SuspiciousIPTable
          suspiciousIPs={suspiciousIPs}
          onSelectIP={setSelectedIP}
        />
        <EventInvestigation refreshKey={refreshKey} onSelectIP={setSelectedIP} />
      </main>

      <IPDetailModal ipAddress={selectedIP} onClose={() => setSelectedIP(null)} />
    </div>
  );
}
