/*
 * FGNG GTA VI diagnostic payload — PPSA01547
 * SPDX-License-Identifier: GPL-3.0-or-later
 *
 * Diagnostic only. It checks whether a process with Title ID PPSA01547 is
 * running and reports its PID. It NEVER reads or writes the game's memory,
 * installs hooks, or changes game code.
 */
#include <sys/types.h>
#include <sys/sysctl.h>
#include <sys/user.h>

#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <fcntl.h>

#define TARGET_TITLE_ID "PPSA01547"
#define STATUS_PATH "/data/fgng-gta6-diagnostic.txt"

typedef struct app_info {
    uint32_t app_id;
    uint64_t unknown1;
    uint32_t app_type;
    char title_id[10];
    char unknown2[0x3c];
} app_info_t;

int sceKernelGetAppInfo(pid_t pid, app_info_t *info);

typedef struct notify_request {
    char useless1[45];
    char message[3075];
} notify_request_t;

int sceKernelSendNotificationRequest(int device, notify_request_t *req, size_t size, int flags);

static void notify(const char *message)
{
    notify_request_t req;
    memset(&req, 0, sizeof(req));
    snprintf(req.message, sizeof(req.message), "%s", message);
    (void)sceKernelSendNotificationRequest(0, &req, sizeof(req), 0);
}

static void write_status(const char *state, pid_t pid, const char *detail)
{
    char text[512];
    int n = snprintf(text, sizeof(text),
        "FGNG GTA VI diagnostic\n"
        "target_title_id=%s\n"
        "state=%s\n"
        "pid=%d\n"
        "detail=%s\n"
        "game_memory_modified=no\n"
        "frame_generation=not_loaded\n",
        TARGET_TITLE_ID, state, (int)pid, detail ? detail : "");
    int fd = open(STATUS_PATH, O_WRONLY | O_CREAT | O_TRUNC, 0666);
    if (fd >= 0) {
        if (n > 0)
            (void)write(fd, text, (size_t)n);
        close(fd);
    }
}

static pid_t find_target(char *detail, size_t detail_size)
{
    int mib[4] = { CTL_KERN, KERN_PROC, KERN_PROC_PROC, 0 };
    size_t len = 0;

    if (sysctl(mib, 4, NULL, &len, NULL, 0) != 0 || len == 0) {
        snprintf(detail, detail_size, "sysctl process-list size query failed");
        return 0;
    }

    if (len > SIZE_MAX - len / 4) {
        snprintf(detail, detail_size, "process list size overflow");
        return 0;
    }
    len += len / 4;

    uint8_t *buffer = malloc(len);
    if (!buffer) {
        snprintf(detail, detail_size, "out of memory");
        return 0;
    }

    if (sysctl(mib, 4, buffer, &len, NULL, 0) != 0) {
        free(buffer);
        snprintf(detail, detail_size, "sysctl process-list read failed");
        return 0;
    }

    pid_t found = 0;
    for (uint8_t *p = buffer; p + sizeof(int) <= buffer + len;) {
        const struct kinfo_proc *ki = (const struct kinfo_proc *)p;
        if (ki->ki_structsize <= 0)
            break;

        const int closing = ki->ki_stat == SZOMB || (ki->ki_flag & P_WEXIT) != 0;
        if (!closing && strstr(ki->ki_comm, "eboot") != NULL) {
            app_info_t info;
            memset(&info, 0, sizeof(info));
            if (sceKernelGetAppInfo(ki->ki_pid, &info) == 0 &&
                memcmp(info.title_id, TARGET_TITLE_ID, 9) == 0) {
                found = ki->ki_pid;
                snprintf(detail, detail_size,
                         "matching eboot process found; runtime content version is not exposed by this check");
                break;
            }
        }

        if ((size_t)ki->ki_structsize > (size_t)(buffer + len - p))
            break;
        p += ki->ki_structsize;
    }

    free(buffer);
    return found;
}

int main(void)
{
    char detail[256];
    int announced = 0;

    write_status("waiting_for_gta6", 0,
        "diagnostic payload is active; no game memory writes are performed");
    notify("FGNG diagnostic loaded. Waiting for GTA VI PPSA01547. No game memory will be modified.");

    for (;;) {
        detail[0] = '\0';
        pid_t pid = find_target(detail, sizeof(detail));

        if (pid > 0) {
            char message[256];
            snprintf(message, sizeof(message),
                "FGNG diagnostic: GTA VI PPSA01547 detected (PID %d). No hooks or frame generation loaded.",
                (int)pid);
            write_status("target_detected", pid, detail);
            if (!announced) {
                notify(message);
                announced = 1;
            }
        } else {
            write_status("waiting_for_gta6", 0,
                detail[0] ? detail : "no eboot process with Title ID PPSA01547 was found");
            announced = 0;
        }

        sleep(2);
    }

    return 0;
}
