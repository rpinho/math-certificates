/*
 * verify_indep.c -- Independent 256-bit MPFR + exact GMP mpq_t verifier for C13b lower-bound
 * certificates, written from scratch from PROOF.md (Kir2026) with no shared code.
 *
 * Build:
 *   cc -O3 -o verify_indep verify_indep.c -I/opt/homebrew/include -L/opt/homebrew/lib -lmpfr -lgmp -lpthread -lm
 * Usage:
 *   ./verify_indep HEADER.json CERT.bin [NTHREADS]
 */

#include <ctype.h>
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <pthread.h>
#include <gmp.h>
#include <mpfr.h>

#define PREC 256
#define MAXB 8
#define MAXP 24

/* ---- 256-bit MPFR interval [lo, hi] with outward rounding ---- */
typedef struct { mpfr_t lo, hi; } Iv;

static void iv_init(Iv *x) { mpfr_init2(x->lo, PREC); mpfr_init2(x->hi, PREC); }
static void iv_clear(Iv *x) { mpfr_clear(x->lo); mpfr_clear(x->hi); }
static void iv_set(Iv *r, const Iv *a) { mpfr_set(r->lo, a->lo, MPFR_RNDD); mpfr_set(r->hi, a->hi, MPFR_RNDU); }
static void iv_set_si(Iv *r, long v) { mpfr_set_si(r->lo, v, MPFR_RNDD); mpfr_set_si(r->hi, v, MPFR_RNDU); }
static void iv_set_d(Iv *r, double v) { mpfr_set_d(r->lo, v, MPFR_RNDD); mpfr_set_d(r->hi, v, MPFR_RNDU); }
static void iv_set_q(Iv *r, const mpq_t q) { mpfr_set_q(r->lo, q, MPFR_RNDD); mpfr_set_q(r->hi, q, MPFR_RNDU); }

static void iv_pi(Iv *r) { mpfr_const_pi(r->lo, MPFR_RNDD); mpfr_const_pi(r->hi, MPFR_RNDU); }

static void iv_add(Iv *r, const Iv *a, const Iv *b) {
    mpfr_add(r->lo, a->lo, b->lo, MPFR_RNDD);
    mpfr_add(r->hi, a->hi, b->hi, MPFR_RNDU);
}
static void iv_sub(Iv *r, const Iv *a, const Iv *b) {
    mpfr_t t1, t2; mpfr_init2(t1, PREC); mpfr_init2(t2, PREC);
    mpfr_sub(t1, a->lo, b->hi, MPFR_RNDD);
    mpfr_sub(t2, a->hi, b->lo, MPFR_RNDU);
    mpfr_set(r->lo, t1, MPFR_RNDD); mpfr_set(r->hi, t2, MPFR_RNDU);
    mpfr_clear(t1); mpfr_clear(t2);
}
static void iv_neg(Iv *r, const Iv *a) {
    mpfr_t t1, t2; mpfr_init2(t1, PREC); mpfr_init2(t2, PREC);
    mpfr_neg(t1, a->hi, MPFR_RNDD);
    mpfr_neg(t2, a->lo, MPFR_RNDU);
    mpfr_set(r->lo, t1, MPFR_RNDD); mpfr_set(r->hi, t2, MPFR_RNDU);
    mpfr_clear(t1); mpfr_clear(t2);
}
static void iv_mul(Iv *r, const Iv *a, const Iv *b) {
    mpfr_t p[4], lo, hi;
    for (int i = 0; i < 4; i++) mpfr_init2(p[i], PREC);
    mpfr_init2(lo, PREC); mpfr_init2(hi, PREC);
    mpfr_mul(p[0], a->lo, b->lo, MPFR_RNDD);
    mpfr_mul(p[1], a->lo, b->hi, MPFR_RNDD);
    mpfr_mul(p[2], a->hi, b->lo, MPFR_RNDD);
    mpfr_mul(p[3], a->hi, b->hi, MPFR_RNDD);
    mpfr_set(lo, p[0], MPFR_RNDD);
    for (int i = 1; i < 4; i++) if (mpfr_less_p(p[i], lo)) mpfr_set(lo, p[i], MPFR_RNDD);

    mpfr_mul(p[0], a->lo, b->lo, MPFR_RNDU);
    mpfr_mul(p[1], a->lo, b->hi, MPFR_RNDU);
    mpfr_mul(p[2], a->hi, b->lo, MPFR_RNDU);
    mpfr_mul(p[3], a->hi, b->hi, MPFR_RNDU);
    mpfr_set(hi, p[0], MPFR_RNDU);
    for (int i = 1; i < 4; i++) if (mpfr_greater_p(p[i], hi)) mpfr_set(hi, p[i], MPFR_RNDU);

    mpfr_set(r->lo, lo, MPFR_RNDD);
    mpfr_set(r->hi, hi, MPFR_RNDU);
    for (int i = 0; i < 4; i++) mpfr_clear(p[i]);
    mpfr_clear(lo); mpfr_clear(hi);
}
static void iv_mul_si(Iv *r, const Iv *a, long s) {
    Iv b; iv_init(&b); iv_set_si(&b, s); iv_mul(r, a, &b); iv_clear(&b);
}
static void iv_div_ui(Iv *r, const Iv *a, unsigned long d) {
    mpfr_div_ui(r->lo, a->lo, d, MPFR_RNDD);
    mpfr_div_ui(r->hi, a->hi, d, MPFR_RNDU);
}
static void iv_div(Iv *r, const Iv *a, const Iv *b) {
    /* requires 0 not in b */
    if (mpfr_sgn(b->lo) <= 0 && mpfr_sgn(b->hi) >= 0) {
        fprintf(stderr, "FATAL: division by interval containing 0\n"); exit(2);
    }
    Iv inv; iv_init(&inv);
    mpfr_ui_div(inv.lo, 1, b->hi, MPFR_RNDD);
    mpfr_ui_div(inv.hi, 1, b->lo, MPFR_RNDU);
    iv_mul(r, a, &inv);
    iv_clear(&inv);
}
static void iv_sqr(Iv *r, const Iv *a) {
    mpfr_t a2, b2; mpfr_init2(a2, PREC); mpfr_init2(b2, PREC);
    if (mpfr_sgn(a->lo) >= 0) {
        mpfr_mul(a2, a->lo, a->lo, MPFR_RNDD);
        mpfr_mul(b2, a->hi, a->hi, MPFR_RNDU);
    } else if (mpfr_sgn(a->hi) <= 0) {
        mpfr_mul(a2, a->hi, a->hi, MPFR_RNDD);
        mpfr_mul(b2, a->lo, a->lo, MPFR_RNDU);
    } else {
        mpfr_set_ui(a2, 0, MPFR_RNDD);
        mpfr_t t1, t2; mpfr_init2(t1, PREC); mpfr_init2(t2, PREC);
        mpfr_mul(t1, a->lo, a->lo, MPFR_RNDU);
        mpfr_mul(t2, a->hi, a->hi, MPFR_RNDU);
        mpfr_max(b2, t1, t2, MPFR_RNDU);
        mpfr_clear(t1); mpfr_clear(t2);
    }
    mpfr_set(r->lo, a2, MPFR_RNDD); mpfr_set(r->hi, b2, MPFR_RNDU);
    mpfr_clear(a2); mpfr_clear(b2);
}
static void iv_sqrt(Iv *r, const Iv *a) {
    if (mpfr_sgn(a->lo) < 0) { fprintf(stderr, "FATAL: sqrt of negative interval\n"); exit(2); }
    mpfr_sqrt(r->lo, a->lo, MPFR_RNDD);
    mpfr_sqrt(r->hi, a->hi, MPFR_RNDU);
}
static void iv_abs_hi(mpfr_t out, const Iv *a) {
    mpfr_t t1, t2; mpfr_init2(t1, PREC); mpfr_init2(t2, PREC);
    mpfr_abs(t1, a->lo, MPFR_RNDU);
    mpfr_abs(t2, a->hi, MPFR_RNDU);
    mpfr_max(out, t1, t2, MPFR_RNDU);
    mpfr_clear(t1); mpfr_clear(t2);
}
static void iv_sin_cos(Iv *s, Iv *c, const Iv *a) {
    /* Safe rigorous enclosure for small or general interval a:
     * width w = a.hi - a.lo. Using |sin(x)-sin(m)| <= w/2, |cos(x)-cos(m)| <= w/2.
     * For 256-bit point intervals (w ~ 1e-76), this is accurate to ~1e-76!
     */
    mpfr_t mid, halfw, sv_lo, sv_hi, cv_lo, cv_hi;
    mpfr_init2(mid, PREC); mpfr_init2(halfw, PREC);
    mpfr_init2(sv_lo, PREC); mpfr_init2(sv_hi, PREC);
    mpfr_init2(cv_lo, PREC); mpfr_init2(cv_hi, PREC);

    mpfr_add(mid, a->lo, a->hi, MPFR_RNDN);
    mpfr_div_2ui(mid, mid, 1, MPFR_RNDN);
    /* halfw >= max(mid - a.lo, a.hi - mid) */
    mpfr_t d1, d2; mpfr_init2(d1, PREC); mpfr_init2(d2, PREC);
    mpfr_sub(d1, mid, a->lo, MPFR_RNDU);
    mpfr_sub(d2, a->hi, mid, MPFR_RNDU);
    mpfr_max(halfw, d1, d2, MPFR_RNDU);
    mpfr_clear(d1); mpfr_clear(d2);

    mpfr_sin(sv_lo, mid, MPFR_RNDD);
    mpfr_sin(sv_hi, mid, MPFR_RNDU);
    mpfr_cos(cv_lo, mid, MPFR_RNDD);
    mpfr_cos(cv_hi, mid, MPFR_RNDU);

    mpfr_sub(s->lo, sv_lo, halfw, MPFR_RNDD);
    mpfr_add(s->hi, sv_hi, halfw, MPFR_RNDU);
    mpfr_sub(c->lo, cv_lo, halfw, MPFR_RNDD);
    mpfr_add(c->hi, cv_hi, halfw, MPFR_RNDU);

    mpfr_t m1, p1; mpfr_init2(m1, PREC); mpfr_init2(p1, PREC);
    mpfr_set_si(m1, -1, MPFR_RNDD); mpfr_set_si(p1, 1, MPFR_RNDU);
    if (mpfr_less_p(s->lo, m1)) mpfr_set(s->lo, m1, MPFR_RNDD);
    if (mpfr_greater_p(s->hi, p1)) mpfr_set(s->hi, p1, MPFR_RNDU);
    if (mpfr_less_p(c->lo, m1)) mpfr_set(c->lo, m1, MPFR_RNDD);
    if (mpfr_greater_p(c->hi, p1)) mpfr_set(c->hi, p1, MPFR_RNDU);
    mpfr_clear(m1); mpfr_clear(p1);

    mpfr_clear(mid); mpfr_clear(halfw);
    mpfr_clear(sv_lo); mpfr_clear(sv_hi);
    mpfr_clear(cv_lo); mpfr_clear(cv_hi);
}
static void iv_acos(Iv *r, const Iv *a) {
    /* acos is strictly decreasing on [-1, 1] */
    mpfr_acos(r->lo, a->hi, MPFR_RNDD);
    mpfr_acos(r->hi, a->lo, MPFR_RNDU);
}

