/*
 * FGNG register-import runtime probe for GTA VI PPSA01547 / 01.003.001.
 * SPDX-License-Identifier: GPL-3.0-or-later
 *
 * READ-ONLY: observes process metadata and reads a few import-stub addresses.
 * It never writes to the game, patches instructions, or installs hooks.
 */
#include <sys/types.h>
#include <sys/sysctl.h>
#include <sys/user.h>

#include <ps5/kernel.h>
#include <ps5/mdbg.h>

#include <errno.h>
#include <inttypes.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <unistd.h>
#include <fcntl.h>

#define TITLE_ID "PPSA01547"
#define OUT_PATH "/data/fgng-register-probe.txt"

#define REG_STUB       0x8f0b8d0ull
#define REG_SLOT       0xa38aaa0ull
#define SOURCE_STUB    0x8ec78d0ull
#define SOURCE_SLOT    0xa346b20ull
#define IMAGE_END      0xe6e4000ull
#define SCAN_START     0x8ee00000ull
#define SCAN_BYTES     0x00400000ull
#define SCAN_CHUNK     0x00010000u

typedef struct app_info {
    uint32_t app_id;
    uint64_t unknown1;
    uint32_t app_type;
    char title_id[10];
    char unknown2[0x3c];
} app_info_t;

typedef struct notify_request {
    char useless1[45];
    char message[3075];
} notify_request_t;

int sceKernelGetAppInfo(pid_t pid, app_info_t *info);
int sceKernelSendNotificationRequest(int device, notify_request_t *req, size_t size, int flags);

static FILE *g_log;

static void notify(const char *s)
{
    notify_request_t r;
    memset(&r, 0, sizeof r);
    snprintf(r.message, sizeof r.message, "%s", s);
    (void)sceKernelSendNotificationRequest(0, &r, sizeof r, 0);
}

static void log_line(const char *fmt, ...)
{
    va_list ap;
    va_start(ap, fmt);
    if (g_log) {
        vfprintf(g_log, fmt, ap);
        fputc('\n', g_log);
        fflush(g_log);
        fsync(fileno(g_log));
    }
    va_end(ap);
}

static void acquire_rights(void)
{
    static const uint8_t caps[16] = {
        0xff,0xff,0xff,0xff,0xff,0xff,0xff,0xff,
        0xff,0xff,0xff,0xff,0xff,0xff,0xff,0xff
    };
    const uint64_t want = 0x4800000000010003ull;
    uint64_t have = kernel_get_ucred_authid(getpid());
    if (have != want) {
        (void)kernel_set_ucred_authid(getpid(), want);
        (void)kernel_set_ucred_caps(getpid(), caps);
    }
    log_line("rights authid_before=%016" PRIx64 " authid_after=%016" PRIx64,
             have, kernel_get_ucred_authid(getpid()));
}

static pid_t find_target(void)
{
    int mib[4] = { CTL_KERN, KERN_PROC, KERN_PROC_PROC, 0 };
    size_t len = 0;
    if (sysctl(mib, 4, NULL, &len, NULL, 0) != 0 || len == 0)
        return 0;
    if (len > SIZE_MAX - len / 4)
        return 0;
    len += len / 4;
    uint8_t *buf = malloc(len);
    if (!buf)
        return 0;
    if (sysctl(mib, 4, buf, &len, NULL, 0) != 0) {
        free(buf);
        return 0;
    }
    pid_t found = 0;
    for (uint8_t *p = buf; p + sizeof(int) <= buf + len;) {
        const struct kinfo_proc *ki = (const struct kinfo_proc *)p;
        if (ki->ki_structsize <= 0)
            break;
        if (ki->ki_stat != SZOMB && !(ki->ki_flag & P_WEXIT) &&
            strstr(ki->ki_comm, "eboot") != NULL) {
            app_info_t info;
            memset(&info, 0, sizeof info);
            if (sceKernelGetAppInfo(ki->ki_pid, &info) == 0 &&
                memcmp(info.title_id, TITLE_ID, 9) == 0) {
                found = ki->ki_pid;
                break;
            }
        }
        if ((size_t)ki->ki_structsize > (size_t)(buf + len - p))
            break;
        p += ki->ki_structsize;
    }
    free(buf);
    return found;
}

