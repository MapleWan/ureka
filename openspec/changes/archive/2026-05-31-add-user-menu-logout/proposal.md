# 添加用户菜单与退出登录

## Why

Header 右侧的用户头像区域目前是 `?` 占位符，用户登录后无法看到自己的身份，也没有退出登录的入口。

## What Changes

- **AppHeader.vue**：`?` 占位替换为真实用户菜单——登录后显示用户名 + 下拉菜单（Settings / Sign out），未登录时显示 "Sign in" 链接
- 复用已有的 `BaseDropdown.vue` 组件

## Capabilities

### Modified Capabilities

- `frontend-auth`: AppHeader 用户菜单，复用 AuthStore 的 user/logout
