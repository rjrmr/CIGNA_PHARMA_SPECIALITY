import type { Config } from 'tailwindcss'

export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        primary: { 50: '#eff6ff', 100: '#dbeafe', 200: '#bfdbfe', 300: '#93c5fd', 400: '#60a5fa', 500: '#3b82f6', 600: '#2563eb', 700: '#1d4ed8', 800: '#1e40af', 900: '#1e3a8a' },
        accent: { 400: '#a78bfa', 500: '#8b5cf6', 600: '#7c3aed' },
        surface: { 800: '#1e1b2e', 900: '#0f0d1a' },
      },
      backdropBlur: { glass: '16px' },
      animation: {
        'pulse-glow': 'pulse-glow 2s ease-in-out infinite',
        'flow-line': 'flow-line 1.5s linear infinite',
      },
      keyframes: {
        'pulse-glow': { '0%, 100%': { boxShadow: '0 0 5px rgba(59,130,246,0.5)' }, '50%': { boxShadow: '0 0 20px rgba(59,130,246,0.8)' } },
        'flow-line': { '0%': { strokeDashoffset: '20' }, '100%': { strokeDashoffset: '0' } },
      },
    },
  },
  plugins: [],
} satisfies Config
