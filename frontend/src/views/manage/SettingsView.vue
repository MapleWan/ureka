<script setup lang="ts">
import { ref, computed, onMounted } from "vue";
import { useAuthStore } from "@/stores/auth";
import { useToast } from "@/composables/useToast";
import SkeletonLine from "@/components/common/SkeletonLine.vue";
import api from "@/utils/api";

const auth = useAuthStore();
const toast = useToast();

// ── Tab state ────────────────────────────────────────────────────────────

type Tab = "profile" | "preferences" | "api-keys";
const activeTab = ref<Tab>("profile");

const tabs: { key: Tab; label: string; icon: string }[] = [
  { key: "profile", label: "Profile", icon: "👤" },
  { key: "preferences", label: "Preferences", icon: "⚙️" },
  { key: "api-keys", label: "API Keys", icon: "🔑" },
];

// ── Profile form ─────────────────────────────────────────────────────────

const profileForm = ref({
  username: auth.user?.username || "",
  email: auth.user?.email || "",
});

const passwordForm = ref({
  currentPassword: "",
  newPassword: "",
  confirmPassword: "",
});

const profileSaving = ref(false);
const passwordSaving = ref(false);

async function saveProfile() {
  profileSaving.value = true;
  try {
    await api.put("/users/me", profileForm.value);
    toast.success("Profile updated");
  } catch (e: any) {
    toast.error(e?.response?.data?.message || "Failed to update profile");
  } finally {
    profileSaving.value = false;
  }
}

async function changePassword() {
  if (passwordForm.value.newPassword !== passwordForm.value.confirmPassword) {
    toast.error("Passwords do not match");
    return;
  }
  passwordSaving.value = true;
  try {
    await api.put("/users/me/password", {
      current_password: passwordForm.value.currentPassword,
      new_password: passwordForm.value.newPassword,
    });
    toast.success("Password changed");
    passwordForm.value = { currentPassword: "", newPassword: "", confirmPassword: "" };
  } catch (e: any) {
    toast.error(e?.response?.data?.message || "Failed to change password");
  } finally {
    passwordSaving.value = false;
  }
}

// ── Preferences form ─────────────────────────────────────────────────────

const prefsForm = ref({
  ai_model: "openai-gpt-4o",
  language: "zh",
  discovery_enabled: true,
  default_sort: "-updated_at",
});

const prefsSaving = ref(false);
const prefsLoading = ref(true);

const aiModels = [
  { value: "openai-gpt-4o", label: "OpenAI GPT-4o" },
  { value: "openai-gpt-4o-mini", label: "OpenAI GPT-4o Mini" },
  { value: "ollama-local", label: "Ollama (Local)" },
];

const languages = [
  { value: "zh", label: "中文" },
  { value: "en", label: "English" },
];

const sorts = [
  { value: "-updated_at", label: "Recently updated" },
  { value: "-created_at", label: "Recently created" },
  { value: "title", label: "Title A-Z" },
];

async function loadPreferences() {
  prefsLoading.value = true;
  try {
    const res = await api.get("/users/me/preferences");
    if (res.data.data) {
      prefsForm.value = { ...prefsForm.value, ...res.data.data };
    }
  } catch {
    // 使用默认值
  } finally {
    prefsLoading.value = false;
  }
}

async function savePreferences() {
  prefsSaving.value = true;
  try {
    await api.put("/users/me/preferences", prefsForm.value);
    toast.success("Preferences saved");
  } catch (e: any) {
    toast.error(e?.response?.data?.message || "Failed to save preferences");
  } finally {
    prefsSaving.value = false;
  }
}

// ── API Keys ─────────────────────────────────────────────────────────────

interface ApiKeyItem {
  id: string;
  name: string;
  prefix: string;
  created_at: string;
  last_used_at?: string;
  is_active: boolean;
}

const apiKeys = ref<ApiKeyItem[]>([]);
const keysLoading = ref(true);

const showCreateModal = ref(false);
const newKeyName = ref("");
const newKeyExpiry = ref<number | undefined>(undefined);
const createdKey = ref<string | null>(null);
const creating = ref(false);

const showRevokeConfirm = ref<string | null>(null);

async function loadApiKeys() {
  keysLoading.value = true;
  try {
    const res = await api.get("/users/me/api-keys");
    apiKeys.value = res.data.data || [];
  } catch {
    apiKeys.value = [];
  } finally {
    keysLoading.value = false;
  }
}

async function createKey() {
  creating.value = true;
  try {
    const body: any = { name: newKeyName.value };
    if (newKeyExpiry.value) body.expires_in_days = newKeyExpiry.value;
    const res = await api.post("/users/me/api-keys", body);
    createdKey.value = res.data.data.full_key;
    await loadApiKeys();
  } catch (e: any) {
    toast.error(e?.response?.data?.message || "Failed to create API key");
  } finally {
    creating.value = false;
  }
}

