# POCO M3 (`citrus` / `chime`) KernelSU-Next 雲端編譯

此專案已預先整合：
- 從您的手機（LineageOS 24.0 `4.19.325-perf-cip135-st19`）提取的完整核心設定檔 `config`（來自 `/proc/config.gz`）
- **crDroid / Lineage 4.19.325** 核心原始碼（`crdroidandroid/android_kernel_xiaomi_chime`，`16.0` 分支）
- **KernelSU-Next (`legacy` 分支)**，啟用 `CONFIG_KSU_SYSCALL_TABLE_HOOK=y`（無須 Kprobes 或手動修改大量 Hook）
- **AnyKernel3** 自動打包成可刷入的 `.zip`（保留您原有的 `dtb` 與 `ramdisk`，僅替換 `Image.gz`）

## 使用步驟

1. **在 GitHub 建立一個新倉庫**（例如 `poco-m3-kernelsu-next`，建議設為 Public 或 Private 皆可）。
2. **推送此資料夾到 GitHub**：
   ```powershell
   cd c:\Users\吳軒丞\Downloads\citrus_ksu
   git remote add origin https://github.com/<你的帳號>/poco-m3-kernelsu-next.git
   git push -u origin main
   ```
3. **等待編譯完成**：
   - 推送後會自動觸發 GitHub Actions（`Build POCO M3 (citrus/chime) KernelSU-Next`）。
   - 也可以在 GitHub 網頁的 **Actions** 分頁手動點擊 **Run workflow**。
4. **下載並刷入**：
   - 編譯完成後，在該次 Workflow 的 **Artifacts** 下載 `POCO-M3-citrus-KernelSU-Next`。
   - **刷機前請務必備份目前的 `boot` 分區**（可透過 TWRP/OrangeFox 備份，或用 `adb`/Recovery 備份）。
   - 進入 Recovery（TWRP / OrangeFox / Lineage Recovery），直接刷入 `POCO-M3-citrus-KernelSU-Next-*.zip` 並重開機。
   - 開機後安裝 **KernelSU-Next Manager APK** 即可使用。
