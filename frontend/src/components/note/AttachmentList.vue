<script setup lang="ts">
import { ref } from "vue";
import { useAttachmentsStore } from "@/stores/attachments";
import BaseModal from "@/components/common/BaseModal.vue";

const props = withDefaults(defineProps<{
  readonly?: boolean;
}>(), {
  readonly: false,
});

const attachmentsStore = useAttachmentsStore();
const deleteTarget = ref<string | null>(null);
const showConfirm = ref(false);

function confirmDelete(id: string) {
  deleteTarget.value = id;
  showConfirm.value = true;
}

async function doDelete() {
  if (!deleteTarget.value) return;
  await attachmentsStore.deleteAttachment(deleteTarget.value);
  deleteTarget.value = null;
  showConfirm.value = false;
}

function cancelDelete() {
  deleteTarget.value = null;
  showConfirm.value = false;
}
</script>

<template>
  <div class="attachment-list">
    <h4 class="panel-section-title">附件</h4>

    <!-- 加载中 -->
    <div v-if="attachmentsStore.isLoading" class="attachment-empty">
      <span class="loading-text">加载中...</span>
    </div>

    <!-- 空状态 -->
    <div v-else-if="attachmentsStore.currentAttachments.length === 0" class="attachment-empty">
      <span class="empty-icon">📎</span>
      <p class="empty-text">暂无附件</p>
      <p v-if="!props.readonly" class="empty-hint">拖拽或粘贴文件到编辑器即可上传</p>
    </div>

    <!-- 附件列表 -->
    <ul v-else class="attachment-items">
      <li
        v-for="att in attachmentsStore.currentAttachments"
        :key="att.id"
        class="attachment-item"
        :title="att.original_name"
      >
        <a
          :href="attachmentsStore.getDownloadUrl(att.id, att.original_name)"
          :download="att.original_name"
          class="attachment-link"
        >
          <span class="attachment-icon">{{ getFileIcon(att.mime_type) }}</span>
          <span class="attachment-info">
            <span class="attachment-name">{{ att.original_name }}</span>
            <span class="attachment-meta">
              {{ attachmentsStore.getTypeLabel(att.mime_type) }} · {{ attachmentsStore.formatSize(att.size) }}
            </span>
          </span>
        </a>
        <button
          v-if="!props.readonly"
          class="attachment-delete-btn"
          title="删除附件"
          @click.prevent="confirmDelete(att.id)"
        >
          ✕
        </button>
      </li>
    </ul>

    <!-- 删除确认 -->
    <BaseModal v-if="showConfirm" :open="showConfirm" @close="cancelDelete">
      <div class="confirm-dialog">
        <p>确定要删除此附件吗？此操作不可撤销。</p>
        <div class="confirm-actions">
          <button class="btn-cancel" @click="cancelDelete">取消</button>
          <button class="btn-danger" @click="doDelete">删除</button>
        </div>
      </div>
    </BaseModal>
  </div>
</template>

<script lang="ts">
function getFileIcon(mimeType: string): string {
  if (mimeType.startsWith("image/")) return "🖼️";
  if (mimeType === "application/pdf") return "📄";
  if (mimeType.startsWith("text/")) return "📝";
  if (mimeType.includes("zip") || mimeType.includes("tar") || mimeType.includes("gzip"))
    return "📦";
  return "📎";
}
</script>

<style scoped>
.panel-section-title {
  font-size: var(--fs-xs, 12px);
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  color: var(--text-muted);
  margin-bottom: 8px;
  padding-bottom: 4px;
  border-bottom: 1px solid var(--border-color);
}

.attachment-empty {
  text-align: center;
  padding: 16px 8px;
}

.empty-icon {
  font-size: 24px;
  opacity: 0.5;
}

.empty-text {
  margin-top: 4px;
  font-size: var(--fs-sm, 13px);
  color: var(--text-secondary);
}

.empty-hint {
  margin-top: 2px;
  font-size: var(--fs-xs, 11px);
  color: var(--text-muted);
}

.loading-text {
  font-size: var(--fs-sm, 13px);
  color: var(--text-muted);
}

.attachment-items {
  list-style: none;
  margin: 0;
  padding: 0;
}

.attachment-item {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px 4px;
  border-radius: var(--radius-sm, 4px);
  transition: background-color 0.15s;
}

.attachment-item:hover {
  background-color: var(--bg-hover);
}

.attachment-link {
  display: flex;
  align-items: center;
  gap: 8px;
  flex: 1;
  min-width: 0;
  text-decoration: none;
  color: inherit;
}

.attachment-icon {
  font-size: 18px;
  flex-shrink: 0;
}

.attachment-info {
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.attachment-name {
  font-size: var(--fs-sm, 13px);
  color: var(--text-primary);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.attachment-meta {
  font-size: var(--fs-xs, 11px);
  color: var(--text-muted);
}

.attachment-delete-btn {
  flex-shrink: 0;
  width: 22px;
  height: 22px;
  border: none;
  background: transparent;
  color: var(--text-muted);
  font-size: 12px;
  cursor: pointer;
  border-radius: var(--radius-sm, 4px);
  display: flex;
  align-items: center;
  justify-content: center;
  opacity: 0;
  transition: opacity 0.15s, color 0.15s, background-color 0.15s;
}

.attachment-item:hover .attachment-delete-btn {
  opacity: 1;
}

.attachment-delete-btn:hover {
  color: var(--danger, #e74c3c);
  background-color: var(--bg-danger, rgba(231, 76, 60, 0.1));
}

.confirm-dialog {
  padding: 8px 0;
}

.confirm-dialog p {
  margin-bottom: 16px;
  font-size: var(--fs-md, 15px);
  color: var(--text-primary);
}

.confirm-actions {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
}

.btn-cancel,
.btn-danger {
  padding: 6px 16px;
  border-radius: var(--radius-md, 6px);
  font-size: var(--fs-sm, 13px);
  cursor: pointer;
  border: 1px solid var(--border-color);
}

.btn-cancel {
  background: var(--bg-secondary);
  color: var(--text-primary);
}

.btn-danger {
  background: var(--danger, #e74c3c);
  color: #fff;
  border-color: var(--danger, #e74c3c);
}
</style>
