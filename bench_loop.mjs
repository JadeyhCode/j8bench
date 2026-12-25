// bench_loop.mjs — 纯算术循环 (V8 JIT)
let s = 0;
for (let i = 1; i <= 50000000; i++) s += i;
console.log(s);