/* ---- Vector ball: center (x, y) as intervals + radius r >= 0 (upper bound) ---- */
typedef struct { Iv x, y; mpfr_t r; } VecBall;

static void vb_init(VecBall *v) { iv_init(&v->x); iv_init(&v->y); mpfr_init2(v->r, PREC); mpfr_set_ui(v->r, 0, MPFR_RNDU); }
static void vb_clear(VecBall *v) { iv_clear(&v->x); iv_clear(&v->y); mpfr_clear(v->r); }

static void vb_norm_hi(mpfr_t out, const VecBall *v) {
    mpfr_t ax, ay, s; mpfr_init2(ax, PREC); mpfr_init2(ay, PREC); mpfr_init2(s, PREC);
    iv_abs_hi(ax, &v->x);
    iv_abs_hi(ay, &v->y);
    mpfr_mul(ax, ax, ax, MPFR_RNDU);
    mpfr_mul(ay, ay, ay, MPFR_RNDU);
    mpfr_add(s, ax, ay, MPFR_RNDU);
    mpfr_sqrt(out, s, MPFR_RNDU);
    mpfr_clear(ax); mpfr_clear(ay); mpfr_clear(s);
}

/* Cross product of two vector balls: center c = a.x*b.y - a.y*b.x (interval),
 * radius rad >= |a|*b.r + |b|*a.r + a.r*b.r (upper bound). */
static void vb_cross(Iv *c_out, mpfr_t r_out, const VecBall *a, const VecBall *b) {
    Iv p1, p2; iv_init(&p1); iv_init(&p2);
    iv_mul(&p1, &a->x, &b->y);
    iv_mul(&p2, &a->y, &b->x);
    iv_sub(c_out, &p1, &p2);
    iv_clear(&p1); iv_clear(&p2);

    mpfr_t na, nb, t1, t2, t3;
    mpfr_init2(na, PREC); mpfr_init2(nb, PREC);
    mpfr_init2(t1, PREC); mpfr_init2(t2, PREC); mpfr_init2(t3, PREC);
    vb_norm_hi(na, a);
    vb_norm_hi(nb, b);
    mpfr_mul(t1, na, b->r, MPFR_RNDU);
    mpfr_mul(t2, nb, a->r, MPFR_RNDU);
    mpfr_mul(t3, a->r, b->r, MPFR_RNDU);
    mpfr_add(r_out, t1, t2, MPFR_RNDU);
    mpfr_add(r_out, r_out, t3, MPFR_RNDU);
    mpfr_clear(na); mpfr_clear(nb); mpfr_clear(t1); mpfr_clear(t2); mpfr_clear(t3);
}

/* ---- Problem configuration ---- */
typedef struct {
    int body;
    Iv qx, qy;
    mpfr_t qnorm_hi;
} BodyPt;

static int NB, BN[MAXB], NP, KG, MD;
static int PIDX[MAXB][3];
static mpq_t TAU_Q, TEXCL_Q, DOM_LO[MAXP], DOM_HI[MAXP];
static Iv TAU_IV, RUN_AREA_IV;
static BodyPt *BPTS;
static int NBPTS;
static Iv *DISC_X, *DISC_Y;

/* ---- Simple JSON header parser ---- */
static char *read_entire_file(const char *path, size_t *out_len) {
    FILE *f = fopen(path, "rb");
    if (!f) { perror(path); exit(1); }
    fseek(f, 0, SEEK_END);
    long sz = ftell(f);
    fseek(f, 0, SEEK_SET);
    char *buf = malloc((size_t)sz + 1);
    if (!buf) { fprintf(stderr, "OOM\n"); exit(1); }
    if (fread(buf, 1, (size_t)sz, f) != (size_t)sz) { fprintf(stderr, "short read\n"); exit(1); }
    buf[sz] = '\0';
    fclose(f);
    if (out_len) *out_len = (size_t)sz;
    return buf;
}

static void parse_mpq_str(mpq_t out, const char *s) {
    mpq_init(out);
    if (mpq_set_str(out, s, 10) != 0) {
        fprintf(stderr, "Invalid rational string: %s\n", s); exit(1);
    }
    mpq_canonicalize(out);
}

static const char *find_key(const char *json, const char *key) {
    char pat[128];
    snprintf(pat, sizeof pat, "\"%s\"", key);
    const char *p = strstr(json, pat);
    if (!p) { fprintf(stderr, "Missing JSON key: %s\n", key); exit(1); }
    p += strlen(pat);
    while (*p && (*p == ' ' || *p == '\t' || *p == '\n' || *p == '\r' || *p == ':')) p++;
    return p;
}

static void parse_quoted(const char *p, char *out, size_t cap) {
    if (*p != '"') { fprintf(stderr, "Expected quote\n"); exit(1); }
    p++;
    size_t i = 0;
    while (*p && *p != '"' && i + 1 < cap) out[i++] = *p++;
    out[i] = '\0';
}