/* Same read order as FGNG: debugger copyout first, kernel proc copyout as fallback. */
static int read_process(pid_t pid, uint64_t at, void *out, size_t n,
                        int *mdbg_rc, int *kernel_rc)
{
    *mdbg_rc = mdbg_copyout(pid, (intptr_t)at, out, n);
    if (*mdbg_rc == 0) {
        *kernel_rc = 0;
        return 0;
    }
    *kernel_rc = kernel_proc_copyout(pid, (intptr_t)at, out, n);
    return *kernel_rc == 0 ? 0 : -1;
}

static void hex_bytes(const uint8_t *b, size_t n, char *out, size_t cap)
{
    size_t used = 0;
    if (!cap) return;
    out[0] = '\0';
    for (size_t i = 0; i < n && used + 3 < cap; i++) {
        int k = snprintf(out + used, cap - used, "%s%02x", i ? " " : "", b[i]);
        if (k < 0) break;
        used += (size_t)k;
    }
}

static void inspect_import(pid_t pid, uint64_t base, const char *label,
                           uint64_t stub_off, uint64_t slot_off)
{
    uint8_t b[6] = {0};
    uint64_t slot = 0;
    int mr = 0, kr = 0, sr_m = 0, sr_k = 0;
    const uint64_t stub_at = base + stub_off;
    const uint64_t slot_at = base + slot_off;
    const int rc = read_process(pid, stub_at, b, sizeof b, &mr, &kr);
    int32_t disp = 0;
    uint64_t calc = 0;
    char bytes[32];
    hex_bytes(b, sizeof b, bytes, sizeof bytes);
    if (rc == 0 && b[0] == 0xff && b[1] == 0x25) {
        memcpy(&disp, b + 2, sizeof disp);
        calc = stub_at + 6 + (int64_t)disp;
    }
    const int slot_rc = read_process(pid, slot_at, &slot, sizeof slot, &sr_m, &sr_k);
    log_line("%s base=%016" PRIx64 " stub_off=%08" PRIx64
             " stub_at=%016" PRIx64 " read_rc=%d mdbg=%d kernel=%d bytes=[%s]"
             " disp=%08x calculated_target=%016" PRIx64,
             label, base, stub_off, stub_at, rc, mr, kr, bytes, (uint32_t)disp, calc);
    log_line("%s slot_off=%08" PRIx64 " slot_at=%016" PRIx64
             " read_rc=%d mdbg=%d kernel=%d value=%016" PRIx64,
             label, slot_off, slot_at, slot_rc, sr_m, sr_k, slot);
    log_line("%s shape=%s target_match=%s slot_nonzero=%s",
             label,
             (rc == 0 && b[0] == 0xff && b[1] == 0x25) ? "FF25" : "NO",
             (rc == 0 && calc == slot_at) ? "yes" : "no",
             (slot_rc == 0 && slot != 0) ? "yes" : "no");
}

