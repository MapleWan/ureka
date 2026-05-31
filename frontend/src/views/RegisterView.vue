<script setup lang="ts">
import { ref } from "vue";
import { useRouter } from "vue-router";
import { useAuthStore } from "@/stores/auth";

const router = useRouter();
const auth = useAuthStore();

const username = ref("");
const email = ref("");
const password = ref("");
const confirmPassword = ref("");
const error = ref("");
const loading = ref(false);
const showPassword = ref(false);
const showConfirmPassword = ref(false);

async function handleRegister() {
  error.value = "";

  if (password.value !== confirmPassword.value) {
    error.value = "Passwords do not match";
    return;
  }
  if (password.value.length < 8) {
    error.value = "Password must be at least 8 characters";
    return;
  }

  loading.value = true;
  try {
    await auth.register(username.value, email.value, password.value);
    router.push("/notes");
  } catch (e: any) {
    error.value = e.message || "Registration failed";
  } finally {
    loading.value = false;
  }
}
</script>

<template>
  <div class="auth-page">
    <!-- Subtle background decoration -->
    <div class="auth-bg-decor" aria-hidden="true">
      <div class="bg-orb bg-orb--1" />
      <div class="bg-orb bg-orb--2" />
    </div>

    <div class="auth-card">
      <!-- Brand -->
      <div class="auth-brand">
        <svg
          class="auth-logo"
          viewBox="0 0 32 32"
          fill="none"
          xmlns="http://www.w3.org/2000/svg"
          aria-hidden="true"
        >
          <path
            d="M16 2C16 2 6 12 6 18a10 10 0 0 0 20 0C26 12 16 2 16 2Z"
            fill="currentColor"
            fill-opacity="0.15"
          />
          <circle cx="16" cy="18" r="4" fill="currentColor" />
          <path
            d="M16 22v4M14 6l2-2 2 2M10 8l1 3M22 8l-1 3M8 14h3M21 14h3"
            stroke="currentColor"
            stroke-width="1.5"
            stroke-linecap="round"
          />
        </svg>
        <h1 class="auth-title">ureka</h1>
      </div>

      <h2 class="auth-heading">Create your account</h2>

      <!-- Form -->
      <form @submit.prevent="handleRegister" class="auth-form" novalidate>
        <!-- Username -->
        <div class="form-group">
          <label class="form-label" for="reg-username">Username</label>
          <div class="input-wrap">
            <svg
              class="input-icon"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              stroke-width="1.75"
              stroke-linecap="round"
              stroke-linejoin="round"
              aria-hidden="true"
            >
              <circle cx="12" cy="8" r="4" />
              <path d="M6 21v-2a4 4 0 0 1 4-4h4a4 4 0 0 1 4 4v2" />
            </svg>
            <input
              id="reg-username"
              v-model="username"
              type="text"
              class="form-input has-icon"
              placeholder="alice"
              required
              minlength="3"
              maxlength="50"
              autocomplete="username"
            />
          </div>
        </div>

        <!-- Email -->
        <div class="form-group">
          <label class="form-label" for="reg-email">Email</label>
          <div class="input-wrap">
            <svg
              class="input-icon"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              stroke-width="1.75"
              stroke-linecap="round"
              stroke-linejoin="round"
              aria-hidden="true"
            >
              <rect x="2" y="4" width="20" height="16" rx="2" />
              <path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7" />
            </svg>
            <input
              id="reg-email"
              v-model="email"
              type="email"
              class="form-input has-icon"
              placeholder="alice@example.com"
              required
              autocomplete="email"
              inputmode="email"
            />
          </div>
        </div>

        <!-- Password -->
        <div class="form-group">
          <label class="form-label" for="reg-password">Password</label>
          <div class="input-wrap">
            <svg
              class="input-icon"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              stroke-width="1.75"
              stroke-linecap="round"
              stroke-linejoin="round"
              aria-hidden="true"
            >
              <rect x="3" y="11" width="18" height="11" rx="2" />
              <path d="M7 11V7a5 5 0 0 1 10 0v4" />
              <circle cx="12" cy="16" r="1" fill="currentColor" />
            </svg>
            <input
              id="reg-password"
              v-model="password"
              :type="showPassword ? 'text' : 'password'"
              class="form-input has-icon has-toggle"
              placeholder="At least 8 characters"
              required
              minlength="8"
              autocomplete="new-password"
            />
            <button
              type="button"
              class="toggle-password"
              :aria-label="showPassword ? 'Hide password' : 'Show password'"
              @click="showPassword = !showPassword"
            >
              <svg
                v-if="!showPassword"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="1.75"
                stroke-linecap="round"
                stroke-linejoin="round"
                aria-hidden="true"
              >
                <path d="M2.062 12.348a1 1 0 0 1 0-.696 10.75 10.75 0 0 1 19.876 0 1 1 0 0 1 0 .696 10.75 10.75 0 0 1-19.876 0Z" />
                <circle cx="12" cy="12" r="3" />
              </svg>
              <svg
                v-else
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="1.75"
                stroke-linecap="round"
                stroke-linejoin="round"
                aria-hidden="true"
              >
                <path d="M10.733 5.076a10.744 10.744 0 0 1 11.205 6.575 1 1 0 0 1 0 .696 10.747 10.747 0 0 1-1.444 2.49" />
                <path d="M14.084 14.158a3 3 0 0 1-4.242-4.242" />
                <path d="M17.479 17.5a10.75 10.75 0 0 1-13.487-5.1 1 1 0 0 1 0-.696 10.75 10.75 0 0 1 2.09-3.097" />
                <path d="m2 2 20 20" />
              </svg>
            </button>
          </div>
        </div>

        <!-- Confirm Password -->
        <div class="form-group">
          <label class="form-label" for="reg-confirm-password">Confirm Password</label>
          <div class="input-wrap">
            <svg
              class="input-icon"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              stroke-width="1.75"
              stroke-linecap="round"
              stroke-linejoin="round"
              aria-hidden="true"
            >
              <rect x="3" y="11" width="18" height="11" rx="2" />
              <path d="M7 11V7a5 5 0 0 1 10 0v4" />
              <circle cx="12" cy="16" r="1" fill="currentColor" />
            </svg>
            <input
              id="reg-confirm-password"
              v-model="confirmPassword"
              :type="showConfirmPassword ? 'text' : 'password'"
              class="form-input has-icon has-toggle"
              placeholder="Re-enter password"
              required
              autocomplete="new-password"
            />
            <button
              type="button"
              class="toggle-password"
              :aria-label="showConfirmPassword ? 'Hide password' : 'Show password'"
              @click="showConfirmPassword = !showConfirmPassword"
            >
              <svg
                v-if="!showConfirmPassword"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="1.75"
                stroke-linecap="round"
                stroke-linejoin="round"
                aria-hidden="true"
              >
                <path d="M2.062 12.348a1 1 0 0 1 0-.696 10.75 10.75 0 0 1 19.876 0 1 1 0 0 1 0 .696 10.75 10.75 0 0 1-19.876 0Z" />
                <circle cx="12" cy="12" r="3" />
              </svg>
              <svg
                v-else
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="1.75"
                stroke-linecap="round"
                stroke-linejoin="round"
                aria-hidden="true"
              >
                <path d="M10.733 5.076a10.744 10.744 0 0 1 11.205 6.575 1 1 0 0 1 0 .696 10.747 10.747 0 0 1-1.444 2.49" />
                <path d="M14.084 14.158a3 3 0 0 1-4.242-4.242" />
                <path d="M17.479 17.5a10.75 10.75 0 0 1-13.487-5.1 1 1 0 0 1 0-.696 10.75 10.75 0 0 1 2.09-3.097" />
                <path d="m2 2 20 20" />
              </svg>
            </button>
          </div>
        </div>

        <!-- Error -->
        <p v-if="error" class="form-error" role="alert">
          <svg
            class="error-icon"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            stroke-width="2"
            stroke-linecap="round"
            stroke-linejoin="round"
            aria-hidden="true"
          >
            <circle cx="12" cy="12" r="10" />
            <path d="M12 8v4M12 16h.01" />
          </svg>
          {{ error }}
        </p>

        <!-- Submit -->
        <button type="submit" class="btn-submit" :disabled="loading">
          <span v-if="loading" class="btn-loading-content">
            <svg
              class="spinner"
              viewBox="0 0 24 24"
              fill="none"
              aria-hidden="true"
            >
              <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="3" opacity="0.25" />
              <path
                d="M12 2a10 10 0 0 1 10 10"
                stroke="currentColor"
                stroke-width="3"
                stroke-linecap="round"
              />
            </svg>
            Creating account...
          </span>
          <span v-else>Create account</span>
        </button>
      </form>

      <!-- Footer -->
      <p class="auth-footer">
        Already have an account?
        <router-link to="/auth/login">Sign in</router-link>
      </p>
    </div>
  </div>