static void parse_header(const char *path) {
    char *j = read_entire_file(path, NULL);
    const char *p;

    p = find_key(j, "bodies");
    if (*p != '[') { fprintf(stderr, "Expected [ for bodies\n"); exit(1); }
    p++; NB = 0;
    while (*p && *p != ']') {
        while (*p && !isdigit((unsigned char)*p) && *p != ']') p++;
        if (*p == ']') break;
        BN[NB++] = (int)strtol(p, (char **)&p, 10);
    }
    if (NB < 1 || NB > MAXB) { fprintf(stderr, "Bad NB=%d\n", NB); exit(1); }

    KG = (int)strtol(find_key(j, "KG"), NULL, 10);
    MD = (int)strtol(find_key(j, "MD"), NULL, 10);

    char sbuf[256];
    parse_quoted(find_key(j, "tau"), sbuf, sizeof sbuf);
    parse_mpq_str(TAU_Q, sbuf);
    iv_init(&TAU_IV); iv_set_q(&TAU_IV, TAU_Q);

    parse_quoted(find_key(j, "texcl"), sbuf, sizeof sbuf);
    parse_mpq_str(TEXCL_Q, sbuf);

    NP = 0;
    for (int b = 0; b < NB; b++) {
        PIDX[b][0] = NP++;
        PIDX[b][1] = NP++;
        PIDX[b][2] = (b == 0) ? -1 : NP++;
    }

    p = find_key(j, "domain");
    if (*p != '[') { fprintf(stderr, "Expected [ for domain\n"); exit(1); }
    p++;
    for (int k = 0; k < NP; k++) {
        while (*p && *p != '[') p++;
        if (*p != '[') { fprintf(stderr, "Domain too short\n"); exit(1); }
        p++;
        while (*p && *p != '"') p++;
        parse_quoted(p, sbuf, sizeof sbuf);
        parse_mpq_str(DOM_LO[k], sbuf);
        p = strchr(p + 1, '"') + 1;
        while (*p && *p != '"') p++;
        parse_quoted(p, sbuf, sizeof sbuf);
        parse_mpq_str(DOM_HI[k], sbuf);
        p = strchr(p + 1, '"') + 1;
        while (*p && *p != ']') p++;
        if (*p == ']') p++;
    }
    free(j);
}

/* ---- Verify geometric prerequisites (Sections 1 & 2) ---- */
static void check_geometry_and_init_tables(void) {
    Iv pi, two_pi; iv_init(&pi); iv_init(&two_pi);
    iv_pi(&pi); iv_mul_si(&two_pi, &pi, 2);

    /* Check domain covers required box */
    mpq_t negT, zero; mpq_init(negT); mpq_init(zero);
    mpq_neg(negT, TEXCL_Q); mpq_set_ui(zero, 0, 1);
    if (mpq_sgn(TEXCL_Q) <= 0) { fprintf(stderr, "FAIL: texcl <= 0\n"); exit(1); }
    for (int b = 0; b < NB; b++) {
        int n = BN[b];
        if (n < 3 || (n % 2) == 0) { fprintf(stderr, "FAIL: body n=%d not odd >= 3\n", n); exit(1); }
        int kx = PIDX[b][0], ky = PIDX[b][1], kp = PIDX[b][2];
        if (mpq_cmp(DOM_LO[kx], negT) > 0 || mpq_cmp(DOM_HI[kx], TEXCL_Q) < 0) {
            fprintf(stderr, "FAIL: x domain for body %d does not cover [-T, T]\n", b); exit(1);
        }
        if (b == 0) {
            if (mpq_cmp(DOM_LO[ky], zero) > 0 || mpq_cmp(DOM_HI[ky], TEXCL_Q) < 0) {
                fprintf(stderr, "FAIL: y domain for body 0 does not cover [0, T]\n"); exit(1);
            }
        } else {
            if (mpq_cmp(DOM_LO[ky], negT) > 0 || mpq_cmp(DOM_HI[ky], TEXCL_Q) < 0) {
                fprintf(stderr, "FAIL: y domain for body %d does not cover [-T, T]\n", b); exit(1);
            }
            if (mpq_cmp(DOM_LO[kp], zero) > 0) {
                fprintf(stderr, "FAIL: phi domain lo > 0 for body %d\n", b); exit(1);
            }
            Iv period, phi_hi; iv_init(&period); iv_init(&phi_hi);
            iv_div_ui(&period, &two_pi, (unsigned long)n);
            iv_set_q(&phi_hi, DOM_HI[kp]);
            if (!mpfr_greater_p(phi_hi.lo, period.hi)) {
                fprintf(stderr, "FAIL: phi domain hi does not strictly exceed 2*pi/%d\n", n); exit(1);
            }
            iv_clear(&period); iv_clear(&phi_hi);
        }
    }
    mpq_clear(negT); mpq_clear(zero);

    /* Count body points */
    NBPTS = 0;
    for (int b = 0; b < NB; b++) NBPTS += BN[b] * KG;
    BPTS = calloc((size_t)NBPTS, sizeof(BodyPt));

    Iv T_iv; iv_init(&T_iv); iv_set_q(&T_iv, TEXCL_Q);
    int idx = 0;
    for (int b = 0; b < NB; b++) {
        int n = BN[b];
        /* rho_n = 1 / (2 * cos(pi / (2n))) */
        Iv ang, s, c, two_c, one, rho;
        iv_init(&ang); iv_init(&s); iv_init(&c); iv_init(&two_c); iv_init(&one); iv_init(&rho);
        iv_div_ui(&ang, &pi, (unsigned long)(2 * n));
        iv_sin_cos(&s, &c, &ang);
        iv_mul_si(&two_c, &c, 2);
        iv_set_si(&one, 1);
        iv_div(&rho, &one, &two_c);

        /* Vertices V_k */
        Iv *Vx = calloc((size_t)n, sizeof(Iv));
        Iv *Vy = calloc((size_t)n, sizeof(Iv));
        for (int k = 0; k < n; k++) {
            iv_init(&Vx[k]); iv_init(&Vy[k]);
            Iv th; iv_init(&th);
            iv_mul_si(&th, &two_pi, k);
            iv_div_ui(&th, &th, (unsigned long)n);
            iv_sin_cos(&s, &c, &th);
            iv_mul(&Vx[k], &rho, &c);
            iv_mul(&Vy[k], &rho, &s);
            iv_clear(&th);
        }

        /* Lemma 2.2: d_n(T)^2 = T^2 + rho^2 + 2*rho*T*cos(pi/n) */
        Iv pin, sp, cp, T2, rho2, cross_term, d2, d, half, two_d, inv2d, ac, f1, f2, fd, qtr;
        iv_init(&pin); iv_init(&sp); iv_init(&cp); iv_init(&T2); iv_init(&rho2);
        iv_init(&cross_term); iv_init(&d2); iv_init(&d); iv_init(&half); iv_init(&two_d);
        iv_init(&inv2d); iv_init(&ac); iv_init(&f1); iv_init(&f2); iv_init(&fd); iv_init(&qtr);

        iv_div_ui(&pin, &pi, (unsigned long)n);
        iv_sin_cos(&sp, &cp, &pin);
        iv_sqr(&T2, &T_iv);
        iv_sqr(&rho2, &rho);
        iv_mul(&cross_term, &rho, &T_iv);
        iv_mul(&cross_term, &cross_term, &cp);
        iv_mul_si(&cross_term, &cross_term, 2);
        iv_add(&d2, &T2, &rho2);
        iv_add(&d2, &d2, &cross_term);
        iv_sqrt(&d, &d2);

        iv_set_d(&half, 0.5);
        iv_set_d(&qtr, 0.25);
        if (!mpfr_greater_p(d.lo, half.hi)) {
            fprintf(stderr, "FAIL: exclusion lemma d_%d(T) <= 1/2\n", n); exit(1);
        }
        iv_mul_si(&two_d, &d, 2);
        iv_div(&inv2d, &one, &two_d);
        iv_acos(&ac, &inv2d);
        iv_sub(&f1, &pi, &ac);
        iv_div_ui(&f1, &f1, 4);
        iv_sub(&f2, &d2, &qtr);
        iv_sqrt(&f2, &f2);
        iv_div_ui(&f2, &f2, 2);
        iv_add(&fd, &f1, &f2);

        if (!mpfr_greater_p(fd.lo, TAU_IV.hi)) {
            fprintf(stderr, "FAIL: exclusion lemma f(d_%d(T)) = %.12f <= tau\n",
                    n, mpfr_get_d(fd.lo, MPFR_RNDD));
            exit(1);
        }
        printf("  exclusion lemma n=%d: f(d_n(T)) >= %.12f > tau\n", n, mpfr_get_d(fd.lo, MPFR_RNDD));

        /* Store corners i < n and arc points i >= n */
        int arc_checked = 0;
        for (int id = 0; id < n * KG; id++) {
            BodyPt *bp = &BPTS[idx++];
            bp->body = b;
            iv_init(&bp->qx); iv_init(&bp->qy); mpfr_init2(bp->qnorm_hi, PREC);
            if (id < n) {
                iv_set(&bp->qx, &Vx[id]);
                iv_set(&bp->qy, &Vy[id]);
            } else {
                int j = (id - n) / (KG - 1);
                int g = (id - n) % (KG - 1) + 1;
                /* beta = 2*pi*j/n + pi - pi/(2n) + g*pi/(n*KG) */
                Iv beta, t1, t2, t3;
                iv_init(&beta); iv_init(&t1); iv_init(&t2); iv_init(&t3);
                iv_mul_si(&t1, &two_pi, j); iv_div_ui(&t1, &t1, (unsigned long)n);
                iv_add(&beta, &t1, &pi);
                iv_div_ui(&t2, &pi, (unsigned long)(2 * n));
                iv_sub(&beta, &beta, &t2);
                iv_mul_si(&t3, &pi, g); iv_div_ui(&t3, &t3, (unsigned long)(n * KG));
                iv_add(&beta, &beta, &t3);
                iv_sin_cos(&s, &c, &beta);
                iv_add(&bp->qx, &Vx[j], &c);
                iv_add(&bp->qy, &Vy[j], &s);
                iv_clear(&beta); iv_clear(&t1); iv_clear(&t2); iv_clear(&t3);

                /* Rigorously verify |q - V_k|^2 < 1 for all k != j */
                for (int k = 0; k < n; k++) {
                    if (k == j) continue;
                    Iv dx, dy, dx2, dy2, dist2;
                    iv_init(&dx); iv_init(&dy); iv_init(&dx2); iv_init(&dy2); iv_init(&dist2);
                    iv_sub(&dx, &bp->qx, &Vx[k]);
                    iv_sub(&dy, &bp->qy, &Vy[k]);
                    iv_sqr(&dx2, &dx); iv_sqr(&dy2, &dy);
                    iv_add(&dist2, &dx2, &dy2);
                    if (!mpfr_less_p(dist2.hi, one.lo)) {
                        fprintf(stderr, "FAIL: arc point %d of B_%d not inside unit disc of V_%d\n", id, n, k);
                        exit(1);
                    }
                    iv_clear(&dx); iv_clear(&dy); iv_clear(&dx2); iv_clear(&dy2); iv_clear(&dist2);
                }
                arc_checked++;
            }
            /* upper bound on |q| */
            Iv qx2, qy2, qn2, qn;
            iv_init(&qx2); iv_init(&qy2); iv_init(&qn2); iv_init(&qn);
            iv_sqr(&qx2, &bp->qx); iv_sqr(&qy2, &bp->qy);
            iv_add(&qn2, &qx2, &qy2); iv_sqrt(&qn, &qn2);
            mpfr_set(bp->qnorm_hi, qn.hi, MPFR_RNDU);
            iv_clear(&qx2); iv_clear(&qy2); iv_clear(&qn2); iv_clear(&qn);
        }
        printf("  B_%d: %d arc grid points certified inside every unit disc about a vertex\n", n, arc_checked);

        for (int k = 0; k < n; k++) { iv_clear(&Vx[k]); iv_clear(&Vy[k]); }
        free(Vx); free(Vy);
        iv_clear(&ang); iv_clear(&s); iv_clear(&c); iv_clear(&two_c); iv_clear(&one); iv_clear(&rho);
        iv_clear(&pin); iv_clear(&sp); iv_clear(&cp); iv_clear(&T2); iv_clear(&rho2);
        iv_clear(&cross_term); iv_clear(&d2); iv_clear(&d); iv_clear(&half); iv_clear(&two_d);
        iv_clear(&inv2d); iv_clear(&ac); iv_clear(&f1); iv_clear(&f2); iv_clear(&fd); iv_clear(&qtr);
    }
    iv_clear(&T_iv);

    /* Disc points P_a = 1/2 (cos(2*pi*a/MD), sin(2*pi*a/MD)) and run edge area sin(2*pi/MD)/8 */
    DISC_X = calloc((size_t)MD, sizeof(Iv));
    DISC_Y = calloc((size_t)MD, sizeof(Iv));
    for (int a = 0; a < MD; a++) {
        iv_init(&DISC_X[a]); iv_init(&DISC_Y[a]);
        Iv th, s, c; iv_init(&th); iv_init(&s); iv_init(&c);
        iv_mul_si(&th, &two_pi, a);
        iv_div_ui(&th, &th, (unsigned long)MD);
        iv_sin_cos(&s, &c, &th);
        iv_div_ui(&DISC_X[a], &c, 2);
        iv_div_ui(&DISC_Y[a], &s, 2);
        iv_clear(&th); iv_clear(&s); iv_clear(&c);
    }
    iv_init(&RUN_AREA_IV);
    {
        Iv th, s, c; iv_init(&th); iv_init(&s); iv_init(&c);
        iv_div_ui(&th, &two_pi, (unsigned long)MD);
        iv_sin_cos(&s, &c, &th);
        iv_div_ui(&RUN_AREA_IV, &s, 8);
        iv_clear(&th); iv_clear(&s); iv_clear(&c);
    }
    iv_clear(&pi); iv_clear(&two_pi);
}

