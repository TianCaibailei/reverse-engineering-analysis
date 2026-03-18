# Windows PE 逆向分析完整方法论

**生成时间**: 2026-03-17 12:55:17

**样本数量**: 30个高质量分析报告

**平均质量**: 9.0/10

---

## 关键洞察汇总


---

## 完整决策树

（详见原始 methodology.yaml）

---

## 工具矩阵（最终版）

| 场景 | 主工具 | 辅助 | 关键命令 |
|------|--------|------|----------|
| VMP脱壳 | x64dbg + Scylla | trace-slice, IDA | trace -L, hardware bp |
| OLLVM分析 | x64dbg + trace-slice | Python | --no-control-dep |
| 算法还原 | trace-slice | IDA, Python | --from reg:rax@last |
| 结构恢复 | IDA + IDAPython | Python pandas | 偏移收集正则 |
| 堆溢出 | WinDbg + !heap | x64dbg | !heap -p -a |
| ROP利用 | Mona.py | pwntools | !mona findmsp |
| 反调试 | ScyllaHide + patch | Frida, WinDbg | DRx NOP |
| 内核驱动 | WinDbg + OSR | IDA | !devobj |
| 协议逆向 | Wireshark + IDA | Python | TLV 解析 |

---

## 时间估计参考

| 场景 | 时间范围 | 样本参考 |
|------|----------|----------|
| VMP脱壳 | 2-4h | 008 |
| OLLVM分析 | 3-5h | 009 |
| CFF混淆 | 7-10h | 026 |
| 算法还原 | 2-6h | 015, 017 |
| 结构恢复 | 3-5h | 010 |
| 栈溢出利用 | 4-6h | 024 |
| 堆溢出利用 | 8-12h | 025 |
| UAF利用 | 6-10h | 030 |
| 反调试绕过 | 3-5h | 014, 034 |
| CVE分析 | 8-12h | 035 |

---

## 结论

基于30个高质量样本，Windows PE逆向已形成完整方法论。
x64dbg Skill应优先实现以下工具：

1. **trace-slice** - 向后数据流切片（VMP/OLLVM核心）
2. **structure-recovery** - 跨模块结构体恢复
3. **obfuscation-detector** - 混淆类型自动识别
4. **crypto-identifier** - 加密算法识别
5. **taint-tracker** - 污点追踪（输入到危险函数）

完整增强方案见 `x64dbg-skill-enhancement-plan.yaml`
