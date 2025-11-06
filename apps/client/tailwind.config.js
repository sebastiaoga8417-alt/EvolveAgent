/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{vue,js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        neon: {
          blue: '#00D9FF',
          purple: '#B026FF',
          green: '#39FF14',
          pink: '#FF10F0',
        }
      }
    },
  },
  plugins: [],
}