function closeCreateModal() {
  showCreateModal.value = false;
  newKeyName.value = "";
  newKeyExpiry.value = undefined;
  createdKey.value = null;
}

async function revokeKey(id: string) {
  try {
    await api.delete(`/users/me/api-keys/${id}`);
    toast.success("API key revoked");
    await loadApiKeys();
  } catch (e: any) {
    toast.error(e?.response?.data?.message || "Failed to revoke API key");
  } finally {
    showRevokeConfirm.value = null;
  }
}

function copyToClipboard(text: string) {
  navigator.clipboard.writeText(text).then(() => {
    toast.success("Copied to clipboard");
  });
}

onMounted(() => {
  loadPreferences();
  loadApiKeys();
});
</script>

<template>
  <div class="settings-page">
    <header class="page-header">
      <h1 class="page-title">Settings</h1>
    </header>

    <div class="settings-layout">
      <!-- Tabs sidebar -->
      <nav class="settings-nav">
        <button
          v-for="tab in tabs"
          :key="tab.key"
          :class="['settings-nav-item', { 'settings-nav-item--active': activeTab === tab.key }]"
          @click="activeTab = tab.key"
        >
          <span class="nav-icon">{{ tab.icon }}</span>
          <span>{{ tab.label }}</span>
        </button>
      </nav>

      <!-- Content area -->
      <div class="settings-content">
        <!-- ═══ Profile ═══ -->
        <section v-if="activeTab === 'profile'" class="settings-section">
          <h2 class="section-title">Profile</h2>

          <div class="form-group">
            <label class="form-label">Username</label>
            <input v-model="profileForm.username" type="text" class="form-input" />
          </div>

          <div class="form-group">
            <label class="form-label">Email</label>
            <input v-model="profileForm.email" type="email" class="form-input" />
          </div>

          <button class="form-btn" :disabled="profileSaving" @click="saveProfile">
            {{ profileSaving ? "Saving..." : "Save Profile" }}
          </button>

          <hr class="section-divider" />

          <h3 class="subsection-title">Change Password</h3>

          <div class="form-group">
            <label class="form-label">Current Password</label>
            <input v-model="passwordForm.currentPassword" type="password" class="form-input" />
          </div>

          <div class="form-group">
            <label class="form-label">New Password</label>
            <input v-model="passwordForm.newPassword" type="password" class="form-input" />
          </div>

          <div class="form-group">
            <label class="form-label">Confirm New Password</label>
            <input v-model="passwordForm.confirmPassword" type="password" class="form-input" />
          </div>

          <button class="form-btn" :disabled="passwordSaving" @click="changePassword">
            {{ passwordSaving ? "Changing..." : "Change Password" }}
          </button>
        </section>

        <!-- ═══ Preferences ═══ -->
        <section v-if="activeTab === 'preferences'" class="settings-section">
          <h2 class="section-title">Preferences</h2>

          <template v-if="prefsLoading">
            <SkeletonLine v-for="i in 4" :key="i" width="60%" />
          </template>

          <template v-else>
            <div class="form-group">
              <label class="form-label">AI Model</label>
              <select v-model="prefsForm.ai_model" class="form-select">
                <option v-for="m in aiModels" :key="m.value" :value="m.value">{{ m.label }}</option>
              </select>
            </div>

            <div class="form-group">
              <label class="form-label">Language</label>
              <select v-model="prefsForm.language" class="form-select">
                <option v-for="l in languages" :key="l.value" :value="l.value">{{ l.label }}</option>
              </select>
            </div>

            <div class="form-group">
              <label class="form-label">Default Note Sort</label>
              <select v-model="prefsForm.default_sort" class="form-select">
                <option v-for="s in sorts" :key="s.value" :value="s.value">{{ s.label }}</option>
              </select>
            </div>

            <div class="form-group">
              <label class="form-checkbox">
                <input v-model="prefsForm.discovery_enabled" type="checkbox" />
                <span>Enable daily discovery</span>
              </label>
            </div>

            <button class="form-btn" :disabled="prefsSaving" @click="savePreferences">
              {{ prefsSaving ? "Saving..." : "Save Preferences" }}
            </button>
          </template>
        </section>

        <!-- ═══ API Keys ═══ -->
        <section v-if="activeTab === 'api-keys'" class="settings-section">
          <div class="section-header">
            <h2 class="section-title">API Keys</h2>
            <button class="form-btn form-btn--sm" @click="showCreateModal = true">
              + New Key
            </button>
          </div>

          <p class="section-desc">
            API Keys allow CLI tools to authenticate with your account. Keep them secret.
          </p>

          <template v-if="keysLoading">
            <SkeletonLine v-for="i in 3" :key="i" width="80%" />
          </template>

          <template v-else-if="apiKeys.length === 0">
            <div class="empty-keys">
              <p class="empty-text">No API keys yet. Create one for CLI access.</p>
            </div>
          </template>

          <div v-else class="keys-list">
            <div v-for="key in apiKeys" :key="key.id" class="key-card">
              <div class="key-info">
                <span class="key-name">{{ key.name }}</span>
                <code class="key-prefix">{{ key.prefix }}</code>
              </div>
              <div class="key-meta">
                <span class="key-date">Created {{ new Date(key.created_at).toLocaleDateString() }}</span>
                <span v-if="!key.is_active" class="key-revoked">Revoked</span>
              </div>
              <button
                v-if="key.is_active"
                class="key-revoke-btn"
                @click="showRevokeConfirm = key.id"
              >
                Revoke
              </button>
            </div>
          </div>
        </section>
      </div>
    </div>

    <!-- ── Create Key Modal ── -->
    <Teleport to="body">
      <Transition name="modal-fade">
        <div v-if="showCreateModal" class="modal-overlay" @click.self="closeCreateModal">
          <div class="modal-panel">
            <h3 class="modal-title">Create API Key</h3>

            <template v-if="!createdKey">
              <div class="form-group">
                <label class="form-label">Key Name</label>
                <input v-model="newKeyName" type="text" class="form-input" placeholder="e.g. my-cli" />
              </div>
              <div class="form-group">
                <label class="form-label">Expiry (days, optional)</label>
                <input v-model.number="newKeyExpiry" type="number" class="form-input" placeholder="Never" min="1" />
              </div>
              <div class="modal-actions">
                <button class="form-btn form-btn--secondary" @click="closeCreateModal">Cancel</button>
                <button class="form-btn" :disabled="creating || !newKeyName" @click="createKey">
                  {{ creating ? "Creating..." : "Create" }}
                </button>
              </div>
            </template>

            <template v-else>
              <div class="key-reveal">
                <p class="key-warning">⚠️ This key will only be shown once. Copy it now.</p>
                <code class="key-full">{{ createdKey }}</code>
                <button class="form-btn form-btn--sm" @click="copyToClipboard(createdKey)">
                  Copy
                </button>
              </div>
              <div class="modal-actions">
                <button class="form-btn" @click="closeCreateModal">Done</button>
              </div>
            </template>
          </div>
        </div>
      </Transition>
    </Teleport>

    <!-- ── Revoke Confirm Modal ── -->
    <Teleport to="body">
      <Transition name="modal-fade">
        <div v-if="showRevokeConfirm" class="modal-overlay" @click.self="showRevokeConfirm = null">
          <div class="modal-panel modal-panel--sm">
            <h3 class="modal-title">Revoke API Key?</h3>
            <p class="modal-desc">This action cannot be undone. The key will stop working immediately.</p>
            <div class="modal-actions">
              <button class="form-btn form-btn--secondary" @click="showRevokeConfirm = null">Cancel</button>
              <button class="form-btn form-btn--danger" @click="revokeKey(showRevokeConfirm)">Revoke</button>
            </div>
          </div>
        </div>
      </Transition>
    </Teleport>
  </div>
