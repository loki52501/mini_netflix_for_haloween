/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        halloween: {
          orange: '#FF6B35',
          dark: '#2C1810',
          purple: '#8B5CF6',
          green: '#10B981',
          red: '#EF4444',
          yellow: '#F59E0B',
          gray: '#6B7280',
          'dark-gray': '#374151',
        },
        spooky: {
          black: '#0F0F0F',
          'dark-gray': '#1F2937',
          'dark-purple': '#4C1D95',
          'blood-red': '#DC2626',
          'pumpkin': '#EA580C',
        }
      },
      fontFamily: {
        'spooky': ['Creepster', 'cursive'],
        'halloween': ['Nosifer', 'cursive'],
      },
      animation: {
        'float': 'float 3s ease-in-out infinite',
        'glow': 'glow 2s ease-in-out infinite alternate',
        'pulse-slow': 'pulse 3s cubic-bezier(0.4, 0, 0.6, 1) infinite',
      },
      keyframes: {
        float: {
          '0%, 100%': { transform: 'translateY(0px)' },
          '50%': { transform: 'translateY(-10px)' },
        },
        glow: {
          '0%': { boxShadow: '0 0 5px #FF6B35, 0 0 10px #FF6B35, 0 0 15px #FF6B35' },
          '100%': { boxShadow: '0 0 10px #FF6B35, 0 0 20px #FF6B35, 0 0 30px #FF6B35' },
        }
      },
      backgroundImage: {
        'halloween-gradient': 'linear-gradient(135deg, #2C1810 0%, #4C1D95 50%, #0F0F0F 100%)',
        'spooky-gradient': 'linear-gradient(45deg, #0F0F0F 0%, #2C1810 25%, #4C1D95 50%, #2C1810 75%, #0F0F0F 100%)',
      }
    },
  },
  plugins: [],
}
