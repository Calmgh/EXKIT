# EXKIT — MetaTrader EX4/EX5 取证与逆向工具箱

**纯 Python 标准库**（仅 `x64lift` / `x64sem` 需要可选依赖 `capstone`）。
面向 `.ex4`（MT4）与 `.ex5`（MT5）编译产物的**静态取证分析**：识别、字段提取、
资源清单、字符串池还原、运行时取池、原生代码镜像分析，以及一份**如实标注边界**
的逆向进度账本。

> 本项目**不提供**「把 .ex4/.ex5 还原成可编译 MQL 源码」的功能。
> 原因不是工程量，而是三条独立的硬约束（见 [docs/FINDINGS.md](docs/FINDINGS.md) 的 E 段）：
> 装入即 JIT 编译成原生 x64（无 VM 字节码可反编译）、符号/类型信息编译后不存在、
> 体（0x2E8 之后的载荷）是逐文件 32B 盐白化 + 自研压缩，其压缩器未定位。
> 任何声称「一键还原源码」的工具在本文样本上都应被怀疑。

## 能做什么（有实测数字支撑）

| 能力 | 模块 | 验证 |
|---|---|---|
| EX4/EX5 识别与头部字段 | `mql_header` | 1,098 个真实样本（116 ex4 / 982 ex5）**零误判** |
| 编译时间 `u32@0xA0` | `mql_header` | 与文件 mtime 秒级一致，EX4/EX5 通用（18/18） |
| EX4 批次 nonce `0x78..0x80` | `mql_header` | 同 ~15.6ms tick 内编译产物相同、跨 tick 不同 |
| 资源记录表（156B 定长） | `mql_resource` | 179 样本：5 表 / 25 条 / 名字 25/25 可读 |
| 字符串池记录（A / B′ 形态） | `mql_pool` | 真实内存 dump：38 表 / 391 条 |
| 运行时只读取池 | `mql_load` | 实盘复验：494 条/副本、jaccard **0.915**、GT **20/20**、1.8–2.1s |
| 执行期代码页定位 | `mql_exec` | 七判据在真实代码页上 **7/7**；全快照 32,101 块筛到 1 个 |
| 原生 x64 语义骨架 | `x64lift` | 405KB 镜像：**138 函数** / 83,331 指令 / call 解析 **96.58%** |
| 函数↔字符串语义标签 | `x64sem` | **496 对象 / 455 引用点 / 187 对 / 39 函数 / 132 串** |
| GT 验收器 | `mql_gtcheck` | 命中率口径（不接受字节相等，因编译非确定性） |
| MQL 风格骨架输出 | `mql_emit` | 951 行 / 57 项自检；**全注释占位，明确声明非反编译输出** |
| 取证总报告 | `mql` | 聚合层，产出 verdict / facts / iocs / risk / limits |

## 做不到什么（同样有实测支撑）

| 项 | 状态 | 依据 |
|---|---|---|
| 体解码算法 | 未解 | 4 条路全否定：静态、Unicorn 模拟、WriteFile 打桩、动态下断 |
| VM 字节码指令流 | 未解 | 记录格式已定（`[c:1][operands:d][dw:4][tail:1]`），但跨片段续接站点需运行时寄存器 |
| 可读 MQL4/MQL5 源码 | 不可达 | 装入即 JIT；符号表编译后不存在 |
| opcode 真名 | 0 条 | `mql_opcodes` 全为 `op_0xNN` 占位，**不具权威性** |

逐条证据、作废结论、否定实验的完整记录见 **[docs/FINDINGS.md](docs/FINDINGS.md)**（82 条结论 + 19 条作废清单）。

## 安装

```bash
git clone <this repo>
cd EXKIT
python -c "import exkit; print(exkit.__version__)"
```

无需安装依赖。要用 `x64lift`/`x64sem` 时：

```bash
pip install capstone      # 可选
```

## 快速开始

```python
import exkit.mql_header as H
info = H.analyze(open("SomeEA.ex5", "rb").read())
print(info["kind"], info["program_type"], info["build"],
      info["compile_time"], info["description"], info["program_version"])
```

聚合报告：

```python
import exkit.mql as M
report = M.examine(open("SomeEA.ex5", "rb").read())
print(report["verdict"], report["risk"])
for fact in report["facts"][:10]:
    print("-", fact)
print("局限:", report["limits"])
```

## 自检

```bash
python selftest_all.py            # 逐模块跑，输出通过/跳过/失败
python -m exkit.mql_header        # 单模块
```

部分模块的自检需要**外部真实样本**（`.ex4/.ex5` 与内存 dump，不随仓库分发）。
把样本根目录指过去：

```bash
# Windows PowerShell
$env:EXKIT_SAMPLES = "D:\samples\_ex4samples"
# bash
export EXKIT_SAMPLES=/data/samples/_ex4samples
```

未设置时，依赖样本的检查会标 `SKIP`（**不计失败**），合成数据检查照常运行。
这是刻意设计：**没有证据就跳过，不假装通过。**

## 模块地图

```
exkit/
  mql.py           聚合层：一次跑完全部分析并产出取证报告
  mql_header.py    头部字段（魔数/程序类型/build/机器代码页/描述/链接/版本号/编译时间）
  mql_container.py 容器与段结构
  mql_entropy.py   熵与加壳·加密统计信号
  mql_strings.py   字符串提取 + IOC 归类
  mql_imports.py   导入/API 名表
  mql_bytecode.py  代码段切分与指令流
  mql_opcodes.py   opcode 占位表（真名 0 条，无权威性）
  mql_crypt.py     加密判定 + XOR/RC4 有限解密
  mql_report.py    鉴定意见汇总
  mql_resource.py  资源记录表（156B 定长）
  mql_pool.py      字符串池记录（A / B′）
  mql_gtcheck.py   ground truth 命中率验收器
  mql_load.py      运行时只读取池（只读扫描，无权限抛错）
  mql_exec.py      执行期代码页定位（七判据）
  mql_emit.py      MQL 风格骨架（全注释）
  mql_dyn.py       动态调试最小面（read_at / patch_byte / restore_byte）
  mqldec.py        反编译进度账本（9 阶段四态）
  x64lift.py       原生 x64 语义骨架（可选 capstone）
  x64sem.py        函数↔字符串语义标签（可选 capstone）
```

## 纪律

- 只用标准库；`capstone` 为**可选**，缺失时显式抛错而非静默降级
- 每个模块自带合成数据自检；真实样本缺失时打印 `SKIP`，**不伪造通过**
- 无真实数据支撑的结论一律标「推断」
- 做不到的能力写进 `docs/FINDINGS.md` 的「不可交付」段，并附否定实验证据
- 作废结论**不删除**，全部保留在作废清单里（`R1`–`R19` 编号，含空缺编号的说明）

## 许可

MIT，见 [LICENSE](LICENSE)。

真实样本（179 个 `.ex4/.ex5`、GT 编译产物、内存 dump）**不随仓库分发**。
