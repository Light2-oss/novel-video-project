/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        primary: '#0F172A',
        secondary: '#6366F1',
        accent: '#F472B6',
        surface: '#1E293B',
        'surface-light': '#334155'
      },
      fontFamily: {
        sans: ['Noto Sans SC', 'sans-serif'],
      }
    },
  },
  plugins: [],
}
