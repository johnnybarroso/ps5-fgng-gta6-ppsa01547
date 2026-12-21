/*
 * FGNG GTA VI register-import probe. READ-ONLY: no game writes or hooks.
 * SPDX-License-Identifier: GPL-3.0-or-later
 */
#include <sys/types.h>
#include <sys/sysctl.h>
#include <sys/user.h>
#include <ps5/kernel.h>
#include <ps5/mdbg.h>
#include <inttypes.h>
#include <stdarg.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <fcntl.h>

#define TITLE_ID "PPSA01547"
#define OUT_PATH "/data/fgng-register-probe.txt"
#define REG_STUB 0x8f0b8d0ull
#define REG_SLOT 0xa38aaa0ull
#define SOURCE_STUB 0x8ec78d0ull
#define SOURCE_SLOT 0xa346b20ull
#define SCAN_START 0x08ee0000ull
#define SCAN_BYTES 0x00400000ull
#define SCAN_CHUNK 0x00010000u

typedef struct app_info {
    uint32_t app_id; uint64_t unknown1; uint32_t app_type;
    char title_id[10]; char unknown2[0x3c];
} app_info_t;
typedef struct notify_request { char useless1[45]; char message[3075]; } notify_request_t;
int sceKernelGetAppInfo(pid_t pid, app_info_t *info);
int sceKernelSendNotificationRequest(int device, notify_request_t *req, size_t size, int flags);
static FILE *logf;

