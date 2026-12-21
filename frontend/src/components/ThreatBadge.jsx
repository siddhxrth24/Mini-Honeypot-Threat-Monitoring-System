import React from 'react';

const LEVEL_STYLES = {
  'High Risk': 'bg-red-500/15 text-red-400 border-red-500/30',
  Suspicious: 'bg-amber-500/15 text-amber-400 border-amber-500/30',
  Normal: 'bg-emerald-500/15 text-emerald-400 border-emerald-500/30',
};

export default function ThreatBadge({ level }) {
  const style = LEVEL_STYLES[level] || LEVEL_STYLES.Normal;
  return (
    <span
      className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium border ${style}`}
    >
      {level}
    </span>
  );
}
