// bench_loop.c — 纯算术循环（原生基线）
#include <stdio.h>
#include <stdint.h>
int main(void) {
    uint64_t s = 0;
    for (uint64_t i = 1; i <= 50000000ULL; i++) s += i;
    printf("%llu\n", (unsigned long long)s);
    return 0;
}