</template>

<style scoped>
/* ═══════════════════════════════════════════
   Auth Page — Shared Layout
   ═══════════════════════════════════════════ */
.auth-page {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 100vh;
  min-height: 100dvh;
  padding: 24px;
  overflow: hidden;
}

/* ─── Background Decoration ─── */
.auth-bg-decor {
  position: fixed;
  inset: 0;
  pointer-events: none;
  z-index: 0;
}

.bg-orb {
  position: absolute;
  border-radius: 50%;
  filter: blur(80px);
  opacity: 0.12;
  animation: orb-drift 20s ease-in-out infinite;
}

.bg-orb--1 {
  width: 600px;
  height: 600px;
  background: var(--accent);
  top: -200px;
  right: -200px;
  animation-delay: 0s;
}

.bg-orb--2 {
  width: 500px;
  height: 500px;
  background: var(--accent);
  bottom: -200px;
  left: -150px;
  animation-delay: -10s;
  opacity: 0.08;
}

@keyframes orb-drift {
  0%, 100% { transform: translate(0, 0) scale(1); }
  25% { transform: translate(40px, -30px) scale(1.05); }
  50% { transform: translate(-20px, 20px) scale(0.95); }
  75% { transform: translate(-30px, -10px) scale(1.02); }
}

/* ─── Card ─── */
.auth-card {
  position: relative;
  z-index: 1;
  width: 100%;
  max-width: 420px;
  padding: 40px;
  background: var(--card-bg);
  border-radius: var(--radius-xl);
  box-shadow: var(--card-shadow);
  border: var(--card-border);
  animation: card-enter 0.5s cubic-bezier(0.16, 1, 0.3, 1) both;
}

