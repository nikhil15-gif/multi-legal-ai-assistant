/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  darkMode: 'class',
  theme: {
    extend: {
      fontFamily: {
        serif: ['"Playfair Display"', 'Georgia', 'Cambria', 'serif'],
        editorial: ['"Newsreader"', '"Playfair Display"', 'Georgia', 'serif'],
        cinzel: ['"Cinzel"', 'serif'],
        sans: ['"Plus Jakarta Sans"', 'Inter', 'system-ui', '-apple-system', 'sans-serif'],
      },
      colors: {
        parchment: {
          50: '#FDFCF9',
          100: '#FAF7F2',
          200: '#F3EFE6',
          300: '#E8E1D3',
          400: '#D6CBB8',
        },
        ink: {
          900: '#14171F',
          950: '#0C0E14',
        },
        goldAccent: {
          300: '#F3D289',
          400: '#E0B555',
          500: '#C59B27',
          600: '#A47B16',
          700: '#7E5B09',
        },
        legal: {
          50: '#f0f5fa',
          100: '#e1ecf5',
          200: '#c3d9eb',
          300: '#95bedc',
          400: '#609dc9',
          500: '#3c81b2',
          600: '#2c6694',
          700: '#245277',
          800: '#1b3b57',
          900: '#0f2438',
          950: '#07131f'
        },
        tealAccent: {
          500: '#0D9488',
          600: '#0F766E'
        }
      }
    },
  },
  plugins: [],
}
