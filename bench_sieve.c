// bench_sieve.c — 埃拉托斯特尼筛（原生基线）
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int main(void) {
    const int N = 2000000;
    unsigned char* flags = (unsigned char*)malloc(N + 1);
    memset(flags, 1, N + 1);
    flags[0] = flags[1] = 0;
    int cnt = 0;
    for (int i = 2; i <= N; i++) {
        if (flags[i]) {
            cnt++;
            for (int j = i + i; j <= N; j += i) flags[j] = 0;
        }
    }
    printf("%d\n", cnt);
    free(flags);
    return 0;
}
