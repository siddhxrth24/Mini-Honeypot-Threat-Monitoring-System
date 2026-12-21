import React from 'react';
import { Activity, Globe, ShieldAlert, AlertTriangle, XCircle } from 'lucide-react';

export default function OverviewCards({ stats }) {
  const cards = [
    {
      label: 'Total Login Attempts',
      value: stats?.total_attempts ?? 0,
      icon: Activity,
      accent: 'text-sky-400',
      border: 'border-slate-800',
    },
    {
      label: 'Unique Source IPs',
      value: stats?.unique_ips ?? 0,
      icon: Globe,
      accent: 'text-indigo-400',
      border: 'border-slate-800',
    },
    {
      label: 'Failed Attempts',
      value: stats?.failed_attempts ?? 0,
      icon: XCircle,
      accent: 'text-rose-400',
      border: 'border-slate-800',
    },
    {
      label: 'Suspicious IPs',
      value: stats?.suspicious_ips_count ?? 0,
      icon: AlertTriangle,
      accent: 'text-amber-400',
      border: 'border-amber-500/20',
    },
    {
      label: 'High-Risk Events',
      value: stats?.high_risk_count ?? 0,
      icon: ShieldAlert,
      accent: 'text-red-400',
      border: 'border-red-500/20',
    },
  ];

  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4">
      {cards.map((card) => {
        const Icon = card.icon;
        return (
          <div
            key={card.label}
            className={`bg-slate-900/80 border ${card.border} rounded-xl p-4 shadow-lg`}
          >
            <div className="flex items-center justify-between">
              <span className="text-xs font-medium uppercase tracking-wider text-slate-400">
                {card.label}
              </span>
              <Icon className={`w-4 h-4 ${card.accent}`} />
            </div>
            <div className="mt-2 text-2xl font-bold text-slate-100 tabular-nums">
              {card.value.toLocaleString()}
            </div>
          </div>
        );
      })}
    </div>
  );
}