/* ---- Leaf table collected from preorder tree walk ---- */
typedef struct {
    int type; /* 254 = excluded, 255 = Taylor */
    size_t offset; /* byte offset in cert buffer after type byte */
    mpq_t lo[MAXP], hi[MAXP];
} LeafRec;

static uint8_t *CERT_BUF;
static size_t CERT_LEN;
static LeafRec *LEAVES;
static size_t NLEAVES, LEAVES_CAP;
static size_t NEXCL, NTAYLOR;

static void push_leaf(int type, size_t off, mpq_t lo[MAXP], mpq_t hi[MAXP]) {
    if (NLEAVES == LEAVES_CAP) {
        LEAVES_CAP = LEAVES_CAP ? LEAVES_CAP * 2 : 65536;
        LEAVES = realloc(LEAVES, LEAVES_CAP * sizeof(LeafRec));
    }
    LeafRec *L = &LEAVES[NLEAVES++];
    L->type = type;
    L->offset = off;
    for (int k = 0; k < NP; k++) {
        mpq_init(L->lo[k]); mpq_init(L->hi[k]);
        mpq_set(L->lo[k], lo[k]); mpq_set(L->hi[k], hi[k]);
    }
}

static size_t skip_taylor_payload(size_t pos) {
    if (pos + 1 > CERT_LEN) { fprintf(stderr, "FAIL: truncated Taylor leaf\n"); exit(1); }
    uint8_t cnt = CERT_BUF[pos++];
    if (cnt == 0) { fprintf(stderr, "FAIL: Taylor leaf with 0 witnesses\n"); exit(1); }
    for (int j = 0; j < cnt; j++) {
        if (pos + 10 > CERT_LEN) { fprintf(stderr, "FAIL: truncated witness header\n"); exit(1); }
        pos += 8; /* double lam */
        uint16_t n; memcpy(&n, CERT_BUF + pos, 2); pos += 2;
        if (n == 0) { fprintf(stderr, "FAIL: witness with 0 items\n"); exit(1); }
        for (int i = 0; i < n; i++) {
            if (pos + 4 > CERT_LEN) { fprintf(stderr, "FAIL: truncated item\n"); exit(1); }
            int32_t v; memcpy(&v, CERT_BUF + pos, 4); pos += 4;
            if (v < 0) {
                if (pos + 4 > CERT_LEN) { fprintf(stderr, "FAIL: truncated disc run\n"); exit(1); }
                pos += 4;
            }
        }
    }
    return pos;
}

static size_t walk_tree(size_t pos, mpq_t lo[MAXP], mpq_t hi[MAXP]) {
    if (pos >= CERT_LEN) { fprintf(stderr, "FAIL: premature EOF in tree\n"); exit(1); }
    uint8_t tag = CERT_BUF[pos++];
    if (tag == 254) {
        push_leaf(254, pos, lo, hi);
        NEXCL++;
        return pos;
    } else if (tag == 255) {
        push_leaf(255, pos, lo, hi);
        NTAYLOR++;
        return skip_taylor_payload(pos);
    } else if (tag < (uint8_t)NP) {
        mpq_t mid, saved;
        mpq_init(mid); mpq_init(saved);
        mpq_add(mid, lo[tag], hi[tag]);
        mpq_div_2exp(mid, mid, 1);

        mpq_set(saved, hi[tag]);
        mpq_set(hi[tag], mid);
        pos = walk_tree(pos, lo, hi);
        mpq_set(hi[tag], saved);

        mpq_set(saved, lo[tag]);
        mpq_set(lo[tag], mid);
        pos = walk_tree(pos, lo, hi);
        mpq_set(lo[tag], saved);

        mpq_clear(mid); mpq_clear(saved);
        return pos;
    } else {
        fprintf(stderr, "FAIL: invalid tree node tag %u at offset %zu\n", tag, pos - 1);
        exit(1);
    }
}

