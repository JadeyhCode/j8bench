// bench_fib.c — 递归斐波那契（原生基线）
#include <stdio.h>
#include <stdint.h>
static uint64_t fib(uint64_t n) {
    if (n < 2) return n;
    return fib(n - 1) + fib(n - 2);
}
int main(void) { printf("%llu\n", (unsigned long long)fib(32)); return 0; }
