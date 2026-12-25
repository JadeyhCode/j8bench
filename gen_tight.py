#!/usr/bin/env python3
# gen_tight.py — 生成最精简循环的 jasm（解释器地板速度测试）
# 循环：x += 1; i += 1; while (i < N)。分支用 cond*K+C+bcBase → JMP_IND（ISA 无数据依赖条件跳转）。
# 指令尺寸模型：STACK_INIT=9, GET_ADDRS=1, END=1, ADD/CMP/MUL/JMP_IND=1,
#               REG_PUSH/REG_POP=2, REG_MOVI_U64=10, REG_MOVI_U32=6, REG_LOAD/STORE=11
import sys, re

N = int(sys.argv[1]) if len(sys.argv) > 1 else 20000000

# --- 布局计算（offset 从 0 开始） ---
off = 0
def add(sz, line):
    global off
    off += sz
    return (sz, line, off - sz)

s = []
s.append(add(9,  "STACK_INIT 16384, 2048"))
s.append(add(1,  "GET_ADDRS"))
s.append(add(2,  "REG_POP_U64 R11"))   # mgr
s.append(add(2,  "REG_POP_U64 R10"))   # ds
s.append(add(2,  "REG_POP_U64 R9"))    # sizeAddr
s.append(add(2,  "REG_POP_U64 R12"))   # bcBase
s.append(add(10, "REG_MOVI_U64 R0, 0"))    # x = 0
s.append(add(10, "REG_MOVI_U64 R1, 0"))    # i = 0
s.append(add(10, "REG_MOVI_U64 R2, 1"))    # one
s.append(add(10, f"REG_MOVI_U64 R3, {N}")) # limit
loop_start = off
s.append(add(2,  "REG_PUSH_U64 R0"))
s.append(add(2,  "REG_PUSH_U64 R2"))
s.append(add(1,  "ADD_U64"))
s.append(add(2,  "REG_POP_U64 R0"))    # x = x + 1
s.append(add(2,  "REG_PUSH_U64 R1"))
s.append(add(2,  "REG_PUSH_U64 R2"))
s.append(add(1,  "ADD_U64"))
s.append(add(2,  "REG_POP_U64 R1"))    # i = i + 1
s.append(add(2,  "REG_PUSH_U64 R1"))
s.append(add(2,  "REG_PUSH_U64 R3"))
s.append(add(1,  "CMP_LT_U64"))        # push u8 (i < N)
s.append(add(2,  "REG_POP_U8 R4"))     # cond -> R4
s.append(add(2,  "REG_PUSH_U64 R4"))   # widen to u8->u64
branch_off = off
s.append(add(10, "REG_MOVI_U64 R5, K"))    # K = taken - fall (mod 2^64)
s.append(add(2,  "REG_PUSH_U64 R5"))
s.append(add(1,  "MUL_U64"))
s.append(add(10, "REG_MOVI_U64 R5, C"))    # C = fall
s.append(add(2,  "REG_PUSH_U64 R5"))
s.append(add(1,  "ADD_U64"))
s.append(add(2,  "REG_PUSH_U64 R12"))
s.append(add(1,  "ADD_U64"))
s.append(add(1,  "JMP_IND"))
fall = off
s.append(add(10, "REG_MOVI_U64 R6, 999"))  # sentinel: 循环退出后到达
s.append(add(1,  "END"))

# 校验尺寸模型自洽
assert fall == branch_off + (10+2+1+10+2+1+2+1+1), (fall, branch_off)
K = (loop_start - fall) % (1 << 64)
C = fall

# 生成 jasm 文本
out = []
out.append(f"; tight_loop.jasm — 地板速度: x+=1 / i+=1 / while(i<{N})")
out.append(".ARGS 0")
out.append(".RETS 0")
out.append(".ENTRY 0")
for sz, line, _ in s:
    line = re.sub(r"\bK\b", str(K), line)
    line = re.sub(r"\bC\b", str(C), line)
    out.append(line)
open("tight_loop.jasm", "w").write("\n".join(out) + "\n")
print(f"loop_start={loop_start} fall={fall} K={K} C={C} total={off} bytes")
