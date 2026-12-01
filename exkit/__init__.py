# ============================================================
#  EXKIT  ·  Calmgh06
#  MetaTrader EX4/EX5 (MQL4/MQL5 编译产物) 取证与逆向工具箱
#  仅标准库；可选 capstone（x64lift/x64sem）
# ============================================================
"""exkit：EX4/EX5 取证与逆向工具箱（纯标准库，可选 capstone）。"""

__version__ = "1.0.0"
__author__ = "Calmgh06"
__watermark__ = "EXKIT by Calmgh06"

__all__ = [
    "mql",
    "mqldec",
    "mql_header",
    "mql_container",
    "mql_entropy",
    "mql_strings",
    "mql_imports",
    "mql_bytecode",
    "mql_opcodes",
    "mql_crypt",
    "mql_report",
    "mql_resource",
    "mql_pool",
    "mql_gtcheck",
    "mql_exec",
    "mql_load",
    "mql_emit",
    "mql_dyn",
    "x64lift",
    "x64sem",
]

MODULE_DOC = {
    "mql": "EX4/EX5 取证聚合层（容器/熵/字符串IOC/导入/字节码/opcode/加密→鉴定报告）",
    "mqldec": "EX4/EX5 反编译进度账本（9 阶段四态：done/conditional/not_applicable/blocked）",
    "mql_header": "EX4/EX5 头部（魔数/程序类型/build/机器代码页/描述/链接/版本号/载荷起点 0x2E8/编译时间 u32@0xA0/EX4 批次 nonce 0x78/EX4 独有 u32@0x44=553）——已在 1098 样本上核实",
    "mql_container": "EX4/EX5 容器识别与结构（头部/段表/加密标志）",
    "mql_entropy": "EX4/EX5 熵与加壳·加密的统计信号（阈值为经验值）",
    "mql_strings": "EX4/EX5 字符串提取 + IOC 八类归类（启发式）",
    "mql_imports": "EX4/EX5 导入/API 名表 + 危险 API 分级",
    "mql_bytecode": "EX4/EX5 代码段切分与指令流（宽度表为占位假设，不反编译）",
    "mql_opcodes": "opcode 名字表（**真名 0 条**，仅 op_0xNN 占位，无权威性）",
    "mql_crypt": "EX4/EX5 加密判定 + XOR/RC4 有限解密（真实方案未做）",
    "mql_report": "EX4/EX5 鉴定意见汇总（verdict/facts/iocs/risk/**limits**）",
    "mql_resource": "EX4/EX5 资源记录表（156B 定长；名字/偏移/长度/类型/序号；载荷为密文）",
    "mql_pool": "EX5 字符串池记录（A 形态 [u32 X][u32 0][type][len][UTF-16]；B 形态 varint 表）",
    "mql_gtcheck": "ground truth 验收器（用已编译源码的字面量命中率验收，不靠字节相等）",
    "mql_exec": "执行期代码页定位（(池串VA&~0xFFF)-0x1000 + 七判据逐条明细）",
    "mql_load": "运行时只读取池（只读扫描 terminal64 私有区；无权限抛错不返回空）",
    "mql_emit": "MQL 风格源码骨架（全注释占位；明确声明非反编译输出）",
    "mql_dyn": "动态调试最小面（find_mt_process/image_base/read_at/patch_byte/restore_byte）",
    "x64lift": "原生 x64 镜像语义还原骨架（函数/基本块/调用图/串归属/伪代码；capstone 可选）",
    "x64sem": "函数↔字符串语义标签（capstone 可选；复用 x64lift 反汇编）",
}
