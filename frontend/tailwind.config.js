/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        shield: {
          bg: "#0B1120",
          surface: "#111827",
          card: "#162032",
          border: "#24324A",
          accent: "#38BDF8",
          indigo: "#818CF8",
        },
      },
    },
  },
  plugins: [],
};
