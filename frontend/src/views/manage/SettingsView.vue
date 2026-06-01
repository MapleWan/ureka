<script setup lang="ts">
import { ref, computed, onMounted } from "vue";
import { useAuthStore } from "@/stores/auth";
import { useLanguage } from "@/composables/useLanguage";
import { useToast } from "@/composables/useToast";
import SkeletonLine from "@/components/common/SkeletonLine.vue";
import api from "@/utils/api";
import type { AIProvider } from "@/types";

const auth = useAuthStore();
const { t, locale, setLocale } = useLanguage();
const toast = useToast();

type Tab = "profile" | "preferences" | "ai" | "api-keys";
const activeTab = ref<Tab>("profile");

const tabs = computed(() => [
  { key: "profile" as Tab, label: t("settings.profile"), icon: "👤" },
  { key: "preferences" as Tab, label: t("settings.preferences"), icon: "⚙️" },
  { key: "ai" as Tab, label: t("settings.aiConfig"), icon: "🤖" },
  { key: "api-keys" as Tab, label: t("settings.apiKeys"), icon: "🔑" },
]);

// ── Profile ────────────────────────────────────────────────────────────────

const profileForm = ref({ username: auth.user?.username || "", email: auth.user?.email || "" });
const passwordForm = ref({ currentPassword: "", newPassword: "", confirmPassword: "" });
const profileSaving = ref(false);
const passwordSaving = ref(false);

async function saveProfile() {
  profileSaving.value = true;
  try {
    await api.put("/users/me", profileForm.value);
    toast.success("资料已更新");
  } catch (e: any) { toast.error(e?.message || "更新失败"); }
  finally { profileSaving.value = false; }
}

async function changePassword() {
  if (passwordForm.value.newPassword !== passwordForm.value.confirmPassword) {
    toast.error("两次输入的密码不一致"); return;
  }
  passwordSaving.value = true;
  try {
    await api.put("/users/me/password", { current_password: passwordForm.value.currentPassword, new_password: passwordForm.value.newPassword });
    toast.success("密码已修改");
    passwordForm.value = { currentPassword: "", newPassword: "", confirmPassword: "" };
  } catch (e: any) { toast.error(e?.message || "密码修改失败"); }
  finally { passwordSaving.value = false; }
}

// ── General Preferences ────────────────────────────────────────────────────

const prefsForm = ref({ language: "zh-CN", theme: "auto", default_sort: "-updated_at", daily_discovery_enabled: true });
const prefsSaving = ref(false);
const prefsLoading = ref(true);

const themes = [{ value: "auto", label: "跟随系统" }, { value: "light", label: "浅色" }, { value: "dark", label: "深色" }];
const languages = [{ value: "zh-CN", label: "中文" }, { value: "en", label: "English" }];
const sorts = [{ value: "-updated_at", label: "最近更新" }, { value: "-created_at", label: "最近创建" }, { value: "title", label: "标题 A-Z" }];

const PROVIDER_URL_MAP: Record<string, string> = {
  openai: "https://api.openai.com/v1", ollama: "http://localhost:11434/v1",
  zhipu: "https://open.bigmodel.cn/api/paas/v4", kimi: "https://api.moonshot.cn/v1",
  minimax: "https://api.minimax.chat/v1", deepseek: "https://api.deepseek.com/v1",
  aliyun: "https://dashscope.aliyuncs.com/compatible-mode/v1", tencent: "https://api.hunyuan.cloud.tencent.com/v1",
  bytedance: "https://ark.cn-beijing.volces.com/api/v3", xiaomi: "https://api.xiaomimimo.com/v1",
};

async function loadPreferences() {
  prefsLoading.value = true;
  try {
    const data = await api.get<any>("/users/me/preferences");
    if (data) {
      prefsForm.value.language = data.language || "zh-CN";
      prefsForm.value.theme = data.theme || "auto";
      prefsForm.value.daily_discovery_enabled = data.daily_discovery_enabled ?? true;
      chatForm.value.provider = data.chat_provider || "openai";
      chatForm.value.api_key = data.chat_api_key || "";
      chatForm.value.base_url = data.chat_base_url || "";
      chatForm.value.model = data.chat_model || "";
      embedForm.value.provider = data.embed_provider || "openai";
      embedForm.value.api_key = data.embed_api_key || "";
      embedForm.value.base_url = data.embed_base_url || "";
      embedForm.value.model = data.embed_model || "";
    }
  } catch { /* defaults */ }
  finally { prefsLoading.value = false; }
}

