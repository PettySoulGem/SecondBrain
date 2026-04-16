/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ["./app/**/*.{ts,tsx}", "./src/**/*.{ts,tsx}"],
  presets: [require("nativewind/preset")],
  theme: {
    extend: {
      colors: {
        brand: {
          DEFAULT: "#F59E0B",
          dark: "#B45309",
        },
        status: {
          unvisited: "#6B7280",
          noAnswer: "#F59E0B",
          contacted: "#3B82F6",
          appointment: "#10B981",
          notInterested: "#EF4444",
          badFit: "#4B5563",
        },
      },
    },
  },
  plugins: [],
};