/* ---- Exact binary64 -> mpq_t conversion ---- */
static int double_to_mpq(mpq_t out, double d) {
    if (!isfinite(d) || d < 0.0) return 0;
    if (d == 0.0) { mpq_set_ui(out, 0, 1); return 1; }
    int exp;
    double m = frexp(d, &exp); /* d = m * 2^exp, m in [0.5, 1) */
    uint64_t mant = (uint64_t)ldexp(m, 53); /* exact integer */
    int shift = exp - 53;
    mpq_set_ui(out, (unsigned long)mant, 1);
    if (shift >= 0) mpq_mul_2exp(out, out, (mp_bitcnt_t)shift);
    else mpq_div_2exp(out, out, (mp_bitcnt_t)(-shift));
    return 1;
}

/* ---- Verify one leaf ---- */
typedef struct {
    int body; /* -1 for disc */
    int np;
    int pk[3];
    const BodyPt *bp;
    VecBall X, D[3], DD;
} VVert;

static void vvert_init(VVert *v) {
    vb_init(&v->X);
    for (int i = 0; i < 3; i++) vb_init(&v->D[i]);
    vb_init(&v->DD);
}
static void vvert_clear(VVert *v) {
    vb_clear(&v->X);
    for (int i = 0; i < 3; i++) vb_clear(&v->D[i]);
    vb_clear(&v->DD);
}

