/* ze5.c - independent exact solver for the K=2, M=4 known-state zero-error feedback chip game.
 *
 * Game (same semantics as ze_chip2fast.py / ze_chip2.py): state n = (n0..n4) chips at positions 0..4.
 * feas(0,n) <=> sum n <= 1.  feas(t,n) <=> sum n <= 1  or  exists split up_j in [0,n_j] with
 *   c0_j = (n_j-up_j) + up_{j-1}   (y=0; up_4 dies)
 *   c1_j = up_j + (n_{j+1}-up_{j+1}) (y=1; stay_0 dies)
 * and feas(t-1,c0) and feas(t-1,c1).   N(t,j) = max N with N chips at position j feasible.
 *
 * Method: bottom-up level tables. F_t is down-closed (delete chips from a winning strategy), so F_t is
 * described exactly by g_t(n0,n1,n2,n3) = max n4 with (n0..n4) in F_t  (-1 if none).
 * Split search uses only necessary conditions implied by down-closure for pruning (see REPORT.md).
 *
 * usage: ze5 Tmax outdir     (writes outdir/ze5_log.txt lines and outdir/ckpt/g_T.bin per level)
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <windows.h>
#include <psapi.h>

#define M 4
typedef short g_t;

typedef struct {
    int Np[5];   /* single-pile max per position */
    int D;       /* dims: index range [0,D) per coordinate 0..3 */
    g_t *g;
} Level;

static Level prev, cur;
static long long ntests, nnodes;

static inline long long IDX(const Level *L, int a, int b, int c, int d) {
    return (((long long)a * L->D + b) * L->D + c) * L->D + d;
}

/* max n4 such that (a,b,c,d,n4) in F (or -1). Exact for any nonneg inputs. */
static inline int gval(const Level *L, int a, int b, int c, int d) {
    if (a > L->Np[0] || b > L->Np[1] || c > L->Np[2] || d > L->Np[3]) return -1;
    return L->g[IDX(L, a, b, c, d)];
}

/* does state n (5 comps) lie in F_t given table of level t-1 in prev? */
static int feasible(const int *n) {
    int tot = n[0] + n[1] + n[2] + n[3] + n[4];
    if (tot <= 1) return 1;
    ntests++;
    const Level *P = &prev;
    int n0 = n[0], n1 = n[1], n2 = n[2], n3 = n[3], n4 = n[4];
    for (int u0 = 0; u0 <= n0; u0++) {
        int a0 = n0 - u0;                         /* c0_0 */
        /* c0 prefix (a0, >=u0) ; c1 prefix (>=u0) */
        if (gval(P, a0, u0, 0, 0) < 0) continue;
        if (gval(P, u0, 0, 0, 0) < 0) continue;
        for (int u1 = 0; u1 <= n1; u1++) {
            int a1 = n1 - u1 + u0;                /* c0_1 */
            int b0 = u0 + n1 - u1;                /* c1_0 */
            if (gval(P, a0, a1, u1, 0) < 0) continue;
            if (gval(P, b0, u1, 0, 0) < 0) continue;
            for (int u2 = 0; u2 <= n2; u2++) {
                int a2 = n2 - u2 + u1;
                int b1 = u1 + n2 - u2;
                if (gval(P, a0, a1, a2, u2) < 0) continue;
                if (gval(P, b0, b1, u2, 0) < 0) continue;
                for (int u3 = 0; u3 <= n3; u3++) {
                    int a3 = n3 - u3 + u2;
                    int b2 = u2 + n3 - u3;
                    nnodes++;
                    int G0 = gval(P, a0, a1, a2, a3);
                    if (G0 < u3) continue;                 /* c0_4 >= u3 */
                    if (gval(P, b0, b1, b2, u3) < 0) continue; /* c1_3 >= u3 */
                    int lo = n4 + u3 - G0; if (lo < 0) lo = 0;  /* c0_4 = n4-u4+u3 <= G0 */
                    for (int u4 = lo; u4 <= n4; u4++) {
                        int b3 = u3 + n4 - u4;
                        if (u4 <= gval(P, b0, b1, b2, b3)) return 1;
                    }
                }
            }
        }
    }
    return 0;
}

static double now_s(void) { return (double)clock() / CLOCKS_PER_SEC; }
static double peak_mb(void) {
    PROCESS_MEMORY_COUNTERS pmc;
    GetProcessMemoryInfo(GetCurrentProcess(), &pmc, sizeof(pmc));
    return pmc.PeakPagefileUsage / 1048576.0;
}

static void level0(Level *L) {
    for (int j = 0; j < 5; j++) L->Np[j] = 1;
    L->D = 2;
    L->g = calloc(16, sizeof(g_t));
    for (int i = 0; i < 16; i++) L->g[i] = -1;
    L->g[IDX(L, 0, 0, 0, 0)] = 1;
    L->g[IDX(L, 1, 0, 0, 0)] = 0; L->g[IDX(L, 0, 1, 0, 0)] = 0;
    L->g[IDX(L, 0, 0, 1, 0)] = 0; L->g[IDX(L, 0, 0, 0, 1)] = 0;
}

