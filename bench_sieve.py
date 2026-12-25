# bench_sieve.py — 埃拉托斯特尼筛（bytearray = u8 数组的等价物）
N = 2000000
flags = bytearray([1]) * (N + 1)
flags[0] = flags[1] = 0
cnt = 0
for i in range(2, N + 1):
    if flags[i]:
        cnt += 1
        j = i + i
        while j <= N:
            flags[j] = 0
            j += i
print(cnt)
