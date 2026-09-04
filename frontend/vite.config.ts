import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// В разработке запросы /api проксируются на Nginx (docker compose) или на сервисы напрямую
export default defineConfig({
  plugins: [react()],
  server: { proxy: { "/api": "http://localhost:80" } },
});
