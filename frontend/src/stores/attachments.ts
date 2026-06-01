import { defineStore } from "pinia";
import { ref } from "vue";
import api from "@/utils/api";
import type { Attachment } from "@/types";

export const useAttachmentsStore = defineStore("attachments", () => {
  const currentAttachments = ref<Attachment[]>([]);
  const isUploading = ref(false);
  const isLoading = ref(false);
  const error = ref<string | null>(null);

  /** 上传文件（可关联笔记） */
  async function uploadFile(file: File, noteId?: string): Promise<Attachment | null> {
    isUploading.value = true;
    error.value = null;
    try {
      const formData = new FormData();
      formData.append("file", file);

      const queryParams = noteId ? `?note_id=${noteId}` : "";
      const data = await api.upload<Attachment>(
        `/attachments${queryParams}`,
        formData
      );
      currentAttachments.value.unshift(data);
      return data;
    } catch (e: unknown) {
      error.value = e instanceof Error ? e.message : "上传失败";
      return null;
    } finally {
      isUploading.value = false;
    }
  }

  /** 获取笔记的附件列表 */
  async function fetchAttachments(noteId: string) {
    isLoading.value = true;
    error.value = null;
    try {
      const data = await api.get<Attachment[]>(
        `/notes/${noteId}/attachments`
      );
      currentAttachments.value = data;
    } catch (e: unknown) {
      error.value = e instanceof Error ? e.message : "加载附件失败";
      currentAttachments.value = [];
    } finally {
      isLoading.value = false;
    }
  }

  /** 获取附件列表（通用，可按 note_id 过滤） */
  async function fetchAllAttachments(noteId?: string) {
    isLoading.value = true;
    error.value = null;
    try {
      const query = noteId ? `?note_id=${noteId}` : "";
      const data = await api.get<Attachment[]>(`/attachments${query}`);
      currentAttachments.value = data;
    } catch (e: unknown) {
      error.value = e instanceof Error ? e.message : "加载附件失败";
      currentAttachments.value = [];
    } finally {
      isLoading.value = false;
    }
  }

  /** 删除附件 */
  async function deleteAttachment(id: string): Promise<boolean> {
    error.value = null;
    try {
      await api.del(`/attachments/${id}`);
      currentAttachments.value = currentAttachments.value.filter(
        (a) => a.id !== id
      );
      return true;
    } catch (e: unknown) {
      error.value = e instanceof Error ? e.message : "删除失败";
      return false;
    }
  }

  /** 获取附件公开直链 URL（/files/{id}/{filename}，无需认证） */
  function getDownloadUrl(id: string, originalName?: string): string {
    const base = api.getBaseUrl();
    const name = originalName || "file";
    return `${base}/files/${id}/${encodeURIComponent(name)}`;
  }

  /** 将文件大小格式化为人类可读格式 */
  function formatSize(bytes: number): string {
    if (bytes < 1024) return `${bytes} B`;
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
    return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
  }

  /** 根据 MIME 类型返回文件类型标签 */
  function getTypeLabel(mimeType: string): string {
    if (mimeType.startsWith("image/")) return "图片";
    if (mimeType === "application/pdf") return "PDF";
    if (mimeType.startsWith("text/")) return "文本";
    if (mimeType.includes("zip") || mimeType.includes("tar") || mimeType.includes("gzip"))
      return "压缩包";
    return "文件";
  }

  function reset() {
    currentAttachments.value = [];
    isUploading.value = false;
    isLoading.value = false;
    error.value = null;
  }

  return {
    currentAttachments,
    isUploading,
    isLoading,
    error,
    uploadFile,
    fetchAttachments,
    fetchAllAttachments,
    deleteAttachment,
    getDownloadUrl,
    formatSize,
    getTypeLabel,
    reset,
  };
});
