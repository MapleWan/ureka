import { defineConfig } from "vite";
import vue from "@vitejs/plugin-vue";
import UnoCSS from "@unocss/vite";
import { resolve } from "path";

export default defineConfig({
  plugins: [vue(), UnoCSS()],
  resolve: {
    alias: {
      "@": resolve(__dirname, "src"),
    },
  },
  server: {
    host: true,
    port: 5173,
    // 允许内网任意主机名/IP 访问（Vite 安全检查默认会拒绝陌生 Host 头）
    allowedHosts: true,
    proxy: {
      "/api": {
        // 本地开发 → localhost:8000，Docker 内 → backend:8000
        target: process.env.VITE_API_TARGET || "http://localhost:8000",
        changeOrigin: true,
        ws: true,  // 代理 WebSocket 连接（Chat 流式对话需要）
      },
      "/files": {
        // 附件静态资源直链
        target: process.env.VITE_API_TARGET || "http://localhost:8000",
        changeOrigin: true,
      },
    },
  },
});
