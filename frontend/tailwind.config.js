/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        canvas: '#EDF1D6',
        paper: '#F8FAEC',
        line: '#C9D5B2',
        ink: { DEFAULT: '#26301F', 2: '#40513B', 3: '#6E7B64' },
        brand: {
          50: '#EDF1D6',
          100: '#D7E3C4',
          200: '#C9D5B2',
          300: '#9DC08B',
          400: '#7FA973',
          500: '#609966',
          600: '#537F55',
          700: '#40513B',
          800: '#35422F',
          900: '#2F3D2C',
        },
        surface: { canvas: '#EDF1D6', card: '#F8FAEC', border: '#C9D5B2', hover: '#E3E9CF' },
      },
      fontFamily: {
        serif: ['Instrument Serif', 'Georgia', 'serif'],
        sans: ['Inter', 'system-ui', '-apple-system', 'Segoe UI', 'Roboto', 'sans-serif'],
        mono: ['JetBrains Mono', 'ui-monospace', 'monospace'],
      },
      borderRadius: { lg2: '28px' },
    },
  },
  plugins: [],
};