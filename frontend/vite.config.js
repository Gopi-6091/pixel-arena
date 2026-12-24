import react from "@vitejs/plugin-react";
export default {
  plugins: [react()],
  server: {
    strictPort: true,
    proxy: { "/api": process.env.PIXEL_API || "http://127.0.0.1:8000" },
  },
};