static void scan_for_register_stub(pid_t pid, uint64_t base)
{
    uint8_t *buf = malloc(SCAN_CHUNK + 16);
    if (!buf) {
        log_line("scan allocation failed");
        return;
    }
    const uint64_t wanted_slot = base + REG_SLOT;
    unsigned exact = 0, slot_matches = 0, ff25_count = 0;
    uint64_t first_exact = 0, first_slot = 0;
    for (uint64_t off = SCAN_START; off < SCAN_START + SCAN_BYTES; off += SCAN_CHUNK) {
        int mr = 0, kr = 0;
        size_t n = (size_t)((SCAN_START + SCAN_BYTES - off) < SCAN_CHUNK
                            ? (SCAN_START + SCAN_BYTES - off) : SCAN_CHUNK);
        if (read_process(pid, base + off, buf, n, &mr, &kr) != 0) {
            log_line("scan read failed off=%08" PRIx64 " mdbg=%d kernel=%d", off, mr, kr);
            continue;
        }
        for (size_t i = 0; i + 6 <= n; i++) {
            if (buf[i] != 0xff || buf[i + 1] != 0x25)
                continue;
            ff25_count++;
            int32_t d = 0;
            memcpy(&d, buf + i + 2, 4);
            const uint64_t at = base + off + i;
            const uint64_t target = at + 6 + (int64_t)d;
            if (target == wanted_slot) {
                if (!slot_matches) first_slot = off + i;
                slot_matches++;
            }
            static const uint8_t known[6] = {0xff,0x25,0xca,0xf1,0x47,0x01};
            if (memcmp(buf + i, known, sizeof known) == 0) {
                if (!exact) first_exact = off + i;
                exact++;
            }
        }
    }
    log_line("scan range=%08" PRIx64 "..%08" PRIx64
             " ff25_count=%u exact_known_signature_count=%u first_exact=%08" PRIx64
             " slot_target_match_count=%u first_slot_match=%08" PRIx64,
             SCAN_START, SCAN_START + SCAN_BYTES, ff25_count, exact, first_exact,
             slot_matches, first_slot);
    free(buf);
}

static void run_probe(pid_t pid)
{
    int closing = 0;
    int mib[4] = { CTL_KERN, KERN_PROC, KERN_PROC_PID, (int)pid };
    uint8_t kbuf[8192];
    size_t klen = sizeof kbuf;
    if (sysctl(mib, 4, kbuf, &klen, NULL, 0) == 0 && klen >= sizeof(struct kinfo_proc)) {
        const struct kinfo_proc *ki = (const struct kinfo_proc *)kbuf;
        closing = ki->ki_stat == SZOMB || (ki->ki_flag & P_WEXIT);
    }
    log_line("target pid=%d closing=%d title_id=%s fw=%08x", (int)pid, closing,
             TITLE_ID, kernel_get_fw_version());

    uint64_t base = (uint64_t)kernel_dynlib_mapbase_addr(pid, 0);
    log_line("mapbase module0=%016" PRIx64 " pid=%d", base, (int)pid);
    if (!base) {
        log_line("mapbase is zero; cannot test profile offsets");
        return;
    }

    /* The exact offsets embedded in the delivered rebased payload. */
    inspect_import(pid, base, "target", REG_STUB, REG_SLOT);
    /* Raw PR #279 source offsets and common +/-0x400000 base-offset candidates. */
    inspect_import(pid, base, "pr_source", SOURCE_STUB, SOURCE_SLOT);
    inspect_import(pid, base, "target_minus_400000", REG_STUB - 0x400000, REG_SLOT - 0x400000);
    inspect_import(pid, base, "target_plus_400000", REG_STUB + 0x400000, REG_SLOT + 0x400000);

    /* Look around the expected import for a copy relocated to a nearby address. */
    scan_for_register_stub(pid, base);
}

int main(void)
{
    g_log = fopen(OUT_PATH, "w");
    if (!g_log)
        return 1;
    log_line("FGNG register-import probe: read-only; no game writes, hooks or patches");
    log_line("expected title=%s version=01.003.001 stub=%08" PRIx64 " slot=%08" PRIx64,
             TITLE_ID, REG_STUB, REG_SLOT);
    acquire_rights();
    notify("FGNG register probe loaded. Start GTA VI PPSA01547; this probe only reads memory.");

    pid_t last_pid = 0;
    for (unsigned t = 0; t < 180; t++) {
        pid_t pid = find_target();
        if (pid > 0 && pid != last_pid) {
            last_pid = pid;
            log_line("game process found pid=%d at +%u seconds", (int)pid, t);
            run_probe(pid);
            notify("FGNG register probe finished. Read /data/fgng-register-probe.txt.");
            break;
        }
        usleep(1000000);
    }
    log_line("probe complete; no game memory was modified");
    fclose(g_log);
    g_log = NULL;
    return 0;
}
