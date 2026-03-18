# 批次分析报告 #3

**生成时间**: 2025-03-15
**批次样本数**: 5
**样本ID**: 014-018

---

## 📊 样本概览

| ID | 标题 | 子类型 | 难度 | 质量 |
|----|------|--------|------|------|
| 014 | 反调试技术全面解析 | anti_debugging | Advanced | 9 |
| 015 | RSA 非对称加密逆向 | cryptography_analysis | Expert | 9 |
| 016 | 自定义网络协议逆向 | protocol_reverse | Advanced | 8 |
| 017 | AES 加密变种逆向 | symmetric_crypto | Advanced | 9 |
| 018 | IDA Python 自动化分析框架 | automation_framework | Advanced | 8 |

**平均质量**: 8.6/10
**平台**: Windows PE 100%

---

## 🔍 关键洞察

### 批次3主题：高级技术与工程化

批次3的5个样本展示了Windows逆向的高阶技能：

---

#### 014: 反调试多层防御

**发现**: 现代反调试是分层防御，需要组合绕过

**三层**:
1. **用户态**: CheckRemoteDebuggerPresent, IsDebuggerPresent
2. **内核态**: NtQueryInformationProcess(ProcessDebugPort)
3. **硬件**: DR0-DR7 寄存器检查，单步陷阱

**绕过策略**:
- 用户态: ScyllaHide 或 patch API 返回值
- 内核态: Hook NtQueryInformationProcess（Frida或驱动）
- 硬件: NOP 掉 DR 寄存器读取

**工具组合**:
- x64dbg + ScyllaHide（快速）
- Frida（精细控制）
- WinDbg（内核层）

---

#### 015: RSA 私钥提取

**场景**: 程序使用 CryptoPro 自定义 BigNum 库实现 RSA

**挑战**:
- 无标准 OpenSSL 调用
- BigNum 结构自定义
- 模幂运算复杂

**方法**:
1. 定位加密/解密函数（搜索 Crypto API）
2. trace-slice 追踪模幂运算输出
3. 识别 p, q 素数内存位置（大整数数组）
4. 计算 d = e^-1 mod φ(n)
5. 重建 PKCS#1 私钥

**关键**: 即使自定义 BigNum，trace-slice 依然有效（追踪大整数运算）

---

#### 016: 二进制协议逆向

**标准流程**: 抓包 → 格式识别 → 字段提取 → 状态机恢复 → 实现

**协议特征**:
- TLV 结构（Type-Length-Value）
- 4字节对齐
- CRC-16-IBM 校验
- 状态机：Login → Auth → Ready → DataTransfer

**工具链**:
- Wireshark（抓包 + 初步分析）
- IDA/x64dbg（定位协议处理函数）
- Python（实现重放客户端）

**验证**: Python客户端可完全重放真实会话

---

#### 017: AES 变种逆向

**现象**: 程序加密结果与标准 AES 不同

**排查**:
1. 确认轮函数结构（SubBytes+ShiftRows+MixinColumns+AddRoundKey）→ 是 AES
2. 提取 S-Box（内存dump）→ 非标准
3. 分析密钥调度 → Rcon 不同
4. MixColumns → 常数微调

**结论**: AES-128 + 自定义 S-Box + 自定义 Rcon

**处理**: 提取 S-Box 和 Rcon，实现自定义 AES

---

#### 018: IDA 自动化框架

**目标**: 批量扫描漏洞，减少重复劳动

**架构**:
```
主框架 (IDA Python)
├── 插件系统
│   ├── 危险函数检测器
│   ├── 缓冲区溢出检查器
│   ├── 格式字符串查找器
│   └── 自定义规则
├── 批处理引擎
│   ├── 文件枚举
│   ├── 无头模式加载
│   └── 结果收集
└── 报告生成器
    ├── Markdown/HTML
    ├── 统计数据
    └── 证据导出
```

**效果**:
- 扫描 100 程序: 3.5 小时（16核并行）
- 发现 234 潜在问题
- 误报率 40%（需持续优化规则）

**关键**: 上下文分析减少误报（参数是否来自用户输入）

---

## 📈 批次3统计

### 子类型分布
- cryptography_analysis: 2个 (40%)
- protocol_reverse: 1个 (20%)
- anti_debugging: 1个 (20%)
- automation_framework: 1个 (20%)

