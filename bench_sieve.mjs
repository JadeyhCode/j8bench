// bench_sieve.mjs — 埃拉托斯特尼筛 (Uint8Array = u8 数组等价物)
const N = 2000000;
const flags = new Uint8Array(N + 1).fill(1);
flags[0] = flags[1] = 0;
let cnt = 0;
for (let i = 2; i <= N; i++) {
    if (flags[i]) {
        cnt++;
        for (let j = i + i; j <= N; j += i) flags[j] = 0;
    }
}
console.log(cnt);