async function savePreferences() {
  prefsSaving.value = true;
  try {
    setLocale(prefsForm.value.language as "zh-CN" | "en");
    await api.put("/users/me/preferences", { language: prefsForm.value.language, theme: prefsForm.value.theme, daily_discovery_enabled: prefsForm.value.daily_discovery_enabled });
    toast.success(t("settings.prefsSaved"));
  } catch (e: any) { toast.error(e?.message || t("settings.saveFailed")); }
  finally { prefsSaving.value = false; }
}

// ── AI Config ──────────────────────────────────────────────────────────────

const aiProviders = ref<AIProvider[]>([]);
const chatForm = ref({ provider: "openai", api_key: "", base_url: "", model: "" });
const embedForm = ref({ provider: "openai", api_key: "", base_url: "", model: "" });
const chatSaving = ref(false);
const embedSaving = ref(false);

async function loadAIProviders() {
  try {
    const data = await api.get<{ providers: AIProvider[] }>("/ai/providers");
    aiProviders.value = data.providers;
  } catch { aiProviders.value = []; }
}

function defaultUrl(provider: string) { return PROVIDER_URL_MAP[provider] || ""; }

async function saveChatConfig() {
  chatSaving.value = true;
  try {
    await api.put("/users/me/preferences", { chat_provider: chatForm.value.provider, chat_api_key: chatForm.value.api_key, chat_base_url: chatForm.value.base_url, chat_model: chatForm.value.model });
    toast.success("Chat 配置已保存");
  } catch (e: any) { toast.error(e?.message || "保存失败"); }
  finally { chatSaving.value = false; }
}

async function saveEmbedConfig() {
  embedSaving.value = true;
  try {
    await api.put("/users/me/preferences", { embed_provider: embedForm.value.provider, embed_api_key: embedForm.value.api_key, embed_base_url: embedForm.value.base_url, embed_model: embedForm.value.model });
    toast.success("Embedding 配置已保存");
  } catch (e: any) { toast.error(e?.message || "保存失败"); }
  finally { embedSaving.value = false; }
}

// ── API Keys ───────────────────────────────────────────────────────────────

interface ApiKeyItem { id: string; name: string; prefix: string; created_at: string; last_used_at?: string; is_active: boolean; }
const apiKeys = ref<ApiKeyItem[]>([]);
const keysLoading = ref(true);
const showCreateModal = ref(false);
const newKeyName = ref(""); const newKeyExpiry = ref<number | undefined>(undefined);
const createdKey = ref<string | null>(null); const creating = ref(false);
const showRevokeConfirm = ref<string | null>(null);

async function loadApiKeys() {
  keysLoading.value = true;
  try { const data = await api.get<ApiKeyItem[]>("/users/me/api-keys"); apiKeys.value = data || []; }
  catch { apiKeys.value = []; }
  finally { keysLoading.value = false; }
}

async function createKey() {
  creating.value = true;
  try {
    const body: any = { name: newKeyName.value }; if (newKeyExpiry.value) body.expires_in_days = newKeyExpiry.value;
    const res = await api.post<ApiKeyItem & { full_key: string }>("/users/me/api-keys", body);
    createdKey.value = res.full_key; await loadApiKeys();
  } catch (e: any) { toast.error(e?.message || "创建失败"); }
  finally { creating.value = false; }
}

function closeCreateModal() { showCreateModal.value = false; newKeyName.value = ""; newKeyExpiry.value = undefined; createdKey.value = null; }

async function revokeKey(id: string) {
  try { await api.delete(`/users/me/api-keys/${id}`); toast.success("API Key 已吊销"); await loadApiKeys(); }
  catch (e: any) { toast.error(e?.message || "吊销失败"); }
  finally { showRevokeConfirm.value = null; }
}

function copyToClipboard(text: string) { navigator.clipboard.writeText(text).then(() => toast.success("已复制到剪贴板")); }