@keyframes card-enter {
  from {
    opacity: 0;
    transform: translateY(16px) scale(0.98);
  }
  to {
    opacity: 1;
    transform: translateY(0) scale(1);
  }
}

/* ─── Brand ─── */
.auth-brand {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 4px;
}

.auth-logo {
  width: 32px;
  height: 32px;
  color: var(--accent);
  flex-shrink: 0;
}

.auth-title {
  font-size: var(--fs-xl);
  font-weight: 700;
  color: var(--text-primary);
  letter-spacing: -0.02em;
  line-height: var(--lh-compact);
}

.auth-heading {
  font-size: var(--fs-2xl);
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 28px;
  line-height: var(--lh-compact);
}

/* ─── Form ─── */
.auth-form {
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.form-label {
  font-size: var(--fs-sm);
  font-weight: 500;
  color: var(--text-secondary);
  line-height: var(--lh-normal);
}

/* ─── Input Wrap (icon + input + toggle) ─── */
.input-wrap {
  position: relative;
  display: flex;
  align-items: center;
}

.input-icon {
  position: absolute;
  left: 12px;
  width: 18px;
  height: 18px;
  color: var(--text-muted);
  pointer-events: none;
  z-index: 1;
  transition: color var(--transition-fast);
}

.input-wrap:focus-within .input-icon {
  color: var(--accent);
}

.form-input {
  width: 100%;
  min-height: 44px;
  padding: 10px 12px;
  background: var(--input-bg);
  border: 1px solid var(--input-border);
  border-radius: var(--radius-sm);
  color: var(--text-primary);
  font-size: var(--fs-base);
  font-family: inherit;
  line-height: var(--lh-normal);
  outline: none;
  transition: border-color var(--transition-base), box-shadow var(--transition-base);
}

.form-input.has-icon {
  padding-left: 38px;
}

.form-input.has-toggle {
  padding-right: 40px;
}

.form-input::placeholder {
  color: var(--text-muted);
}

.form-input:focus {
  border-color: var(--accent);
  box-shadow: var(--focus-ring);
}

/* ─── Password Toggle ─── */
.toggle-password {
  position: absolute;
  right: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  width: 32px;
  height: 32px;
  border-radius: var(--radius-xs);
  color: var(--text-muted);
  cursor: pointer;
  transition: color var(--transition-fast), background var(--transition-fast);
  background: none;
  border: none;
  padding: 0;
}

.toggle-password:hover {
  color: var(--text-secondary);
  background: var(--bg-hover);
}

.toggle-password svg {
  width: 18px;
  height: 18px;
}

/* ─── Error ─── */
.form-error {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  font-size: var(--fs-sm);
  color: var(--error);
  padding: 10px 12px;
  background: var(--error-soft);
  border-radius: var(--radius-sm);
  border: 1px solid var(--error);
  border-color: color-mix(in srgb, var(--error) 20%, transparent);
  line-height: var(--lh-normal);
  animation: error-enter 0.25s ease-out both;
}

@keyframes error-enter {
  from {
    opacity: 0;
    transform: translateY(-4px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.error-icon {
  width: 16px;
  height: 16px;
  flex-shrink: 0;
  margin-top: 1px;
}

/* ─── Submit Button ─── */
.btn-submit {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  width: 100%;
  min-height: 44px;
  padding: 10px 16px;
  background: var(--accent);
  color: #ffffff;
  border: none;
  border-radius: var(--radius-sm);
  font-size: var(--fs-base);
  font-weight: 600;
  font-family: inherit;
  line-height: var(--lh-normal);
  cursor: pointer;
  transition: background var(--transition-base), transform var(--transition-fast),
    box-shadow var(--transition-base);
  margin-top: 4px;
}

.btn-submit:hover:not(:disabled) {
  background: var(--accent-hover);
  box-shadow: var(--accent-glow);
}

.btn-submit:active:not(:disabled) {
  transform: scale(0.98);
}

.btn-submit:disabled {
  opacity: 0.65;
  cursor: not-allowed;
}

/* Loading spinner */
.btn-loading-content {
  display: inline-flex;
  align-items: center;
  gap: 8px;
}

.spinner {
  width: 18px;
  height: 18px;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

/* ─── Footer ─── */
.auth-footer {
  margin-top: 24px;
  text-align: center;
  font-size: var(--fs-sm);
  color: var(--text-muted);
  line-height: var(--lh-normal);
}

.auth-footer a {
  color: var(--accent);
  font-weight: 500;
  transition: opacity var(--transition-fast);
}

.auth-footer a:hover {
  opacity: 0.8;
  text-decoration: none;
}

/* ─── Reduced Motion ─── */
@media (prefers-reduced-motion: reduce) {
  .auth-card {
    animation: none;
  }
  .bg-orb {
    animation: none;
  }
  .form-error {
    animation: none;
  }
  .spinner {
    animation: none;
    opacity: 0.5;
  }
}
</style>
