import { createRouter, createWebHistory } from "vue-router";

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: "/",
      redirect: "/notes",
    },
    {
      path: "/notes",
      name: "notes",
      component: () => import("@/views/NoteListView.vue"),
    },
    {
      path: "/notes/:id",
      name: "note-editor",
      component: () => import("@/views/NoteEditorView.vue"),
    },
    {
      path: "/discovery",
      name: "discovery",
      component: () => import("@/views/DiscoveryWallView.vue"),
    },
    {
      path: "/graph",
      name: "graph",
      component: () => import("@/views/GraphView.vue"),
    },
    {
      path: "/chat",
      name: "chat",
      component: () => import("@/views/ChatView.vue"),
    },
    {
      path: "/chat/:sessionId",
      name: "chat-session",
      component: () => import("@/views/ChatView.vue"),
    },
    {
      path: "/daily",
      name: "daily",
      component: () => import("@/views/DailyNoteView.vue"),
    },
    {
      path: "/daily/:date",
      name: "daily-date",
      component: () => import("@/views/DailyNoteView.vue"),
    },
    {
      path: "/tags",
      name: "tags",
      component: () => import("@/views/TagManagerView.vue"),
    },
    {
      path: "/categories",
      name: "categories",
      component: () => import("@/views/CategoryManagerView.vue"),
    },
    {
      path: "/imports",
      name: "imports",
      component: () => import("@/views/ImportManagerView.vue"),
    },
    {
      path: "/settings",
      name: "settings",
      component: () => import("@/views/SettingsView.vue"),
    },
    {
      path: "/auth/login",
      name: "login",
      component: () => import("@/views/LoginView.vue"),
    },
    {
      path: "/auth/register",
      name: "register",
      component: () => import("@/views/RegisterView.vue"),
    },
    {
      path: "/:pathMatch(.*)*",
      name: "not-found",
      component: () => import("@/views/NotFoundView.vue"),
    },
  ],
});

export default router;
