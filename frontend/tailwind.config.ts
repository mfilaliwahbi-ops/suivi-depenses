import type { Config } from 'tailwindcss'

export default {
  content: ['./index.html', './src/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: {
        ink:    { DEFAULT: '#1a1a18', 2: '#4a4a45', 3: '#8a8a82', 4: '#c8c8c0' },
        cream:  { DEFAULT: '#f7f5f0', 2: '#efece5', 3: '#e8e4da' },
        sage:   { DEFAULT: '#4a7c59', light: '#eef3eb', mid: '#c8ddc0' },
        rose:   { DEFAULT: '#c25c4a', light: '#f8eeec' },
        amber:  { DEFAULT: '#b07030', light: '#f5eedf' },
        blue:   { DEFAULT: '#3a5f8a', light: '#e8eef5' },
        border: '#dddad2',
      },
      fontFamily: {
        serif: ['"DM Serif Display"', 'Georgia', 'serif'],
        sans:  ['"DM Sans"', 'system-ui', 'sans-serif'],
      },
      borderRadius: { sm: '6px', DEFAULT: '10px', lg: '14px' },
    },
  },
  plugins: [],
} satisfies Config