</template>

<style scoped>
.settings-page {
  max-width: var(--content-max);
  margin: 0 auto;
}

.page-header {
  margin-bottom: 24px;
}

.page-title {
  font-size: var(--fs-4xl);
  font-weight: 700;
  color: var(--text-primary);
  letter-spacing: -0.02em;
}

/* ─── Layout ─── */
.settings-layout {
  display: flex;
  gap: 32px;
}

.settings-nav {
  width: 180px;
  flex-shrink: 0;
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.settings-nav-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 12px;
  border-radius: var(--radius-sm);
  font-size: var(--fs-sm);
  font-weight: 500;
  color: var(--text-secondary);
  cursor: pointer;
  transition: all var(--transition-fast);
  text-align: left;
}

.settings-nav-item:hover {
  background: var(--bg-hover);
  color: var(--text-primary);
}

.settings-nav-item--active {
  background: var(--bg-active);
  color: var(--accent);
  font-weight: 600;
}

.nav-icon {
  width: 20px;
  text-align: center;
}

.settings-content {
  flex: 1;
  min-width: 0;
}

/* ─── Sections ─── */
.settings-section {
  padding: 4px 0;
}

.section-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 8px;
}

.section-title {
  font-size: var(--fs-xl);
  font-weight: 600;
  color: var(--text-primary);
}

