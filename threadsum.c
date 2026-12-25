// threadsum.c — 多线程吞吐对照（pthread）：N 线程各累加 10M
// 用法: ./threadsum_c <threads>
#include <stdio.h>
#include <stdint.h>
#include <pthread.h>
#include <stdlib.h>

typedef struct { uint64_t sum; } result_t;
static result_t* g_res;
static int g_n;

static void* worker(void* arg) {
    int idx = (int)(intptr_t)arg;
    uint64_t s = 0;
    for (uint64_t i = 1; i <= 10000000ULL; i++) s += i;
    g_res[idx].sum = s;
    return NULL;
}

int main(int argc, char** argv) {
    int n = argc > 1 ? atoi(argv[1]) : 4;
    g_n = n;
    g_res = calloc(n, sizeof(result_t));
    pthread_t* th = malloc(n * sizeof(pthread_t));
    for (int i = 0; i < n; i++) pthread_create(&th[i], NULL, worker, (void*)(intptr_t)i);
    uint64_t total = 0;
    for (int i = 0; i < n; i++) { pthread_join(th[i], NULL); total += g_res[i].sum; }
    printf("%llu\n", (unsigned long long)total);
    return 0;
}