onMounted(() => { loadPreferences(); loadAIProviders(); loadApiKeys(); });
</script>

<template>
  <div class="settings-page">
    <header class="page-header"><h1 class="page-title">{{ t("settings.title") }}</h1></header>

    <div class="settings-layout">
      <nav class="settings-nav">
        <button v-for="tab in tabs" :key="tab.key" :class="['settings-nav-item', { 'settings-nav-item--active': activeTab === tab.key }]" @click="activeTab = tab.key">
          <span class="nav-icon">{{ tab.icon }}</span><span>{{ tab.label }}</span>
        </button>
      </nav>

      <div class="settings-content">

        <!-- ═══ Profile ═══ -->
        <section v-if="activeTab === 'profile'" class="settings-section">
          <h2 class="section-title">{{ t("settings.profile") }}</h2>
          <div class="form-group"><label class="form-label">用户名</label><input v-model="profileForm.username" type="text" class="form-input" /></div>
          <div class="form-group"><label class="form-label">邮箱</label><input v-model="profileForm.email" type="email" class="form-input" /></div>
          <button class="form-btn" :disabled="profileSaving" @click="saveProfile">{{ profileSaving ? "保存中..." : "保存" }}</button>
          <hr class="section-divider" />
          <h3 class="subsection-title">{{ t("settings.changePassword") }}</h3>
          <div class="form-group"><label class="form-label">当前密码</label><input v-model="passwordForm.currentPassword" type="password" class="form-input" /></div>
          <div class="form-group"><label class="form-label">新密码</label><input v-model="passwordForm.newPassword" type="password" class="form-input" /></div>
          <div class="form-group"><label class="form-label">确认新密码</label><input v-model="passwordForm.confirmPassword" type="password" class="form-input" /></div>
          <button class="form-btn" :disabled="passwordSaving" @click="changePassword">{{ passwordSaving ? "修改中..." : "修改密码" }}</button>
        </section>

        <!-- ═══ General Preferences ═══ -->
        <section v-if="activeTab === 'preferences'" class="settings-section">
          <h2 class="section-title">{{ t("settings.preferences") }}</h2>
          <template v-if="prefsLoading"><SkeletonLine v-for="i in 4" :key="i" width="60%" /></template>
          <template v-else>
            <div class="form-group"><label class="form-label">主题</label><select v-model="prefsForm.theme" class="form-select"><option v-for="t in themes" :key="t.value" :value="t.value">{{ t.label }}</option></select></div>
            <div class="form-group"><label class="form-label">语言</label><select v-model="prefsForm.language" class="form-select"><option v-for="l in languages" :key="l.value" :value="l.value">{{ l.label }}</option></select></div>
            <div class="form-group"><label class="form-label">默认排序</label><select v-model="prefsForm.default_sort" class="form-select"><option v-for="s in sorts" :key="s.value" :value="s.value">{{ s.label }}</option></select></div>
            <div class="form-group"><label class="form-checkbox"><input v-model="prefsForm.daily_discovery_enabled" type="checkbox" /><span>启用每日发现</span></label></div>
            <button class="form-btn" :disabled="prefsSaving" @click="savePreferences">{{ prefsSaving ? "保存中..." : "保存" }}</button>
          </template>
        </section>

        <!-- ═══ AI Config ═══ -->
        <section v-if="activeTab === 'ai'" class="settings-section">
          <h2 class="section-title">{{ t("settings.aiConfig") }}</h2>
          <p class="section-desc">Chat（对话）和 Embedding（向量化）可分别配置不同的厂商和 API Key。</p>

          <!-- ── Chat 配置 ── -->
          <div class="ai-block">
            <h3 class="subsection-title">{{ t("settings.chatSectionTitle") }}</h3>
            <div class="form-group"><label class="form-label">服务商</label><select v-model="chatForm.provider" class="form-select"><option v-for="p in aiProviders" :key="p.name" :value="p.name">{{ p.label }}</option></select></div>
            <div class="form-group"><label class="form-label">API Key</label><input v-model="chatForm.api_key" type="password" class="form-input" :placeholder="`输入 ${aiProviders.find(p => p.name === chatForm.provider)?.label || ''} 的 API Key`" /></div>
            <div class="form-group"><label class="form-label">API 端点（Base URL）</label><input v-model="chatForm.base_url" type="text" class="form-input" :placeholder="defaultUrl(chatForm.provider)" /><span class="form-hint">留空使用：<code>{{ defaultUrl(chatForm.provider) }}</code></span></div>
            <div class="form-group"><label class="form-label">模型</label><input v-model="chatForm.model" type="text" class="form-input" :placeholder="aiProviders.find(p => p.name === chatForm.provider)?.default_chat_model || 'gpt-4o-mini'" /></div>
            <button class="form-btn" :disabled="chatSaving" @click="saveChatConfig">{{ chatSaving ? "保存中..." : "保存 Chat 配置" }}</button>
          </div>

          <hr class="section-divider" />

          <!-- ── Embedding 配置 ── -->
          <div class="ai-block">
            <h3 class="subsection-title">{{ t("settings.embedSectionTitle") }}</h3>
            <p class="section-desc" style="margin-bottom:12px">用于语义搜索和发现引擎。如所选厂商无独立 embedding 模型，可切换到其他厂商。</p>
            <div class="form-group"><label class="form-label">服务商</label><select v-model="embedForm.provider" class="form-select"><option v-for="p in aiProviders" :key="'e-'+p.name" :value="p.name">{{ p.label }}</option></select></div>
            <div class="form-group"><label class="form-label">API Key</label><input v-model="embedForm.api_key" type="password" class="form-input" :placeholder="`输入 ${aiProviders.find(p => p.name === embedForm.provider)?.label || ''} 的 API Key`" /></div>
            <div class="form-group"><label class="form-label">API 端点（Base URL）</label><input v-model="embedForm.base_url" type="text" class="form-input" :placeholder="defaultUrl(embedForm.provider)" /><span class="form-hint">留空使用：<code>{{ defaultUrl(embedForm.provider) }}</code></span></div>
            <div class="form-group"><label class="form-label">模型</label><input v-model="embedForm.model" type="text" class="form-input" :placeholder="aiProviders.find(p => p.name === embedForm.provider)?.default_embed_model || 'text-embedding-3-small'" /><span class="form-hint" v-if="aiProviders.find(p => p.name === embedForm.provider)?.embed_dimension">向量维度：{{ aiProviders.find(p => p.name === embedForm.provider)?.embed_dimension }} 维<span v-if="aiProviders.find(p => p.name === embedForm.provider)?.embed_dimension === 0" style="color:var(--color-red-500)"> — 该厂商无独立 Embedding API，不推荐用于向量化</span></span></div>
            <button class="form-btn" :disabled="embedSaving" @click="saveEmbedConfig">{{ embedSaving ? "保存中..." : "保存 Embedding 配置" }}</button>
          </div>
        </section>

        <!-- ═══ API Keys ═══ -->
        <section v-if="activeTab === 'api-keys'" class="settings-section">
          <div class="section-header"><h2 class="section-title">API Keys</h2><button class="form-btn form-btn--sm" @click="showCreateModal = true">+ 新建</button></div>
          <p class="section-desc">API Key 供 CLI 工具认证使用，请妥善保管。</p>
          <template v-if="keysLoading"><SkeletonLine v-for="i in 3" :key="i" width="80%" /></template>
          <template v-else-if="apiKeys.length === 0"><div class="empty-keys"><p class="empty-text">还没有 API Key，创建一个以使用 CLI。</p></div></template>
          <div v-else class="keys-list">
            <div v-for="key in apiKeys" :key="key.id" class="key-card">
              <div class="key-info"><span class="key-name">{{ key.name }}</span><code class="key-prefix">{{ key.prefix }}</code></div>
              <div class="key-meta"><span class="key-date">创建于 {{ new Date(key.created_at).toLocaleDateString("zh-CN") }}</span><span v-if="!key.is_active" class="key-revoked">已吊销</span></div>
              <button v-if="key.is_active" class="key-revoke-btn" @click="showRevokeConfirm = key.id">吊销</button>
            </div>
          </div>
        </section>
      </div>
    </div>

    <!-- Modals (unchanged) -->
    <Teleport to="body"><Transition name="modal-fade">
      <div v-if="showCreateModal" class="modal-overlay" @click.self="closeCreateModal"><div class="modal-panel">
        <h3 class="modal-title">创建 API Key</h3>
        <template v-if="!createdKey">
          <div class="form-group"><label class="form-label">Key 名称</label><input v-model="newKeyName" type="text" class="form-input" placeholder="e.g. my-cli" /></div>
          <div class="form-group"><label class="form-label">过期天数（可选）</label><input v-model.number="newKeyExpiry" type="number" class="form-input" placeholder="永不过期" min="1" /></div>
          <div class="modal-actions"><button class="form-btn form-btn--secondary" @click="closeCreateModal">取消</button><button class="form-btn" :disabled="creating || !newKeyName" @click="createKey">{{ creating ? "创建中..." : "创建" }}</button></div>
        </template>
        <template v-else>
          <div class="key-reveal"><p class="key-warning">⚠️ 密钥仅显示一次，请立即复制保存。</p><code class="key-full">{{ createdKey }}</code><button class="form-btn form-btn--sm" @click="copyToClipboard(createdKey)">复制</button></div>
          <div class="modal-actions"><button class="form-btn" @click="closeCreateModal">完成</button></div>
        </template>
      </div></div>
    </Transition></Teleport>

    <Teleport to="body"><Transition name="modal-fade">
      <div v-if="showRevokeConfirm" class="modal-overlay" @click.self="showRevokeConfirm = null"><div class="modal-panel modal-panel--sm">
        <h3 class="modal-title">吊销 API Key？</h3><p class="modal-desc">此操作不可撤销，该 Key 将立即失效。</p>
        <div class="modal-actions"><button class="form-btn form-btn--secondary" @click="showRevokeConfirm = null">取消</button><button class="form-btn form-btn--danger" @click="revokeKey(showRevokeConfirm)">吊销</button></div>
      </div></div>
    </Transition></Teleport>
  </div>