.section-desc {
  font-size: var(--fs-sm);
  color: var(--text-muted);
  margin-bottom: 20px;
}

.subsection-title {
  font-size: var(--fs-base);
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 16px;
}

.section-divider {
  border: none;
  border-top: 1px solid var(--border-subtle);
  margin: 24px 0;
}

/* ─── Forms ─── */
.form-group {
  margin-bottom: 16px;
}

.form-label {
  display: block;
  font-size: var(--fs-sm);
  font-weight: 500;
  color: var(--text-secondary);
  margin-bottom: 6px;
}

.form-input,
.form-select {
  width: 100%;
  max-width: 400px;
  padding: 8px 12px;
  background: var(--input-bg);
  border: 1px solid var(--input-border);
  border-radius: var(--radius-sm);
  font-size: var(--fs-sm);
  color: var(--text-primary);
  font-family: inherit;
  outline: none;
  transition: border-color var(--transition-fast);
}

.form-input:focus,
.form-select:focus {
  border-color: var(--accent);
}

.form-select {
  cursor: pointer;
}

.form-checkbox {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: var(--fs-sm);
  color: var(--text-secondary);
  cursor: pointer;
}

.form-checkbox input[type="checkbox"] {
  width: 16px;
  height: 16px;
  accent-color: var(--accent);
  cursor: pointer;
}

.form-btn {
  padding: 8px 20px;
  background: var(--accent);
  color: var(--btn-primary-text);
  border: none;
  border-radius: var(--radius-sm);
  font-size: var(--fs-sm);
  font-weight: 600;
  font-family: inherit;
  cursor: pointer;
  transition: filter var(--transition-fast);
}

.form-btn:hover:not(:disabled) {
  filter: brightness(1.1);
}

.form-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.form-btn--sm {
  padding: 5px 14px;
  font-size: var(--fs-xs);
}

.form-btn--secondary {
  background: var(--bg-hover);
  color: var(--text-secondary);
  border: 1px solid var(--border-default);
}

.form-btn--danger {
  background: var(--error);
}

/* ─── API Keys ─── */
.keys-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.key-card {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 12px;
  padding: 12px 16px;
  background: var(--card-bg);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-md);
}

.key-info {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.key-name {
  font-size: var(--fs-sm);
  font-weight: 600;
  color: var(--text-primary);
}

.key-prefix {
  font-size: var(--fs-xs);
  color: var(--text-muted);
  font-family: var(--font-mono);
}

.key-meta {
  font-size: var(--fs-xs);
  color: var(--text-muted);
}

.key-revoked {
  color: var(--error);
  font-weight: 600;
}

.key-revoke-btn {
  padding: 4px 12px;
  border: 1px solid var(--error);
  border-radius: var(--radius-xs);
  color: var(--error);
  font-size: var(--fs-xs);
  font-weight: 500;
  font-family: inherit;
  cursor: pointer;
  transition: all var(--transition-fast);
}

.key-revoke-btn:hover {
  background: var(--error);
  color: #ffffff;
}

.empty-keys {
  padding: 24px;
  text-align: center;
}

.empty-text {
  font-size: var(--fs-sm);
  color: var(--text-muted);
}

/* ─── Key Reveal ─── */
.key-reveal {
  display: flex;
  flex-direction: column;
  gap: 12px;
  margin-bottom: 16px;
}

.key-warning {
  font-size: var(--fs-sm);
  color: var(--warning);
  font-weight: 500;
}

.key-full {
  padding: 10px 14px;
  background: var(--bg-hover);
  border: 1px solid var(--border-default);
  border-radius: var(--radius-sm);
  font-size: var(--fs-xs);
  font-family: var(--font-mono);
  color: var(--text-primary);
  word-break: break-all;
  user-select: all;
}

/* ─── Modal ─── */
.modal-overlay {
  position: fixed;
  inset: 0;
  background: var(--overlay-bg);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 100;
}

.modal-panel {
  background: var(--bg-surface);
  border: 1px solid var(--border-default);
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-lg);
  padding: 24px;
  width: 460px;
  max-width: calc(100vw - 48px);
}

.modal-panel--sm {
  width: 380px;
}

.modal-title {
  font-size: var(--fs-lg);
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 16px;
}

.modal-desc {
  font-size: var(--fs-sm);
  color: var(--text-muted);
  margin-bottom: 20px;
}

.modal-actions {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
  margin-top: 16px;
}

/* Modal transition */
.modal-fade-enter-active,
.modal-fade-leave-active {
  transition: opacity 180ms ease;
}
.modal-fade-enter-from,
.modal-fade-leave-to {
  opacity: 0;
}
</style>