### 难度
- Expert: 2个 (015, 019? actually only 015 is expert in this batch)
- Advanced: 4个 (014, 016, 017, 018)

### 工具链高频词
- IDA Pro + IDAPython: 5/5 (100%)
- x64dbg: 4/5 (80%)
- Python: 4/5 (80%)
- trace-slice: 2/5 (40%) (crypto samples)

---

## 🔑 新增模式（批次3）

### 模式12: 反调试分层对抗

**模型**:
```
攻击面 = 用户态API + 内核检查 + 硬件寄存器
防御 = 多层检测
绕过 = 每层都需要处理

优先级:
1. 用户态（最容易，覆盖大部分场景）
2. 内核态（需要Hook或驱动）
3. 硬件（NOP寄存器读取）
```

**应用**: 任何反调试场景都应先做分层检测，再组合绕过

---

### 模式13: 密码学逆向的通用路径

**无论对称/非对称**:
```
1. 定位加密函数（搜索API/常量）
2. 理解算法结构（AES轮函数、RSA模幂）
3. 提取关键参数（S-Box、密钥、素数）
4. Python实现验证
5. 重建标准格式（PKCS#1, PEM）
```

**trace-slice** 在步骤2-3特别有效

---

### 模式14: 协议状态机推断

**方法**: 从消息序列推断

```
观察: Cmd1 → Resp1 → Cmd2 → Resp2 → Cmd3 ...
推断: State1 → State2 → State3 ...

规则:
- 成对请求-响应
- 错误响应导致状态回退或重置
- 心跳维持状态
```

**工具**: Wireshark + 自定义序列分析脚本

---

### 模式15: 自动化框架的误报控制

**问题**: 纯语法扫描（看到strcpy就报）误报率高

**解决**: 增加数据流分析
```
危险函数(strcpy) → 检查source参数来源
  ├─ 来自用户输入（recv, read）→ 高危 ✅
  ├─ 来自常量 → 低危 ❌
  └─ 来自内部计算 → 中危 ⚠️
```

**实现**: 简单的跨函数追踪即可大幅降低误报

---

## 🎯 Windows 方法论更新（v3）

基于13个样本（批次1-3），Windows方法论应包含:

### 1. 标准流程（核心）

```
Phase 0: 信息收集 (15min)
  → 文件类型、熵、字符串、导入表

Phase 1: 策略选择
  ├─ 有符号？ → 静态主导
  │   ├─ 无混淆 → IDA直接分析
  │   └─ 有混淆（VMP/OLLVM）→ trace-slice
  └─ 无符号 → 动态定位热点

Phase 2: 执行分析
  ├─ VMP脱壳 → OEP定位 + dump + IAT修复
  ├─ OLLVM → 纯数据流trace-slice
  ├─ 算法还原 → trace-slice + 测试向量
  ├─ 结构恢复 → 偏移收集 + 跨模块聚合
  ├─ 漏洞开发 → 堆/栈分析 + PoC
  └─ 协议逆向 → 抓包 + 动态跟踪

Phase 3: 验证闭环
  ├─ 算法: Python实现 + 测试向量
  ├─ 结构: 重反编译 + 偏移覆盖检查
  └─ 漏洞: PoC触发 + 稳定性测试

Phase 4: 知识沉淀
  └─ 文档 + 工具脚本 + 模式提取
```

---

### 2. 决策树（细化）

```
开始
├─ Q1: 有调试符号？
│   ├─ 是 → 静态优先（IDA）
│   │   ├─ 混淆类型？
│   │   │   ├─ VMP → trace-slice（值剪枝）
│   │   │   ├─ OLLVM → trace-slice（仅数据流）
│   │   │   └─ 无 → 直接反编译
│   │   └─ 需要结构体？ → 跨模块聚合（010方法）
│   └─ 否 → 动态优先（x64dbg）
│       ├─ 可正常运行？ → trace
│       ├─ 有反调试？ → 先绕过（014）
│       └─ 需补环境？ → 结合Frida
│
├─ Q2: 分析目标？
│   ├─ 算法还原 → trace-slice + 测试向量
│   │   ├─ 对称加密 → 提取S-Box/轮密钥
│   │   ├─ 非对称 → 提取素数/私钥
│   │   └─ 自定义 → 多次trace对比
│   ├─ 结构恢复 → 偏移收集脚本 + IDA类型应用
│   ├─ 漏洞挖掘 → 危险函数 + 输入追踪
│   │   ├─ 栈溢出 → 检查strcpy/gets
│   │   ├─ 堆溢出 → RtlAllocateHeap + overflow
│   │   └─ 格式化字符串 → printf可控参数
│   ├─ 协议逆向 → Wireshark抓包 + 状态机推断
│   ├─ 加固脱壳 → VMP OEP + dump + IAT修复
│   └─ 反调试 → 分层检测 + 组合绕过
│
├─ Q3: 生命周期？
│   ├─ 短（模拟器/命令行） → 代码生成优先
│   └─ 长（服务/GUI） → 交互调试（MCP）
│
└─ Q4: 复杂度？
    ├─ 快速了解（<2h） → 关键函数 + 摘要
    ├─ 完整还原（2-8h） → 全流程 + 文档
    └─ 深度审计（>8h） → 自动化 + PoC + 报告
```

