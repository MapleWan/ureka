import { useToastStore } from "@/stores/toast";

export function useToast() {
  const store = useToastStore();

  return {
    info: (msg: string, duration?: number) => store.info(msg, duration),
    success: (msg: string, duration?: number) => store.success(msg, duration),
    warning: (msg: string, duration?: number) => store.warning(msg, duration),
    error: (msg: string, duration?: number) => store.error(msg, duration),
    /** 移除指定 toast */
    remove: (id: number) => store.removeToast(id),
  };
}
