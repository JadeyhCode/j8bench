# j8bench — Jadeight（j8）跨语言性能基准测试

对比 **Jadeight** 语言的虚拟机（解释器与 `--jit`）与 CPython、Node.js、Java（JIT 与纯解释器 `-Xint`）、原生 C 在三个典型基准上的实测性能。所有数据均可一键复现，且每次运行都会校验精确计算结果。

- 编译器仓库：[JadeyhCode/JadeightCompiler](https://github.com/JadeyhCode/JadeightCompiler)
- 虚拟机仓库：[JadeyhCode/Jadeight2ReWrite](https://github.com/JadeyhCode/Jadeight2ReWrite)

## 测试环境

- **CPU**：Intel(R) Xeon(R) E5-2470 v2 @ 2.40GHz（单线程测试）
- **系统**：Ubuntu 22.04（Linux 6.8.0）
- **被测版本**：JadeightCompiler `68737ea`（`j8c`）、Jadeight2ReWrite `b7e02e5`（VM，`j8run`）
- **对照运行时**：Python 3.10.12、Node v24.1.0、OpenJDK 17.0.21（HotSpot C2 / `-Xint`）、gcc 11.4（`-O2`）
- **方法**：2026-12-25 同一次会话内重新编译全部基准，每项连续运行 3 次取最小值（min of 3）。

## 基准与校验值

| 基准 | 工作量 | 必须得到的精确结果 |
|---|---|---|
| `fib` | `fib(32)` 递归（约 700 万次函数调用） | `2178309` |
| `loop` | `1..50,000,000` 的 `u64` 累加 | `1250000025000000` |
| `sieve` | 埃氏筛 N = 2,000,000（统计素数个数） | `148933` |

## 实测结果（秒，越小越快）

| 基准 | j8 -O2 解释器 | **j8 -O2 `--jit`** | j8 -O0 解释器 | j8 -O0 `--jit` | CPython 3.10 | Node 24 | Java 17 JIT | Java 17 `-Xint` | C -O2 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `fib` | 3.346 | **0.336** | 2.958 | 0.394 | 1.101 | 0.155 | 0.077 | 0.872 | 0.010 |
| `loop` | 22.247 | **0.282** | 22.378 | 0.327 | 7.633 | 0.183 | 0.167 | 1.381 | 0.001 |
| `sieve` | 4.627 | **0.084** | 5.564 | 0.100 | 1.705 | 0.138 | 0.155 | 0.250 | 0.017 |

> 注：j8 解释器列中的 `-O0` 与 `-O2` 差距不大，是因为该 VM 的热点开销在字节码分发本身；性能跃升主要来自 `--jit`（模板 JIT）执行路径。C 的 `loop` 在 `-O2` 下被编译器常量折叠优化成了常数，不代表循环可普遍达到 1 ms。

### 相对倍数（以 j8 -O2 `--jit` 为基准）

| 对比项 | fib | loop | sieve |
|---|---:|---:|---:|
| `--jit` 相对自身解释器加速 | **10.0×** | **78.8×** | **55.5×** |
| 比 CPython 3.10 **快** | **3.28×** | **27.0×** | **20.4×** |
| 比 Java 17 `-Xint` **快** | **2.60×** | **4.89×** | **2.99×** |
| 比 Node 24 | 慢 2.16× | 慢 1.54× | **快 1.66×** |
| 比 Java 17 (JIT) | 慢 4.33× | 慢 1.69× | **快 1.85×** |
| 比原生 C `-O2` | 慢 ~35× | —（C 被常量折叠） | 慢 ~4.9× |

### 客观结论（哪些话能说，哪些不能说）

- ✅ **能说**：
  - 在 `j8 --jit` 下，Jadeight 在 fib / loop / sieve 三个基准上**均显著快于 CPython**（快 3.3× 到 27×），也全部快于 Java 纯解释器（`-Xint`）。
  - 在埃氏筛 `sieve` 上，`j8 --jit`（0.084s）**快于 Node 24（0.138s）和 Java 17 JIT（0.155s）**，且与原生 C `-O2` 仅差约 5 倍。
  - `--jit` 相对自身解释器有 **10×–78×** 的加速。
- ❌ **不能笼统说**：
  - 不能声称“比 Node/V8 或 Java JIT 全面快”——递归 `fib` 上 V8/HotSpot 仍领先 2.2× / 4.3×。
  - 纯解释器（不加 `--jit`）目前慢于 CPython，这是栈机字节码分发的固有开销。
  - 微基准循环不能直接外推大型工程吞吐；`loop` 这类简单循环在 C 与 JIT 下会被部分常量折叠。

## 一键复现

```bash
# 1. 并排编译器与虚拟机仓库
git clone https://github.com/JadeyhCode/Jadeight2ReWrite.git
git clone https://github.com/JadeyhCode/JadeightCompiler.git
cd JadeightCompiler && cmake -S . -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build --target j8c j8run && cd ..

# 2. 运行跑分（脚本会自动编译所有基准、断言精确输出并生成 results.json）
git clone https://github.com/JadeyhCode/j8bench.git
cd j8bench
python3 run_bench.py --j8c ../JadeightCompiler/build/j8c --j8run ../JadeightCompiler/build/j8run
```

单独手测 j8 命令：

```bash
../JadeightCompiler/build/j8c bench_sieve.j8 -o build/bench_sieve_O2.bc -O2
../JadeightCompiler/build/j8run build/bench_sieve_O2.bc          # 解释器
../JadeightCompiler/build/j8run build/bench_sieve_O2.bc --jit    # 模板 JIT
```

**已知解析坑**：`j8` 的 `u64`/`f64` 用 `print` 输出时是**逐字符一行**（`1\n2\n3\n`），而 `u32` 是整行输出；解析时去掉 `=====` banner 后，若为多行单数字需拼接（`run_bench.py` 的 `parse_j8` 已处理）。

## 文件说明

- `bench_{fib,loop,sieve}.j8`：Jadeight 源码
- `bench_{fib,loop,sieve}.{py,mjs,c}`、`Bench*.java`：各对照语言同算法实现
- `run_bench.py`：自动化跑分、结果校验与 JSON 导出脚本
- `results.json`：最近一次实测的完整数据（含环境元数据、min 与全部单次耗时）

## 历史数据存档（v2 旧虚拟机，已过时）

> 以下为 2026-08 旧版 ISA v2 虚拟机（尚未启用当前模板 JIT）数据，仅作演进存档，不代表当前实现：

| 基准 | 旧版 j8-O2 | 当时 Python | 当时 Node | 当时 Java |
|---|---:|---:|---:|---:|
| fib | 2.27s | 1.09s | 0.102s | 0.067s |
| loop | 17.4s | 6.73s | 0.124s | 0.097s |
| sieve | 3.46s | 1.55s | 0.080s | 0.084s |