</template>

<style scoped>
.settings-page { max-width: var(--content-max); margin: 0 auto; }
.page-header { margin-bottom: 24px; }
.page-title { font-size: var(--fs-4xl); font-weight: 700; color: var(--text-primary); letter-spacing: -0.02em; }
.settings-layout { display: flex; gap: 32px; }
.settings-nav { width: 160px; flex-shrink: 0; display: flex; flex-direction: column; gap: 2px; }
.settings-nav-item { display: flex; align-items: center; gap: 10px; padding: 8px 12px; border-radius: var(--radius-sm); font-size: var(--fs-sm); font-weight: 500; color: var(--text-secondary); cursor: pointer; transition: all var(--transition-fast); text-align: left; background: none; border: none; font-family: inherit; }
.settings-nav-item:hover { background: var(--bg-hover); color: var(--text-primary); }
.settings-nav-item--active { background: var(--bg-active); color: var(--accent); font-weight: 600; }
.nav-icon { width: 20px; text-align: center; }
.settings-content { flex: 1; min-width: 0; }
.settings-section { padding: 4px 0; }
.section-header { display: flex; align-items: center; justify-content: space-between; margin-bottom: 8px; }
.section-title { font-size: var(--fs-xl); font-weight: 600; color: var(--text-primary); margin-bottom: 4px; }
.section-desc { font-size: var(--fs-sm); color: var(--text-muted); margin-bottom: 20px; line-height: 1.6; }
.subsection-title { font-size: var(--fs-base); font-weight: 600; color: var(--text-primary); margin-bottom: 16px; }
.section-divider { border: none; border-top: 1px solid var(--border-subtle); margin: 24px 0; }
.ai-block { margin-bottom: 8px; }
.form-group { margin-bottom: 16px; }
.form-label { display: block; font-size: var(--fs-sm); font-weight: 500; color: var(--text-secondary); margin-bottom: 6px; }
.form-hint { display: block; font-size: var(--fs-xs); color: var(--text-muted); margin-top: 4px; }
.form-hint code { font-family: var(--font-mono); font-size: 11px; background: var(--bg-hover); padding: 1px 5px; border-radius: 3px; }
.form-input, .form-select { width: 100%; max-width: 480px; padding: 8px 12px; background: var(--input-bg); border: 1px solid var(--input-border); border-radius: var(--radius-sm); font-size: var(--fs-sm); color: var(--text-primary); font-family: inherit; outline: none; transition: border-color var(--transition-fast); }
.form-input:focus, .form-select:focus { border-color: var(--accent); }
.form-select { cursor: pointer; }
.form-checkbox { display: flex; align-items: center; gap: 8px; font-size: var(--fs-sm); color: var(--text-secondary); cursor: pointer; }
.form-checkbox input[type="checkbox"] { width: 16px; height: 16px; accent-color: var(--accent); cursor: pointer; }
.form-btn { padding: 8px 20px; background: var(--accent); color: var(--btn-primary-text); border: none; border-radius: var(--radius-sm); font-size: var(--fs-sm); font-weight: 600; font-family: inherit; cursor: pointer; transition: filter var(--transition-fast); }
.form-btn:hover:not(:disabled) { filter: brightness(1.1); }
.form-btn:disabled { opacity: 0.6; cursor: not-allowed; }
.form-btn--sm { padding: 5px 14px; font-size: var(--fs-xs); }
.form-btn--secondary { background: var(--bg-hover); color: var(--text-secondary); border: 1px solid var(--border-default); }
.form-btn--danger { background: var(--error); }
.keys-list { display: flex; flex-direction: column; gap: 8px; }
.key-card { display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 12px; padding: 12px 16px; background: var(--card-bg); border: 1px solid var(--border-subtle); border-radius: var(--radius-md); }
.key-info { display: flex; flex-direction: column; gap: 2px; }
.key-name { font-size: var(--fs-sm); font-weight: 600; color: var(--text-primary); }
.key-prefix { font-size: var(--fs-xs); color: var(--text-muted); font-family: var(--font-mono); }
.key-meta { font-size: var(--fs-xs); color: var(--text-muted); }
.key-revoked { color: var(--error); font-weight: 600; margin-left: 8px; }
.key-revoke-btn { padding: 4px 12px; border: 1px solid var(--error); border-radius: var(--radius-xs); color: var(--error); font-size: var(--fs-xs); font-weight: 500; font-family: inherit; cursor: pointer; transition: all var(--transition-fast); background: none; }
.key-revoke-btn:hover { background: var(--error); color: #fff; }
.empty-keys { padding: 24px; text-align: center; }
.empty-text { font-size: var(--fs-sm); color: var(--text-muted); }
.key-reveal { display: flex; flex-direction: column; gap: 12px; margin-bottom: 16px; }
.key-warning { font-size: var(--fs-sm); color: var(--warning); font-weight: 500; }
.key-full { padding: 10px 14px; background: var(--bg-hover); border: 1px solid var(--border-default); border-radius: var(--radius-sm); font-size: var(--fs-xs); font-family: var(--font-mono); color: var(--text-primary); word-break: break-all; user-select: all; }
.modal-overlay { position: fixed; inset: 0; background: var(--overlay-bg); display: flex; align-items: center; justify-content: center; z-index: 100; }
.modal-panel { background: var(--bg-surface); border: 1px solid var(--border-default); border-radius: var(--radius-xl); box-shadow: var(--shadow-lg); padding: 24px; width: 460px; max-width: calc(100vw - 48px); }
.modal-panel--sm { width: 380px; }
.modal-title { font-size: var(--fs-lg); font-weight: 600; color: var(--text-primary); margin-bottom: 16px; }
.modal-desc { font-size: var(--fs-sm); color: var(--text-muted); margin-bottom: 20px; }
.modal-actions { display: flex; justify-content: flex-end; gap: 8px; margin-top: 16px; }
.modal-fade-enter-active, .modal-fade-leave-active { transition: opacity 180ms ease; }
.modal-fade-enter-from, .modal-fade-leave-to { opacity: 0; }
@media (max-width: 639px) { .settings-layout { flex-direction: column; } .settings-nav { width: 100%; flex-direction: row; overflow-x: auto; gap: 4px; padding-bottom: 8px; } .settings-nav-item { flex-shrink: 0; white-space: nowrap; } }
</style>
