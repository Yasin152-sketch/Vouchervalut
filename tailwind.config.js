// /** @type {import('tailwindcss').Config} */
// module.exports = {
//   darkMode: "class",
//   content: ["./templates/**/*.html", "./**/templates/**/*.html"],
//   theme: {
//     extend: {
//       fontFamily: {
//         sans: ['"Plus Jakarta Sans"', "sans-serif"],
//         mono: ['"JetBrains Mono"', "monospace"],
//       },
//       colors: {
//         vault: {
//           950: "#08090d",
//           900: "#0f1117",
//           850: "#161922",
//           800: "#1e2230",
//           accent: "#4f46e5",
//           accentHover: "#4338ca",
//         },
//       },
//     },
//   },
//   plugins: [],
// };

/** @type {import('tailwindcss').Config} */
module.exports = {
  darkMode: "class",
  content: ["./templates/**/*.html", "./**/templates/**/*.html"],
  theme: {
    extend: {
      fontFamily: {
        sans: ['"Plus Jakarta Sans"', "sans-serif"],
        mono: ['"JetBrains Mono"', "monospace"],
      },
      colors: {
        vault: {
          950: "#08090d",
          900: "#0f1117",
          850: "#161922",
          800: "#1e2230",
          accent: "#161922",
          accentHover: "#1e2230",
        },
      },
    },
  },
  plugins: [],
};