static int verify_leaf(const LeafRec *L, double *out_lb) {
    if (L->type == 254) {
        /* Exact mpq_t check: exists b with min_{x in [lo,hi]} x^2 + min_{y in [lo,hi]} y^2 >= T^2 */
        mpq_t T2, mx, my, s;
        mpq_init(T2); mpq_init(mx); mpq_init(my); mpq_init(s);
        mpq_mul(T2, TEXCL_Q, TEXCL_Q);
        int ok = 0;
        for (int b = 0; b < NB; b++) {
            int kx = PIDX[b][0], ky = PIDX[b][1];
            if (mpq_sgn(L->lo[kx]) > 0) mpq_set(mx, L->lo[kx]);
            else if (mpq_sgn(L->hi[kx]) < 0) mpq_neg(mx, L->hi[kx]);
            else mpq_set_ui(mx, 0, 1);

            if (mpq_sgn(L->lo[ky]) > 0) mpq_set(my, L->lo[ky]);
            else if (mpq_sgn(L->hi[ky]) < 0) mpq_neg(my, L->hi[ky]);
            else mpq_set_ui(my, 0, 1);

            mpq_mul(mx, mx, mx);
            mpq_mul(my, my, my);
            mpq_add(s, mx, my);
            if (mpq_cmp(s, T2) >= 0) { ok = 1; break; }
        }
        mpq_clear(T2); mpq_clear(mx); mpq_clear(my); mpq_clear(s);
        *out_lb = 1e9;
        return ok;
    }

    /* Taylor leaf */
    Iv c[MAXP], h[MAXP];
    mpfr_t h_hi[MAXP], hxy_hi[MAXB], hphi_hi[MAXB];
    Iv cos_phi[MAXB], sin_phi[MAXB];
    for (int k = 0; k < NP; k++) {
        iv_init(&c[k]); iv_init(&h[k]); mpfr_init2(h_hi[k], PREC);
        mpq_t cq, hq; mpq_init(cq); mpq_init(hq);
        mpq_add(cq, L->lo[k], L->hi[k]); mpq_div_2exp(cq, cq, 1);
        mpq_sub(hq, L->hi[k], L->lo[k]); mpq_div_2exp(hq, hq, 1);
        iv_set_q(&c[k], cq);
        iv_set_q(&h[k], hq);
        mpfr_set(h_hi[k], h[k].hi, MPFR_RNDU);
        mpq_clear(cq); mpq_clear(hq);
    }
    for (int b = 0; b < NB; b++) {
        mpfr_init2(hxy_hi[b], PREC); mpfr_init2(hphi_hi[b], PREC);
        iv_init(&cos_phi[b]); iv_init(&sin_phi[b]);
        mpfr_t t1, t2; mpfr_init2(t1, PREC); mpfr_init2(t2, PREC);
        mpfr_mul(t1, h_hi[PIDX[b][0]], h_hi[PIDX[b][0]], MPFR_RNDU);
        mpfr_mul(t2, h_hi[PIDX[b][1]], h_hi[PIDX[b][1]], MPFR_RNDU);
        mpfr_add(t1, t1, t2, MPFR_RNDU);
        mpfr_sqrt(hxy_hi[b], t1, MPFR_RNDU);
        mpfr_clear(t1); mpfr_clear(t2);
        if (PIDX[b][2] >= 0) {
            mpfr_set(hphi_hi[b], h_hi[PIDX[b][2]], MPFR_RNDU);
            iv_sin_cos(&sin_phi[b], &cos_phi[b], &c[PIDX[b][2]]);
        } else {
            mpfr_set_ui(hphi_hi[b], 0, MPFR_RNDU);
            iv_set_si(&cos_phi[b], 1);
            iv_set_si(&sin_phi[b], 0);
        }
    }

    Iv F_tot, g_tot[MAXP], H_tot[MAXP][MAXP];
    mpfr_t R_tot[MAXP][MAXP];
    iv_init(&F_tot); iv_set_si(&F_tot, 0);
    for (int k = 0; k < NP; k++) {
        iv_init(&g_tot[k]); iv_set_si(&g_tot[k], 0);
        for (int l = 0; l < NP; l++) {
            iv_init(&H_tot[k][l]); iv_set_si(&H_tot[k][l], 0);
            mpfr_init2(R_tot[k][l], PREC); mpfr_set_ui(R_tot[k][l], 0, MPFR_RNDU);
        }
    }

    int ok = 1;
    size_t pos = L->offset;
    uint8_t cnt = CERT_BUF[pos++];

    mpq_t lam_sum, lam_q, one_q;
    mpq_init(lam_sum); mpq_init(lam_q); mpq_init(one_q);
    mpq_set_ui(lam_sum, 0, 1); mpq_set_ui(one_q, 1, 1);

    for (int j = 0; j < cnt && ok; j++) {
        double lam_d; memcpy(&lam_d, CERT_BUF + pos, 8); pos += 8;
        if (!double_to_mpq(lam_q, lam_d)) { ok = 0; break; }
        mpq_add(lam_sum, lam_sum, lam_q);
        Iv lam_iv; iv_init(&lam_iv); iv_set_q(&lam_iv, lam_q);
        mpfr_t lam_hi; mpfr_init2(lam_hi, PREC); mpfr_set(lam_hi, lam_iv.hi, MPFR_RNDU);

        uint16_t nitems; memcpy(&nitems, CERT_BUF + pos, 2); pos += 2;

        /* Build vertex list */
        int maxv = 2 * (int)nitems + 2;
        VVert *vs = calloc((size_t)maxv, sizeof(VVert));
        int *isrun = calloc((size_t)maxv, sizeof(int));
        int nv = 0;
        long run_edges = 0;

        for (int i = 0; i < nitems && ok; i++) {
            int32_t v; memcpy(&v, CERT_BUF + pos, 4); pos += 4;
            if (v >= 0) {
                if (v >= NBPTS) { ok = 0; break; }
                const BodyPt *bp = &BPTS[v];
                int b = bp->body;
                int kx = PIDX[b][0], ky = PIDX[b][1], kp = PIDX[b][2];
                VVert *vv = &vs[nv]; vvert_init(vv);
                vv->body = b; vv->bp = bp;
                vv->np = (kp >= 0) ? 3 : 2;
                vv->pk[0] = kx; vv->pk[1] = ky; vv->pk[2] = kp;
                /* R_phi q */
                Iv rx, ry, t1, t2; iv_init(&rx); iv_init(&ry); iv_init(&t1); iv_init(&t2);
                iv_mul(&t1, &cos_phi[b], &bp->qx); iv_mul(&t2, &sin_phi[b], &bp->qy); iv_sub(&rx, &t1, &t2);
                iv_mul(&t1, &sin_phi[b], &bp->qx); iv_mul(&t2, &cos_phi[b], &bp->qy); iv_add(&ry, &t1, &t2);
                iv_clear(&t1); iv_clear(&t2);

                iv_add(&vv->X.x, &c[kx], &rx);
                iv_add(&vv->X.y, &c[ky], &ry);
                mpfr_t qhp; mpfr_init2(qhp, PREC);
                mpfr_mul(qhp, bp->qnorm_hi, hphi_hi[b], MPFR_RNDU);
                mpfr_add(vv->X.r, hxy_hi[b], qhp, MPFR_RNDU);

                iv_set_si(&vv->D[0].x, 1); iv_set_si(&vv->D[0].y, 0); mpfr_set_ui(vv->D[0].r, 0, MPFR_RNDU);
                iv_set_si(&vv->D[1].x, 0); iv_set_si(&vv->D[1].y, 1); mpfr_set_ui(vv->D[1].r, 0, MPFR_RNDU);
                if (kp >= 0) {
                    iv_neg(&vv->D[2].x, &ry); iv_set(&vv->D[2].y, &rx); mpfr_set(vv->D[2].r, qhp, MPFR_RNDU);
                    iv_neg(&vv->DD.x, &rx); iv_neg(&vv->DD.y, &ry); mpfr_set(vv->DD.r, qhp, MPFR_RNDU);
                }
                mpfr_clear(qhp);
                iv_clear(&rx); iv_clear(&ry);
                isrun[nv++] = 0;
            } else {
                int32_t m; memcpy(&m, CERT_BUF + pos, 4); pos += 4;
                int a = -1 - v;
                if (a < 0 || a >= MD || m < 0 || m >= MD) { ok = 0; break; }
                int a2 = (a + m) % MD;
                VVert *v1 = &vs[nv]; vvert_init(v1);
                v1->body = -1; v1->np = 0;
                iv_set(&v1->X.x, &DISC_X[a]); iv_set(&v1->X.y, &DISC_Y[a]);
                isrun[nv++] = 1;

                VVert *v2 = &vs[nv]; vvert_init(v2);
                v2->body = -1; v2->np = 0;
                iv_set(&v2->X.x, &DISC_X[a2]); iv_set(&v2->X.y, &DISC_Y[a2]);
                isrun[nv++] = 0;
                run_edges += m;
            }
        }

        if (ok) {
            Iv F_w, g_w[MAXP], H_w[MAXP][MAXP];
            mpfr_t R_w[MAXP][MAXP];
            iv_init(&F_w); iv_mul_si(&F_w, &RUN_AREA_IV, run_edges);
            for (int k = 0; k < NP; k++) {
                iv_init(&g_w[k]); iv_set_si(&g_w[k], 0);
                for (int l = 0; l < NP; l++) {
                    iv_init(&H_w[k][l]); iv_set_si(&H_w[k][l], 0);
                    mpfr_init2(R_w[k][l], PREC); mpfr_set_ui(R_w[k][l], 0, MPFR_RNDU);
                }
            }

            mpfr_t S_hi; mpfr_init2(S_hi, PREC); mpfr_set_ui(S_hi, 0, MPFR_RNDU);
            long n_obt = 0;

            for (int i = 0; i < nv && ok; i++) {
                if (isrun[i]) continue;
                int i2 = (i + 1) % nv;
                const VVert *A = &vs[i], *B = &vs[i2];

                /* Centre cross & dot for Lemma 3.3 */
                Iv c_crs, c_dot, t1, t2;
                iv_init(&c_crs); iv_init(&c_dot); iv_init(&t1); iv_init(&t2);
                iv_mul(&t1, &A->X.x, &B->X.y); iv_mul(&t2, &A->X.y, &B->X.x); iv_sub(&c_crs, &t1, &t2);
                iv_mul(&t1, &A->X.x, &B->X.x); iv_mul(&t2, &A->X.y, &B->X.y); iv_add(&c_dot, &t1, &t2);

                if (mpfr_sgn(c_dot.lo) > 0) {
                    /* sin(theta) = c_crs / (|A| |B|) */
                    Iv nA2, nB2, nA, nB, denom, sn;
                    iv_init(&nA2); iv_init(&nB2); iv_init(&nA); iv_init(&nB); iv_init(&denom); iv_init(&sn);
                    iv_sqr(&t1, &A->X.x); iv_sqr(&t2, &A->X.y); iv_add(&nA2, &t1, &t2); iv_sqrt(&nA, &nA2);
                    iv_sqr(&t1, &B->X.x); iv_sqr(&t2, &B->X.y); iv_add(&nB2, &t1, &t2); iv_sqrt(&nB, &nB2);
                    iv_mul(&denom, &nA, &nB);
                    iv_div(&sn, &c_crs, &denom);
                    mpfr_add(S_hi, S_hi, sn.hi, MPFR_RNDU);
                    iv_clear(&nA2); iv_clear(&nB2); iv_clear(&nA); iv_clear(&nB); iv_clear(&denom); iv_clear(&sn);
                } else {
                    n_obt++;
                }
                iv_clear(&c_crs); iv_clear(&c_dot); iv_clear(&t1); iv_clear(&t2);

                if (A->body >= 0 && A->body == B->body) {
                    /* Same-body edge rewriting (Section 4) */
                    int b = A->body, kx = PIDX[b][0], ky = PIDX[b][1], kp = PIDX[b][2];
                    Iv wx, wy, rwx, rwy, axb, t1, t2, wx2, wy2, wn2, wn;
                    iv_init(&wx); iv_init(&wy); iv_init(&rwx); iv_init(&rwy); iv_init(&axb);
                    iv_init(&t1); iv_init(&t2); iv_init(&wx2); iv_init(&wy2); iv_init(&wn2); iv_init(&wn);

                    iv_sub(&wx, &B->bp->qx, &A->bp->qx);
                    iv_sub(&wy, &B->bp->qy, &A->bp->qy);
                    iv_sqr(&wx2, &wx); iv_sqr(&wy2, &wy); iv_add(&wn2, &wx2, &wy2); iv_sqrt(&wn, &wn2);

                    iv_mul(&t1, &cos_phi[b], &wx); iv_mul(&t2, &sin_phi[b], &wy); iv_sub(&rwx, &t1, &t2);
                    iv_mul(&t1, &sin_phi[b], &wx); iv_mul(&t2, &cos_phi[b], &wy); iv_add(&rwy, &t1, &t2);

                    iv_mul(&t1, &A->bp->qx, &B->bp->qy); iv_mul(&t2, &A->bp->qy, &B->bp->qx); iv_sub(&axb, &t1, &t2);

                    VecBall tB, RwB; vb_init(&tB); vb_init(&RwB);
                    iv_set(&tB.x, &c[kx]); iv_set(&tB.y, &c[ky]); mpfr_set(tB.r, hxy_hi[b], MPFR_RNDU);
                    iv_set(&RwB.x, &rwx); iv_set(&RwB.y, &rwy); mpfr_mul(RwB.r, wn.hi, hphi_hi[b], MPFR_RNDU);

                    Iv cr_c, total_cr, half_cr; mpfr_t cr_r, min_cr;
                    iv_init(&cr_c); iv_init(&total_cr); iv_init(&half_cr);
                    mpfr_init2(cr_r, PREC); mpfr_init2(min_cr, PREC);
                    vb_cross(&cr_c, cr_r, &tB, &RwB);
                    iv_add(&total_cr, &axb, &cr_c);
                    mpfr_sub(min_cr, total_cr.lo, cr_r, MPFR_RNDD);
                    if (mpfr_sgn(min_cr) <= 0) { ok = 0; }

                    iv_div_ui(&half_cr, &total_cr, 2);
                    iv_add(&F_w, &F_w, &half_cr);

                    Iv hrwx, hrwy; iv_init(&hrwx); iv_init(&hrwy);
                    iv_div_ui(&hrwx, &rwx, 2); iv_div_ui(&hrwy, &rwy, 2);
                    iv_add(&g_w[kx], &g_w[kx], &hrwy);
                    iv_sub(&g_w[ky], &g_w[ky], &hrwx);

                    if (kp >= 0) {
                        /* g_phi += 0.5 * (t_x * rwx + t_y * rwy) */
                        Iv gp; iv_init(&gp);
                        iv_mul(&t1, &c[kx], &rwx); iv_mul(&t2, &c[ky], &rwy);
                        iv_add(&gp, &t1, &t2); iv_div_ui(&gp, &gp, 2);
                        iv_add(&g_w[kp], &g_w[kp], &gp);
                        iv_clear(&gp);

                        /* H_{kx, kp} += 0.5 * rwx +/- 0.5*|w|*h_phi */
                        mpfr_t hrw; mpfr_init2(hrw, PREC);
                        mpfr_div_2ui(hrw, RwB.r, 1, MPFR_RNDU);
                        iv_add(&H_w[kx][kp], &H_w[kx][kp], &hrwx);
                        iv_add(&H_w[kp][kx], &H_w[kp][kx], &hrwx);
                        mpfr_add(R_w[kx][kp], R_w[kx][kp], hrw, MPFR_RNDU);
                        mpfr_add(R_w[kp][kx], R_w[kp][kx], hrw, MPFR_RNDU);

                        iv_add(&H_w[ky][kp], &H_w[ky][kp], &hrwy);
                        iv_add(&H_w[kp][ky], &H_w[kp][ky], &hrwy);
                        mpfr_add(R_w[ky][kp], R_w[ky][kp], hrw, MPFR_RNDU);
                        mpfr_add(R_w[kp][ky], R_w[kp][ky], hrw, MPFR_RNDU);
                        mpfr_clear(hrw);

                        /* H_{kp, kp} += -0.5 * (t x Rw) */
                        Iv neg_hc; iv_init(&neg_hc);
                        iv_div_ui(&neg_hc, &cr_c, 2); iv_neg(&neg_hc, &neg_hc);
                        iv_add(&H_w[kp][kp], &H_w[kp][kp], &neg_hc);
                        mpfr_t hcr; mpfr_init2(hcr, PREC);
                        mpfr_div_2ui(hcr, cr_r, 1, MPFR_RNDU);
                        mpfr_add(R_w[kp][kp], R_w[kp][kp], hcr, MPFR_RNDU);
                        iv_clear(&neg_hc); mpfr_clear(hcr);
                    }

                    iv_clear(&hrwx); iv_clear(&hrwy);
                    iv_clear(&cr_c); iv_clear(&total_cr); iv_clear(&half_cr);
                    mpfr_clear(cr_r); mpfr_clear(min_cr);
                    vb_clear(&tB); vb_clear(&RwB);
                    iv_clear(&wx); iv_clear(&wy); iv_clear(&rwx); iv_clear(&rwy); iv_clear(&axb);
                    iv_clear(&t1); iv_clear(&t2); iv_clear(&wx2); iv_clear(&wy2); iv_clear(&wn2); iv_clear(&wn);
                } else {
                    /* Edge between different bodies or disc */
                    Iv cr_c, half_cr; mpfr_t cr_r, min_cr;
                    iv_init(&cr_c); iv_init(&half_cr); mpfr_init2(cr_r, PREC); mpfr_init2(min_cr, PREC);
                    vb_cross(&cr_c, cr_r, &A->X, &B->X);
                    mpfr_sub(min_cr, cr_c.lo, cr_r, MPFR_RNDD);
                    if (mpfr_sgn(min_cr) <= 0) { ok = 0; }
                    iv_div_ui(&half_cr, &cr_c, 2);
                    iv_add(&F_w, &F_w, &half_cr);

                    /* First derivatives */
                    Iv t1, t2, gc; iv_init(&t1); iv_init(&t2); iv_init(&gc);
                    for (int ia = 0; ia < A->np; ia++) {
                        iv_mul(&t1, &A->D[ia].x, &B->X.y); iv_mul(&t2, &A->D[ia].y, &B->X.x);
                        iv_sub(&gc, &t1, &t2); iv_div_ui(&gc, &gc, 2);
                        iv_add(&g_w[A->pk[ia]], &g_w[A->pk[ia]], &gc);
                    }
                    for (int ib = 0; ib < B->np; ib++) {
                        iv_mul(&t1, &A->X.x, &B->D[ib].y); iv_mul(&t2, &A->X.y, &B->D[ib].x);
                        iv_sub(&gc, &t1, &t2); iv_div_ui(&gc, &gc, 2);
                        iv_add(&g_w[B->pk[ib]], &g_w[B->pk[ib]], &gc);
                    }
                    iv_clear(&t1); iv_clear(&t2); iv_clear(&gc);

                    /* Second derivatives */
                    Iv hc; mpfr_t hr; iv_init(&hc); mpfr_init2(hr, PREC);
                    if (A->np == 3) {
                        vb_cross(&hc, hr, &A->DD, &B->X);
                        iv_div_ui(&hc, &hc, 2); mpfr_div_2ui(hr, hr, 1, MPFR_RNDU);
                        int k = A->pk[2];
                        iv_add(&H_w[k][k], &H_w[k][k], &hc);
                        mpfr_add(R_w[k][k], R_w[k][k], hr, MPFR_RNDU);
                    }
                    if (B->np == 3) {
                        vb_cross(&hc, hr, &A->X, &B->DD);
                        iv_div_ui(&hc, &hc, 2); mpfr_div_2ui(hr, hr, 1, MPFR_RNDU);
                        int k = B->pk[2];
                        iv_add(&H_w[k][k], &H_w[k][k], &hc);
                        mpfr_add(R_w[k][k], R_w[k][k], hr, MPFR_RNDU);
                    }
                    for (int ia = 0; ia < A->np; ia++) {
                        for (int ib = 0; ib < B->np; ib++) {
                            vb_cross(&hc, hr, &A->D[ia], &B->D[ib]);
                            iv_div_ui(&hc, &hc, 2); mpfr_div_2ui(hr, hr, 1, MPFR_RNDU);
                            int ka = A->pk[ia], kb = B->pk[ib];
                            iv_add(&H_w[ka][kb], &H_w[ka][kb], &hc);
                            mpfr_add(R_w[ka][kb], R_w[ka][kb], hr, MPFR_RNDU);
                            if (ka != kb) {
                                iv_add(&H_w[kb][ka], &H_w[kb][ka], &hc);
                                mpfr_add(R_w[kb][ka], R_w[kb][ka], hr, MPFR_RNDU);
                            }
                        }
                    }
                    iv_clear(&hc); mpfr_clear(hr);
                    iv_clear(&cr_c); iv_clear(&half_cr); mpfr_clear(cr_r); mpfr_clear(min_cr);
                }
            }

            /* Lemma 3.3 angle test: S/4 + n_obt/2 + run_edges/MD < 2 */
            if (ok) {
                mpfr_t lhs, t1, t2, two;
                mpfr_init2(lhs, PREC); mpfr_init2(t1, PREC); mpfr_init2(t2, PREC); mpfr_init2(two, PREC);
                mpfr_div_2ui(lhs, S_hi, 2, MPFR_RNDU);
                mpfr_set_si(t1, n_obt, MPFR_RNDU); mpfr_div_2ui(t1, t1, 1, MPFR_RNDU);
                mpfr_add(lhs, lhs, t1, MPFR_RNDU);
                mpfr_set_si(t2, run_edges, MPFR_RNDU); mpfr_div_ui(t2, t2, (unsigned long)MD, MPFR_RNDU);
                mpfr_add(lhs, lhs, t2, MPFR_RNDU);
                mpfr_set_ui(two, 2, MPFR_RNDD);
                if (!mpfr_less_p(lhs, two)) ok = 0;
                mpfr_clear(lhs); mpfr_clear(t1); mpfr_clear(t2); mpfr_clear(two);
            }
            mpfr_clear(S_hi);

            /* Accumulate with weight lam_iv */
            if (ok) {
                Iv tmp; iv_init(&tmp);
                iv_mul(&tmp, &lam_iv, &F_w); iv_add(&F_tot, &F_tot, &tmp);
                for (int k = 0; k < NP; k++) {
                    iv_mul(&tmp, &lam_iv, &g_w[k]); iv_add(&g_tot[k], &g_tot[k], &tmp);
                    for (int l = 0; l < NP; l++) {
                        iv_mul(&tmp, &lam_iv, &H_w[k][l]); iv_add(&H_tot[k][l], &H_tot[k][l], &tmp);
                        mpfr_t rt; mpfr_init2(rt, PREC);
                        mpfr_mul(rt, lam_hi, R_w[k][l], MPFR_RNDU);
                        mpfr_add(R_tot[k][l], R_tot[k][l], rt, MPFR_RNDU);
                        mpfr_clear(rt);
                    }
                }
                iv_clear(&tmp);
            }

            iv_clear(&F_w);
            for (int k = 0; k < NP; k++) {
                iv_clear(&g_w[k]);
                for (int l = 0; l < NP; l++) { iv_clear(&H_w[k][l]); mpfr_clear(R_w[k][l]); }
            }
        }

        for (int i = 0; i < nv; i++) vvert_clear(&vs[i]);
        free(vs); free(isrun);
        iv_clear(&lam_iv); mpfr_clear(lam_hi);
    }

    if (ok && mpq_cmp(lam_sum, one_q) > 0) ok = 0;
    mpq_clear(lam_sum); mpq_clear(lam_q); mpq_clear(one_q);

    /* Lemma 4.1 Taylor lower bound */
    if (ok) {
        mpfr_t LB; mpfr_init2(LB, PREC);
        mpfr_set(LB, F_tot.lo, MPFR_RNDD);

        for (int k = 0; k < NP; k++) {
            mpfr_t a_lo, G_hi, hk, hk2, mu, two_a_h;
            mpfr_init2(a_lo, PREC); mpfr_init2(G_hi, PREC); mpfr_init2(hk, PREC);
            mpfr_init2(hk2, PREC); mpfr_init2(mu, PREC); mpfr_init2(two_a_h, PREC);

            mpfr_sub(a_lo, H_tot[k][k].lo, R_tot[k][k], MPFR_RNDD);
            mpfr_div_2ui(a_lo, a_lo, 1, MPFR_RNDD);
            iv_abs_hi(G_hi, &g_tot[k]);
            mpfr_set(hk, h_hi[k], MPFR_RNDU);

            if (mpfr_sgn(a_lo) > 0) {
                /* compare G_hi < 2 * a_lo * h_lo */
                mpfr_mul(two_a_h, a_lo, h[k].lo, MPFR_RNDD);
                mpfr_mul_2ui(two_a_h, two_a_h, 1, MPFR_RNDD);
                if (mpfr_less_p(G_hi, two_a_h)) {
                    /* mu = -G_hi^2 / (4 * a_lo) rounded down */
                    mpfr_t num, den; mpfr_init2(num, PREC); mpfr_init2(den, PREC);
                    mpfr_mul(num, G_hi, G_hi, MPFR_RNDU);
                    mpfr_mul_2ui(den, a_lo, 2, MPFR_RNDD);
                    mpfr_div(mu, num, den, MPFR_RNDU);
                    mpfr_neg(mu, mu, MPFR_RNDD);
                    mpfr_clear(num); mpfr_clear(den);
                } else {
                    /* mu = -G_hi * h_hi + a_lo * h_lo^2 rounded down */
                    mpfr_t t1, t2; mpfr_init2(t1, PREC); mpfr_init2(t2, PREC);
                    mpfr_mul(t1, G_hi, hk, MPFR_RNDU);
                    mpfr_neg(t1, t1, MPFR_RNDD);
                    mpfr_mul(hk2, h[k].lo, h[k].lo, MPFR_RNDD);
                    mpfr_mul(t2, a_lo, hk2, MPFR_RNDD);
                    mpfr_add(mu, t1, t2, MPFR_RNDD);
                    mpfr_clear(t1); mpfr_clear(t2);
                }
            } else {
                /* a_lo <= 0: mu = -G_hi * h_hi + a_lo * h_hi^2 rounded down */
                mpfr_t t1, t2; mpfr_init2(t1, PREC); mpfr_init2(t2, PREC);
                mpfr_mul(t1, G_hi, hk, MPFR_RNDU);
                mpfr_neg(t1, t1, MPFR_RNDD);
                mpfr_mul(hk2, hk, hk, MPFR_RNDU);
                mpfr_mul(t2, a_lo, hk2, MPFR_RNDD);
                mpfr_add(mu, t1, t2, MPFR_RNDD);
                mpfr_clear(t1); mpfr_clear(t2);
            }
            mpfr_add(LB, LB, mu, MPFR_RNDD);
            mpfr_clear(a_lo); mpfr_clear(G_hi); mpfr_clear(hk);
            mpfr_clear(hk2); mpfr_clear(mu); mpfr_clear(two_a_h);
        }

        /* Off-diagonal penalty: -0.5 * sum_{k!=l} (|H_kl| + R_kl) * h_k * h_l */
        for (int k = 0; k < NP; k++) {
            for (int l = 0; l < NP; l++) {
                if (k == l) continue;
                mpfr_t ah, term; mpfr_init2(ah, PREC); mpfr_init2(term, PREC);
                iv_abs_hi(ah, &H_tot[k][l]);
                mpfr_add(ah, ah, R_tot[k][l], MPFR_RNDU);
                mpfr_mul(term, ah, h_hi[k], MPFR_RNDU);
                mpfr_mul(term, term, h_hi[l], MPFR_RNDU);
                mpfr_div_2ui(term, term, 1, MPFR_RNDU);
                mpfr_sub(LB, LB, term, MPFR_RNDD);
                mpfr_clear(ah); mpfr_clear(term);
            }
        }

        *out_lb = mpfr_get_d(LB, MPFR_RNDD);
        if (!mpfr_greater_p(LB, TAU_IV.hi)) ok = 0;
        mpfr_clear(LB);
    } else {
        *out_lb = -1e9;
    }

    iv_clear(&F_tot);
    for (int k = 0; k < NP; k++) {
        iv_clear(&g_tot[k]); iv_clear(&c[k]); iv_clear(&h[k]); mpfr_clear(h_hi[k]);
        for (int l = 0; l < NP; l++) { iv_clear(&H_tot[k][l]); mpfr_clear(R_tot[k][l]); }
    }
    for (int b = 0; b < NB; b++) {
        mpfr_clear(hxy_hi[b]); mpfr_clear(hphi_hi[b]);
        iv_clear(&cos_phi[b]); iv_clear(&sin_phi[b]);
    }
    return ok;
}

