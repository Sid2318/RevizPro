import React, { useId } from 'react';

// algoura mark: "algo" (an ascending node path) + "aura" (the ring + gradient).
export default function Logo({ size = 28, className = 'logo' }) {
  const uid = useId();
  const g = `alg-grad-${uid}`;
  return (
    <svg
      className={className}
      width={size}
      height={size}
      viewBox="0 0 48 48"
      role="img"
      aria-label="RevizPro logo"
      xmlns="http://www.w3.org/2000/svg"
    >
      <defs>
        <linearGradient id={g} x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stopColor="#6366f1" />
          <stop offset="1" stopColor="#14b8a6" />
        </linearGradient>
      </defs>
      <rect x="2" y="2" width="44" height="44" rx="12" fill={`url(#${g})`} />
      {/* aura */}
      <circle cx="24" cy="24" r="13" fill="none" stroke="#fff" strokeOpacity="0.25" strokeWidth="2" />
      {/* ascending algorithm path */}
      <path
        d="M13 32 L21 24 L27 28 L35 16"
        fill="none"
        stroke="#fff"
        strokeWidth="2.6"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
      {/* nodes */}
      <circle cx="13" cy="32" r="3" fill="#fff" />
      <circle cx="21" cy="24" r="3" fill="#fff" />
      <circle cx="27" cy="28" r="3" fill="#fff" />
      <circle cx="35" cy="16" r="3.4" fill="#fff" />
    </svg>
  );
}
