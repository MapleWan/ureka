import { ref } from "vue";
import { defineStore } from "pinia";

export interface ToastMessage {
  id: number;
  type: "info" | "success" | "warning" | "error";
  message: string;
  duration: number;
}

let nextId = 0;

export const useToastStore = defineStore("toast", () => {
  const toasts = ref<ToastMessage[]>([]);

  function addToast(
    type: ToastMessage["type"],
    message: string,
    duration = 3000
  ) {
    const id = nextId++;
    const toast: ToastMessage = { id, type, message, duration };
    toasts.value.push(toast);

    if (duration > 0) {
      setTimeout(() => {
        removeToast(id);
      }, duration);
    }

    return id;
  }

  function removeToast(id: number) {
    toasts.value = toasts.value.filter((t) => t.id !== id);
  }

  function info(message: string, duration?: number) {
    return addToast("info", message, duration);
  }

  function success(message: string, duration?: number) {
    return addToast("success", message, duration);
  }

  function warning(message: string, duration?: number) {
    return addToast("warning", message, duration);
  }

  function error(message: string, duration?: number) {
    return addToast("error", message, duration);
  }

  return {
    toasts,
    addToast,
    removeToast,
    info,
    success,
    warning,
    error,
  };
});
