import { createRouter, createWebHistory } from "vue-router";
import { useAuthStore } from "@/stores/auth";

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
      component: () => import("@/views/note/NoteListView.vue"),
    },
    {
      path: "/notes/:id",
      name: "note-editor",
      component: () => import("@/views/note/NoteEditorView.vue"),
    },
    {
      path: "/discovery",
      name: "discovery",
      component: () => import("@/views/social/DiscoveryWallView.vue"),
    },
    {
      path: "/graph",
      name: "graph",
      component: () => import("@/views/social/GraphView.vue"),
    },
    {
      path: "/chat",
      name: "chat",
      component: () => import("@/views/social/ChatView.vue"),
    },
    {
      path: "/chat/:sessionId",
      name: "chat-session",
      component: () => import("@/views/social/ChatView.vue"),
    },
    {
      path: "/daily",
      name: "daily",
      component: () => import("@/views/note/DailyNoteView.vue"),
    },
    {
      path: "/daily/:date",
      name: "daily-date",
      component: () => import("@/views/note/DailyNoteView.vue"),
    },
    {
      path: "/tags",
      name: "tags",
      component: () => import("@/views/manage/TagManagerView.vue"),
    },
    {
      path: "/categories",
      name: "categories",
      component: () => import("@/views/manage/CategoryManagerView.vue"),
    },
    {
      path: "/search",
      name: "search",
      component: () => import("@/views/search/SearchResultView.vue"),
    },
    {
      path: "/imports",
      name: "imports",
      component: () => import("@/views/manage/ImportManagerView.vue"),
    },
    {
      path: "/settings",
      name: "settings",
      component: () => import("@/views/manage/SettingsView.vue"),
    },
    {
      path: "/auth/login",
      name: "login",
      component: () => import("@/views/auth/LoginView.vue"),
      meta: { layout: "blank" },
    },
    {
      path: "/auth/register",
      name: "register",
      component: () => import("@/views/auth/RegisterView.vue"),
      meta: { layout: "blank" },
    },
    {
      path: "/:pathMatch(.*)*",
      name: "not-found",
      component: () => import("@/views/error/NotFoundView.vue"),
    },
  ],
});

// ── Navigation Guard ──────────────────────────────────────────────────────

const PUBLIC_ROUTES = ["/auth/login", "/auth/register"];

router.beforeEach(async (to) => {
  // Use Pinia store (must be created after app.use(pinia))
  const auth = useAuthStore();

  // Try to restore session on first navigation
  if (!auth.isAuthenticated && !auth.isRefreshing) {
    await auth.initAuth();
  }

  const isPublic = PUBLIC_ROUTES.includes(to.path);

  if (!auth.isAuthenticated && !isPublic) {
    return { path: "/auth/login", query: { redirect: to.fullPath } };
  }

  if (auth.isAuthenticated && isPublic) {
    return { path: "/notes" };
  }
});

export default router;
