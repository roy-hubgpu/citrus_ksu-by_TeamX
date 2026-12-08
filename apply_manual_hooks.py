#!/usr/bin/env python3
"""Apply static KernelSU-Next (legacy) manual hooks to Linux 4.19 (chime)."""

from pathlib import Path


def patch_once(path: str, old: str, new: str) -> None:
    p = Path(path)
    text = p.read_text()
    if new in text:
        print(f"[skip] already patched: {path}")
        return
    assert old in text, f"Target snippet not found in {path}:\n{old}"
    p.write_text(text.replace(old, new, 1))
    print(f"[ok] patched: {path}")


# 1. kernel/reboot.c - supercall hook (required for KernelSU-Next Manager detection)
patch_once(
    "kernel/reboot.c",
    """SYSCALL_DEFINE4(reboot, int, magic1, int, magic2, unsigned int, cmd,
\t\tvoid __user *, arg)
{
\tstruct pid_namespace *pid_ns = task_active_pid_ns(current);
\tchar buffer[256];
\tint ret = 0;""",
    """#ifdef CONFIG_KSU_MANUAL_HOOK
extern int ksu_handle_sys_reboot(int magic1, int magic2, unsigned int cmd, void __user **arg);
#endif

SYSCALL_DEFINE4(reboot, int, magic1, int, magic2, unsigned int, cmd,
\t\tvoid __user *, arg)
{
\tstruct pid_namespace *pid_ns = task_active_pid_ns(current);
\tchar buffer[256];
\tint ret = 0;

#ifdef CONFIG_KSU_MANUAL_HOOK
\tksu_handle_sys_reboot(magic1, magic2, cmd, &arg);
#endif""",
)

# 2. fs/exec.c - execveat hook (ksud init + sucompat)
patch_once(
    "fs/exec.c",
    """static int __do_execve_file(int fd, struct filename *filename,
\t\t\t    struct user_arg_ptr argv,
\t\t\t    struct user_arg_ptr envp,
\t\t\t    int flags, struct file *file)
{
\tchar *pathbuf = NULL;
\tstruct linux_binprm *bprm;
\tstruct files_struct *displaced;
\tint retval;""",
    """#ifdef CONFIG_KSU_MANUAL_HOOK
extern bool ksu_execveat_hook __read_mostly;
extern int ksu_handle_execveat_ksud(int *fd, struct filename **filename_ptr,
\t\t\t\t    struct user_arg_ptr *argv,
\t\t\t\t    struct user_arg_ptr *envp, int *flags);
extern int ksu_handle_execveat_sucompat(int *fd, struct filename **filename_ptr,
\t\t\t\t\tvoid *__never_use_argv, void *__never_use_envp,
\t\t\t\t\tint *__never_use_flags);
#endif

static int __do_execve_file(int fd, struct filename *filename,
\t\t\t    struct user_arg_ptr argv,
\t\t\t    struct user_arg_ptr envp,
\t\t\t    int flags, struct file *file)
{
\tchar *pathbuf = NULL;
\tstruct linux_binprm *bprm;
\tstruct files_struct *displaced;
\tint retval;

#ifdef CONFIG_KSU_MANUAL_HOOK
\tif (unlikely(ksu_execveat_hook))
\t\tksu_handle_execveat_ksud(&fd, &filename, &argv, &envp, &flags);
\telse
\t\tksu_handle_execveat_sucompat(&fd, &filename, &argv, &envp, &flags);
#endif""",
)

# 3. fs/open.c - faccessat hook (sucompat)
patch_once(
    "fs/open.c",
    """long do_faccessat(int dfd, const char __user *filename, int mode)
{
\tconst struct cred *old_cred;
\tstruct cred *override_cred;
\tstruct path path;
\tstruct inode *inode;
\tstruct vfsmount *mnt;
\tint res;
\tunsigned int lookup_flags = LOOKUP_FOLLOW;""",
    """#ifdef CONFIG_KSU_MANUAL_HOOK
extern int ksu_handle_faccessat(int *dfd, const char __user **filename_user,
\t\t\t\tint *mode, int *__unused_flags);
#endif

long do_faccessat(int dfd, const char __user *filename, int mode)
{
\tconst struct cred *old_cred;
\tstruct cred *override_cred;
\tstruct path path;
\tstruct inode *inode;
\tstruct vfsmount *mnt;
\tint res;
\tunsigned int lookup_flags = LOOKUP_FOLLOW;

#ifdef CONFIG_KSU_MANUAL_HOOK
\tksu_handle_faccessat(&dfd, &filename, &mode, NULL);
#endif""",
)

# 4. fs/stat.c - stat hook (sucompat)
patch_once(
    "fs/stat.c",
    """int vfs_statx(int dfd, const char __user *filename, int flags,
\t      struct kstat *stat, u32 request_mask)
{
\tstruct path path;
\tint error = -EINVAL;
\tunsigned int lookup_flags = LOOKUP_FOLLOW | LOOKUP_AUTOMOUNT;""",
    """#ifdef CONFIG_KSU_MANUAL_HOOK
extern int ksu_handle_stat(int *dfd, const char __user **filename_user, int *flags);
#endif

int vfs_statx(int dfd, const char __user *filename, int flags,
\t      struct kstat *stat, u32 request_mask)
{
\tstruct path path;
\tint error = -EINVAL;
\tunsigned int lookup_flags = LOOKUP_FOLLOW | LOOKUP_AUTOMOUNT;

#ifdef CONFIG_KSU_MANUAL_HOOK
\tksu_handle_stat(&dfd, &filename, &flags);
#endif""",
)

# 5. drivers/input/input.c - volume down safe mode hook
patch_once(
    "drivers/input/input.c",
    """void input_event(struct input_dev *dev,
\t\t unsigned int type, unsigned int code, int value)
{
\tunsigned long flags;""",
    """#ifdef CONFIG_KSU_MANUAL_HOOK
extern bool ksu_input_hook __read_mostly;
extern int ksu_handle_input_handle_event(unsigned int *type, unsigned int *code, int *value);
#endif

void input_event(struct input_dev *dev,
\t\t unsigned int type, unsigned int code, int value)
{
\tunsigned long flags;

#ifdef CONFIG_KSU_MANUAL_HOOK
\tif (unlikely(ksu_input_hook))
\t\tksu_handle_input_handle_event(&type, &code, &value);
#endif""",
)

print("All manual hooks applied successfully.")