/* ---- Threaded verification ---- */
typedef struct {
    int tid, nthreads;
    size_t checked, failed;
    double min_lb;
} WorkerRes;

static void *worker_fn(void *arg) {
    WorkerRes *wr = (WorkerRes *)arg;
    wr->checked = 0; wr->failed = 0; wr->min_lb = 1e9;
    for (size_t i = (size_t)wr->tid; i < NLEAVES; i += (size_t)wr->nthreads) {
        double lb = 1e9;
        int ok = verify_leaf(&LEAVES[i], &lb);
        wr->checked++;
        if (!ok) wr->failed++;
        if (LEAVES[i].type == 255 && lb < wr->min_lb) wr->min_lb = lb;
    }
    return NULL;
}

int main(int argc, char **argv) {
    if (argc < 3) {
        fprintf(stderr, "Usage: %s HEADER.json CERT.bin [NTHREADS]\n", argv[0]);
        return 1;
    }
    int nthreads = (argc >= 4) ? atoi(argv[3]) : 4;
    if (nthreads < 1) nthreads = 1;

    parse_header(argv[1]);
    printf("Independent Verifier C (MPFR %s, %d-bit endpoint intervals + GMP mpq_t): bodies",
           mpfr_get_version(), PREC);
    for (int b = 0; b < NB; b++) printf(" %d", BN[b]);
    printf(", tau = "); mpq_out_str(stdout, 10, TAU_Q); printf("\n");

    check_geometry_and_init_tables();

    CERT_BUF = (uint8_t *)read_entire_file(argv[2], &CERT_LEN);
    if (CERT_LEN < 8 || memcmp(CERT_BUF, "C13BCERT", 8) != 0) {
        fprintf(stderr, "FAIL: bad magic header\n");
        return 1;
    }

    mpq_t lo[MAXP], hi[MAXP];
    for (int k = 0; k < NP; k++) {
        mpq_init(lo[k]); mpq_init(hi[k]);
        mpq_set(lo[k], DOM_LO[k]); mpq_set(hi[k], DOM_HI[k]);
    }
    size_t end_pos = walk_tree(8, lo, hi);
    for (int k = 0; k < NP; k++) { mpq_clear(lo[k]); mpq_clear(hi[k]); }

    if (end_pos != CERT_LEN) {
        fprintf(stderr, "FAIL: trailing bytes in certificate (%zu != %zu)\n", end_pos, CERT_LEN);
        return 1;
    }
    printf("  tree complete: %zu leaves (%zu Taylor, %zu excluded)\n", NLEAVES, NTAYLOR, NEXCL);

    pthread_t *ths = calloc((size_t)nthreads, sizeof(pthread_t));
    WorkerRes *wrs = calloc((size_t)nthreads, sizeof(WorkerRes));
    for (int t = 0; t < nthreads; t++) {
        wrs[t].tid = t; wrs[t].nthreads = nthreads;
        pthread_create(&ths[t], NULL, worker_fn, &wrs[t]);
    }
    size_t tot_checked = 0, tot_failed = 0;
    double global_min = 1e9;
    for (int t = 0; t < nthreads; t++) {
        pthread_join(ths[t], NULL);
        tot_checked += wrs[t].checked;
        tot_failed += wrs[t].failed;
        if (wrs[t].min_lb < global_min) global_min = wrs[t].min_lb;
    }
    free(ths); free(wrs);

    printf("  leaves checked: %zu, failures: %zu, min certified leaf bound: %.12f\n",
           tot_checked, tot_failed, global_min);
    if (tot_failed == 0 && tot_checked == NLEAVES) {
        printf("INDEPENDENT VERIFIER RESULT: PASS  (tau = ");
        mpq_out_str(stdout, 10, TAU_Q);
        printf(")\n");
        return 0;
    } else {
        printf("INDEPENDENT VERIFIER RESULT: FAIL\n");
        return 1;
    }
}