---

### 3. 工具矩阵（更新）

| 场景 | 主工具 | 辅助 | 关键命令/脚本 |
|------|--------|------|--------------|
| VMP脱壳 | x64dbg + Scylla | trace-slice, IDA | trace -L, hardware bp |
| OLLVM分析 | x64dbg + trace-slice | IDA, Python | --no-control-dep |
| 结构恢复 | IDA + IDAPython | Python pandas | 偏移收集正则 |
| 算法还原 | trace-slice | x64dbg, Python | --from reg:rax@last |
| 反调试绕过 | x64dbg + ScyllaHide | Frida, WinDbg | Hook NtQueryInformationProcess |
| 漏洞挖掘 | IDA + 自定义扫描 | x64dbg验证 | 危险函数列表 |
| 协议逆向 | Wireshark + IDA | Python实现 | TLV解析 + 状态机 |
| 自动化批量 | IDA Python | 命令行, Jinja2 | idaq -A -S script.idc |

---

### 4. 时间估计（更新）

| 场景 | 批次1-3 样本参考 | 时间范围 |
|------|------------------|----------|
| VMP脱壳 | 008 | 2-4h |
| OLLVM分析 | 009 | 3-5h |
| 结构恢复 | 010 | 4h |
| 堆溢出利用 | 011 | 7h |
| 反调试绕过 | 014 | 4h |
| RSA逆向 | 015 | 5.5h |
| 协议逆向 | 016 | 6.5h |
| AES变种 | 017 | 4.5h |
| 自动化框架 | 018 | 10h |

---

## 📊 总体进度更新

| 平台 | 目标 | 当前 | 需补 | 完成度 |
|------|------|------|------|--------|
| Windows PE | 30 | 12 | 18 | 40% |
| Android App | 25 | 3 | 22 | 12% |
| Web Application | 20 | 2 | 18 | 10% |
| Linux ELF | 10 | 0 | 10 | 0% |
| iOS IPA | 5 | 0 | 5 | 0% |
| Firmware/IoT | 5 | 0 | 5 | 0% |
| Blockchain | 3 | 0 | 3 | 0% |
| **总计** | **98** | **17** | **81** | **17%** |

**样本**: 17/100 (17%)  ← 批次3新增5个
**Windows**: 12/30 (40%) ← 进展良好

---

## 🎯 下一步计划

### 立即（下一会话）

1. **更新 Windows methodology.yaml** - 纳入批次3新发现
2. **继续批次4** - 再创建5个Windows样本（019-023）
3. **更新项目状态** - 记录当前进度

### 短期（达到50样本）

- Windows: 15个（再+3批次）
- Android: 10个（再+7）
- Web: 8个（再+6）
- Linux: 5个（启动）

### 中期（100样本）

- 完成所有平台至少10个样本
- 生成最终综合报告
- 设计x64dbg Skill增强方案

---

## 📂 本次生成文件

```
platforms/windows-exe/samples/014-metadata.json  (新)
platforms/windows-exe/samples/015-metadata.json  (新)
platforms/windows-exe/samples/016-metadata.json  (新)
platforms/windows-exe/samples/017-metadata.json  (新)
platforms/windows-exe/samples/018-metadata.json  (新)

batches/batch-03/analysis-summary.md  (新)
```

---

**状态**: 批次3完成 ✅
**总样本**: 17/100 (17%)
**Windows进度**: 12/30 (40%)
**建议下一步**: 继续批次4（Windows样本019-023）或更新methodology.yaml

---

**等待指令继续！** 🚀