static void note(const char *s) {
    notify_request_t r; memset(&r,0,sizeof r);
    snprintf(r.message,sizeof r.message,"%s",s);
    (void)sceKernelSendNotificationRequest(0,&r,sizeof r,0);
}
static void out(const char *fmt, ...) {
    va_list ap; va_start(ap,fmt);
    if (logf) { vfprintf(logf,fmt,ap); fputc('\n',logf); fflush(logf); fsync(fileno(logf)); }
    va_end(ap);
}
static void rights(void) {
    static const uint8_t caps[16]={255,255,255,255,255,255,255,255,255,255,255,255,255,255,255,255};
    const uint64_t authid=0x4800000000010003ull;
    uint64_t before=kernel_get_ucred_authid(getpid());
    if(before!=authid){(void)kernel_set_ucred_authid(getpid(),authid);(void)kernel_set_ucred_caps(getpid(),caps);}
    out("rights before=%016" PRIx64 " after=%016" PRIx64,before,kernel_get_ucred_authid(getpid()));
}
static pid_t find_game(void) {
    int mib[4] = { CTL_KERN, KERN_PROC, KERN_PROC_PROC, 0 };
    size_t len = 0;
    if (sysctl(mib, 4, NULL, &len, NULL, 0) != 0 || len == 0 || len > SIZE_MAX - len / 4)
        return 0;
    len += len / 4;
    uint8_t *buf = malloc(len);
    if (!buf) return 0;
    if (sysctl(mib, 4, buf, &len, NULL, 0) != 0) { free(buf); return 0; }
    pid_t found = 0;
    for (uint8_t *p = buf; p + sizeof(int) <= buf + len;) {
        const struct kinfo_proc *ki = (const struct kinfo_proc *)p;
        if (ki->ki_structsize <= 0) break;
        const int closing = ki->ki_stat == SZOMB || (ki->ki_flag & P_WEXIT) != 0;
        if (!closing && strstr(ki->ki_comm, "eboot") != NULL) {
            app_info_t info;
            memset(&info, 0, sizeof info);
            const int app_rc = sceKernelGetAppInfo(ki->ki_pid, &info);
            if (app_rc == 0) {
                /* Match FGNG's loader: firmware changes the field's position in app_info_t. */
                for (size_t o = 0; o + 9 <= sizeof info; o++) {
                    if (memcmp((const char *)&info + o, TITLE_ID, 9) == 0) {
                        found = ki->ki_pid;
                        out("appinfo_match pid=%d comm=%.19s title_offset=%zu", (int)ki->ki_pid, ki->ki_comm, o);
                        break;
                    }
                }
            } else {
                out("appinfo_unavailable pid=%d comm=%.19s rc=%08x", (int)ki->ki_pid, ki->ki_comm, (unsigned)app_rc);
            }
        }
        if ((size_t)ki->ki_structsize > (size_t)(buf + len - p)) break;
        p += ki->ki_structsize;
    }
    free(buf);
    return found;
}
static int rd(pid_t pid,uint64_t at,void *buf,size_t n,int *mr,int *kr){
    *mr=mdbg_copyout(pid,(intptr_t)at,buf,n);
    if(*mr==0){*kr=0;return 0;}
    *kr=kernel_proc_copyout(pid,(intptr_t)at,buf,n);
    return *kr==0?0:-1;
}
static void bytestr(const uint8_t *b,size_t n,char *s,size_t cap){
    size_t u=0;if(!cap)return;s[0]=0;
    for(size_t i=0;i<n&&u+3<cap;i++){int z=snprintf(s+u,cap-u,"%s%02x",i?" ":"",b[i]);if(z<0)break;u+=(size_t)z;}
}
static void inspect(pid_t pid,uint64_t base,const char *name,uint64_t so,uint64_t sloto){
    uint8_t b[6]={0};uint64_t slot=0;int mr=0,kr=0,sm=0,sk=0;
    uint64_t at=base+so,slotat=base+sloto;int rc=rd(pid,at,b,6,&mr,&kr);
    int32_t d=0;uint64_t target=0;if(!rc&&b[0]==0xff&&b[1]==0x25){memcpy(&d,b+2,4);target=at+6+(int64_t)d;}
    int src=rd(pid,slotat,&slot,8,&sm,&sk);char h[32];bytestr(b,6,h,sizeof h);
    out("%s stub_offset=%08" PRIx64 " address=%016" PRIx64 " rc=%d mdbg=%d kernel=%d bytes=%s disp=%08x target=%016" PRIx64,
        name,so,at,rc,mr,kr,h,(uint32_t)d,target);
    out("%s slot_offset=%08" PRIx64 " address=%016" PRIx64 " rc=%d mdbg=%d kernel=%d value=%016" PRIx64
        " shape=%s target_matches_slot=%s",name,sloto,slotat,src,sm,sk,slot,
        (!rc&&b[0]==0xff&&b[1]==0x25)?"FF25":"NO",(!rc&&target==slotat)?"yes":"no");
}
static void scan(pid_t pid,uint64_t base){
    uint8_t *b=malloc(SCAN_CHUNK);if(!b){out("scan allocation failed");return;}
    unsigned ff=0,exact=0,slotmatch=0;uint64_t first_exact=0,first_slot=0;uint64_t wanted=base+REG_SLOT;
    for(uint64_t off=SCAN_START;off<SCAN_START+SCAN_BYTES;off+=SCAN_CHUNK){
        int mr=0,kr=0; if(rd(pid,base+off,b,SCAN_CHUNK,&mr,&kr)){out("scan read failed offset=%08" PRIx64 " mdbg=%d kernel=%d",off,mr,kr);continue;}
        for(size_t i=0;i+6<=SCAN_CHUNK;i++){
            if(b[i]!=0xff||b[i+1]!=0x25)continue;ff++;
            int32_t d;memcpy(&d,b+i+2,4);uint64_t at=base+off+i;
            if(at+6+(int64_t)d==wanted){if(!slotmatch)first_slot=off+i;slotmatch++;}
            if(b[i+2]==0xca&&b[i+3]==0xf1&&b[i+4]==0x47&&b[i+5]==0x01){if(!exact)first_exact=off+i;exact++;}
        }
    }
    out("scan offsets=%08" PRIx64 "..%08" PRIx64 " ff25=%u signature_count=%u first_signature=%08" PRIx64
        " target_slot_matches=%u first_target_match=%08" PRIx64,SCAN_START,SCAN_START+SCAN_BYTES,ff,exact,first_exact,slotmatch,first_slot);
    free(b);
}
int main(void){
    logf=fopen(OUT_PATH,"w");if(!logf)return 1;
    out("FGNG register probe; READ ONLY; no game writes, no hooks, no patches");
    out("target=%s version=01.003.001 expected_stub=%08" PRIx64 " expected_slot=%08" PRIx64,TITLE_ID,REG_STUB,REG_SLOT);
    rights();note("FGNG register probe loaded. Start GTA VI PPSA01547; this test only reads memory.");
    for(unsigned sec=0;sec<600;sec++){
        pid_t pid=find_game();
        if(pid>0){
            uint64_t base=(uint64_t)kernel_dynlib_mapbase_addr(pid,0);
            out("game_found pid=%d second=%u firmware=%08x mapbase=%016" PRIx64,(int)pid,sec,kernel_get_fw_version(),base);
            if(base){
                inspect(pid,base,"target",REG_STUB,REG_SLOT);
                inspect(pid,base,"pr_source",SOURCE_STUB,SOURCE_SLOT);
                inspect(pid,base,"target_minus_400000",REG_STUB-0x400000,REG_SLOT-0x400000);
                inspect(pid,base,"target_plus_400000",REG_STUB+0x400000,REG_SLOT+0x400000);
                scan(pid,base);
            }else out("mapbase returned zero");
            note("FGNG register probe finished. Read /data/fgng-register-probe.txt.");
            break;
        }
        sleep(1);
    }
    out("probe complete; game memory was never modified");fclose(logf);logf=NULL;return 0;
}
