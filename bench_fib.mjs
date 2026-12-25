// bench_fib.mjs — 递归斐波那契 (V8 JIT)
function fib(n) {
    if (n < 2) return n;
    return fib(n - 1) + fib(n - 2);
}
console.log(fib(32));