static int test5(int a, int b, int c, int d, int e) { int n[5] = {a, b, c, d, e}; return feasible(n); }

static void build_level(int t, FILE *log, int full) {
    /* 1. single piles */
    for (int j = 0; j < 5; j++) {
        int N = 1;
        for (;;) {
            int n[5] = {0, 0, 0, 0, 0}; n[j] = N + 1;
            if (feasible(n)) N++; else break;
        }
        cur.Np[j] = N;
    }
    if (!full) { cur.D = 0; cur.g = NULL; return; }  /* top level: single piles only (all that N(T) needs) */
    int D = 0; for (int j = 0; j < 4; j++) if (cur.Np[j] + 1 > D) D = cur.Np[j] + 1;
    cur.D = D;
    long long sz = (long long)D * D * D * D;
    cur.g = malloc(sz * sizeof(g_t));
    if (!cur.g) { fprintf(stderr, "alloc fail\n"); exit(2); }
    for (long long i = 0; i < sz; i++) cur.g[i] = -1;
    long long nfeas = 0;
    /* 2. full table, lexicographic so all p - e_k are done before p */
    for (int a = 0; a <= cur.Np[0]; a++)
    for (int b = 0; b <= cur.Np[1]; b++)
    for (int c = 0; c <= cur.Np[2]; c++)
    for (int d = 0; d <= cur.Np[3]; d++) {
        int UB = cur.Np[4];
        if (a) { int v = cur.g[IDX(&cur, a - 1, b, c, d)]; if (v < UB) UB = v; }
        if (b) { int v = cur.g[IDX(&cur, a, b - 1, c, d)]; if (v < UB) UB = v; }
        if (c) { int v = cur.g[IDX(&cur, a, b, c - 1, d)]; if (v < UB) UB = v; }
        if (d) { int v = cur.g[IDX(&cur, a, b, c, d - 1)]; if (v < UB) UB = v; }
        int val = -1;
        for (int e = UB; e >= 0; e--) if (test5(a, b, c, d, e)) { val = e; break; }
        cur.g[IDX(&cur, a, b, c, d)] = (g_t)val;
        if (val < 0) break;      /* larger d also infeasible (down-closure) */
        nfeas++;
    }
    /* sanity: table axis values agree with single-pile search */
    int ax[5];
    ax[4] = cur.g[0];
    for (int j = 0; j < 4; j++) {
        int v = 0;
        for (int x = 0; x <= cur.Np[j]; x++) {
            int i[4] = {0, 0, 0, 0}; i[j] = x;
            if (cur.g[IDX(&cur, i[0], i[1], i[2], i[3])] >= 0) v = x;
        }
        ax[j] = v;
    }
    for (int j = 0; j < 5; j++) if (ax[j] != (cur.Np[j] < 1 ? 1 : cur.Np[j])) {
        fprintf(log, "AXIS MISMATCH t=%d j=%d %d %d\n", t, j, ax[j], cur.Np[j]); fflush(log);
    }
    (void)nfeas;
}

int main(int argc, char **argv) {
    int Tmax = atoi(argv[1]);
    int lastonly = (argc > 3 && strcmp(argv[3], "lastonly") == 0);
    const char *out = argv[2];
    char path[1024];
    snprintf(path, sizeof path, "%s/ze5_log.txt", out);
    FILE *log = fopen(path, "a");
    level0(&prev);
    double t0 = now_s();
    for (int t = 1; t <= Tmax; t++) {
        double ts = now_s();
        long long nt0 = ntests, nn0 = nnodes;
        build_level(t, log, !(lastonly && t == Tmax));
        double te = now_s();
        time_t wall = time(NULL);
        char tb[64]; strftime(tb, sizeof tb, "%Y-%m-%dT%H:%M:%S", localtime(&wall));
        char line[512];
        snprintf(line, sizeof line,
                 "%s T=%d N=[%d %d %d %d %d] D=%d level_s=%.2f cum_s=%.2f tests=%lld nodes=%lld peakMB=%.1f\n",
                 tb, t, cur.Np[0], cur.Np[1], cur.Np[2], cur.Np[3], cur.Np[4], cur.D, te - ts, te - t0,
                 ntests - nt0, nnodes - nn0, peak_mb());
        fputs(line, stdout); fflush(stdout);
        fputs(line, log); fflush(log);
        /* checkpoint */
        snprintf(path, sizeof path, "%s/ckpt/g_%02d.bin", out, t);
        FILE *f = fopen(path, "wb");
        if (f) {
            fwrite(cur.Np, sizeof(int), 5, f); fwrite(&cur.D, sizeof(int), 1, f);
            if (cur.g) fwrite(cur.g, sizeof(g_t), (size_t)cur.D * cur.D * cur.D * cur.D, f); fclose(f);
        }
        free(prev.g);
        prev = cur;
        memset(&cur, 0, sizeof cur);
    }
    fclose(log);
    return 0;
}
