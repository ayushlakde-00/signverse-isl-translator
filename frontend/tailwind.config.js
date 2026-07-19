/** @type {import('tailwindcss').Config} */
export default {
  darkMode: 'class',
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      colors: {
        brand: {
          50: '#eef4ff', 100: '#dbe7fe', 200: '#bed0fd', 300: '#90aefc',
          400: '#5983f8', 500: '#3660f0', 600: '#2543e4', 700: '#1f36cc',
          800: '#1f30a5', 900: '#1e2d82',
        },
      },
    },
  },
  plugins: [],
};
