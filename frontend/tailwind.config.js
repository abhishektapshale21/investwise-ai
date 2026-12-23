/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        brand: {
          50: '#eefcf5',
          100: '#d6f7e6',
          200: '#adefce',
          300: '#78e0ae',
          400: '#42c98b',
          500: '#20ab6d',
          600: '#148a58',
          700: '#126e48',
          800: '#12573b',
          900: '#0f4832',
          950: '#07281b',
        },
        ink: {
          900: '#0b1220',
          800: '#111a2e',
          700: '#182543',
        },
      },
      fontFamily: {
        sans: ['Inter', 'ui-sans-serif', 'system-ui', 'sans-serif'],
      },
      boxShadow: {
        card: '0 1px 2px rgba(16, 24, 40, 0.06), 0 1px 3px rgba(16, 24, 40, 0.1)',
      },
    },
  },
  plugins: [],
}
