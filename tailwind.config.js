module.exports = {
  theme: {
    extend: {
      keyframes: {
        openBar: {
          '0%': { transform: 'scaleX(0)' },
          '100%': { transform: 'scaleX(1)' },
        },
      },
      animation: {
        openBar: 'openBar 1s ease-out forwards',
      },
    },
  },
};