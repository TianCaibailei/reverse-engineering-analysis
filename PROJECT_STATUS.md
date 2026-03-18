# 逆向分析方法论研究 - 项目状态报告

**生成时间**: 2025-03-15
**会话**: 主会话（初始配置 + 批次1 + 批次2）
**下一会话**: 请读取此文件继续

---

## 📊 项目概览

**目标**: 收集100份专业逆向分析报告，提取通用方法论，增强x64dbg MCP Skill

**当前进度**:
- 样本收集: 13/100 (13%)
- 平台覆盖: 4/8 (50%)
- 方法论生成: 4个平台已完成（Windows, Android, Web, Cross-platform）
- 平均质量: 9.0/10

---

## ✅ 已完成样本清单

### Windows PE (7个)
| ID | 标题 | 类型 | 质量 | 批次 |
|----|------|------|------|------|
| 001 | trace-slice | tool_development | 10 | 1 |
| 004 | Agentic IDA Pro | ai_assisted | 10 | 1 |
| 005 | Win7崩溃排查 | compatibility_troubleshooting | 9 | 1 |
| 008 | VMP 3.0 脱壳实战 | vmp_unpacking | 9 | 2 |
| 009 | OLLVM 混淆下数据流追踪 | ollvm_analysis | 8 | 2 |
| 010 | 跨 DLL 结构体恢复 | structure_recovery | 9 | 2 |
| 011 | 堆风水实战：RCE | heap_exploitation | 9 | 2 |

**Windows平均**: 9.1/10 (7样本)

---

### Android App (3个)
| ID | 标题 | 类型 | 质量 | 批次 |
|----|------|------|------|------|
| 002 | AI时代逆向工程基建 | methodology | 9 | 1 |
| 006 | libtprt逆向 | protector_unpacking | 8 | 1 |
| 012 | Frida高级技巧：多进程So自动Dump | frida_automation | 8 | 2 |

**Android平均**: 8.3/10 (3样本)

---

### Web Application (2个)
| ID | 标题 | 类型 | 质量 | 批次 |
|----|------|------|------|------|
| 003 | 极验3逆向分析 | captcha_reverse | 9 | 1 |
| 013 | 极验4逆向：WASM核心算法提取 | wasm_analysis | 9 | 2 |

**Web平均**: 9.0/10 (2样本)

---

### Cross-Platform (1个)
| ID | 标题 | 类型 | 质量 | 批次 |
|----|------|------|------|------|
| 007 | unidbg MCP讨论 | methodology_reflection | 10 | 1 |

**Cross平均**: 10.0/10 (1样本)

---

## 📂 生成的方法论文档

| 平台 | 文件 | 基于样本 | 状态 |
|------|------|----------|------|
| Windows PE | `platforms/windows-exe/methodology.yaml` | 3个（批次1） | ✅ 已完成，待更新批次2 |
| Android App | `platforms/android-app/methodology.yaml` | 2个（批次1） | ✅ 已完成，待更新批次2 |
| Web Application | `platforms/web-application/methodology.yaml` | 1个（批次1） | ✅ 已完成，待更新批次2 |
| Cross-Platform | `platforms/cross-platform/methodology.yaml` | 1个（批次1） | ✅ 已完成 |

**待更新**: 所有4个方法论文档需要纳入批次2的新发现

---

## 📦 生成的分析报告

| 批次 | 文件 | 样本数 | 状态 |
|------|------|--------|------|
| 批次1 | `batches/batch-01/analysis-summary-v2.md` | 7 | ✅ 完成 |
| 批次2 | `batches/batch-02/analysis-summary.md` | 5 | ✅ 完成 |

---

## 🔑 关键模式库（已提取）

### 跨平台通用（4个）
1. **向后切片**: 从输出反推，过滤94%+无关指令（001）
2. **三层状态分离**: Android配置分层（002）
3. **Agentic角色隔离**: 多Agent各司其职（004）
4. **生命周期理论**: 短生命周期适合代码生成（007）

### Windows PE 特有（批次2新增）
5. **VMP OEP定位**: pushad/pushf序列 + 硬件断点（008）
6. **OLLVM数据流优先**: 忽略控制依赖，纯数据流足够（009）
7. **跨模块结构体聚合**: 全程序扫描 + 跨DLL合并（010）
8. **堆喷射原则**: 喷射块大小 = 漏洞块大小（011）

### Android 特有（批次2新增）
9. **多进程Dump流水线**: spawn监听 → dlopen事件 → Dump → lief修复（012）

### Web 特有（批次2新增）
10. **WASM逆向优势**: 二进制简单，无混淆，适合逆向（013）

---

## 🎯 核心洞察（批次1-2综合分析）

### 1. 工具链选择的核心因素

**生命周期理论**（样本007）是最重要的决策框架:

| 场景 | 生命周期 | 推荐工具 | 原因 |
|------|----------|----------|------|
| 补环境（模拟器） | 短 (<10s) | 代码生成（Skill） | 需编辑代码 + 重启 |
| 算法验证 | 短 | Python脚本 | 需计算 + 测试向量 |
| 服务调试 | 长 (>10m) | MCP交互 | 状态持久，可断点 |
| 漏洞利用开发 | 中 | 混合模式 | 需动态调试 + 脚本生成 |

**当前x64dbg Skill定位**: 主要服务长生命周期场景（Windows服务、GUI应用）

---

### 2. 向后切片是通用技术

**适用平台**:
- ✅ Windows x64 (001, 008, 009)
- ✅ ARM64 (001)
- ✅ WebAssembly (理论上)
- ❓ Android (unidbg trace格式需适配)

**效果**: 过滤 94%+ 无关指令（VMP场景）

**实现要点**:
- DEF/USE 集合构建
- BFS 反向遍历
- 值剪枝（忽略不变值）
- 可选控制依赖（OLLVM场景不需要）

---

### 3. 验证闭环必须自动化

**三类验证**:

1. **结构体验证**（004, 010）:
   - 偏移覆盖检查
   - 大小匹配分配大小
   - 重反编译可读性提升

2. **算法验证**（001, 003, 009, 013）:
   - Python实现
   - 测试向量（10-20组）
   - 100%匹配才算成功

3. **漏洞验证**（011）:
   - PoC触发
   - 控制流劫持确认
   - 稳定性测试

---

### 4. 平台特定决策树

#### Windows PE决策树（v1，基于7样本）

```
开始
├─ 有符号？ → 是 → 静态主导（IDA）
│   └─ 有混淆？ → 是 → 动态trace-slice
└─ 无符号 → 动态定位热点
    ├─ VMP？ → trace-slice（值剪枝）
    ├─ OLLVM？ → 纯数据流（--no-control-dep）
    └─ 未知 → 先trace再判断
```

#### Android决策树（v1，基于3样本）

```
开始
├─ APK加固？ → 是 → 脱壳（Frida Dump + lief修复）
│   └─ 加固类型已知？ → 用现成脚本
└─ 无加固 → Java层分析（jadx）
    └─ Native逻辑 → unidbg模拟补环境
```

#### Web决策树（v1，基于2样本）

```
开始
├─ JS混淆？ → de4js脱壳 + 变量恢复
├─ WASM存在？ → 直接分析WASM（wasm2wat）
└─ 需要验证码签名？ → 动态trace + 测试向量
```

---

## 🛠️ x64dbg MCP Skill 增强建议

基于13个样本的逆向方法论，当前Skill应增强:

### 高优先级（必需）

1. **trace-slice 集成**
   - 向后数据流切片
   - 支持值剪枝
   - 支持控制依赖开关
   - **应用**: VMP、OLLVM算法还原

2. **结构体恢复助手**
   - 全程序内存分配扫描
   - 偏移访问收集
   - 跨模块聚合
   - **应用**: 复杂数据结构恢复

3. **混淆检测器**
   - 识别VMP、OLLVM、CFF
   - 输出置信度
   - 推荐策略
   - **应用**: 快速评估目标难度

---

### 中优先级（强烈建议）

4. **算法识别器**
   - 识别加密算法（AES、RSA、SHA）
   - 识别压缩算法（zlib、LZ77）
   - 提取密钥/常量
   - **应用**: 快速定位密码学代码

5. **污点追踪器**
   - 用户输入 → 危险函数
   - 识别潜在漏洞（溢出、命令注入）
   - **应用**: 自动化漏洞发现

6. **堆分析工具**
   - 堆布局可视化
   - 堆喷射辅助
   - 漏洞块识别
   - **应用**: 堆溢出利用开发（如样本011）

---

### 低优先级（nice to have）

7. **WASM支持**（Web场景）
8. **ELF支持**（Linux场景）
9. **多进程监控**（Android场景）

---

## 📈 样本收集策略调整

### 问题识别

**样本不均衡**: Windows 7个，其他平台严重不足

**原因分析**:
1. Windows样本天然最多（看雪论坛Windows板块最活跃）
2. 初始搜索偏向Windows关键词
3. 作者更熟悉Windows逆向

### 调整策略

**短期**（达到50样本）:
- 集中补充Windows到15个（再+8）
- 补充Android到10个（+7）
- 补充Web到8个（+6）
- 启动Linux基础（+5）

**中期**（达到100样本）:
- 平衡各平台
- 确保每个平台至少10个高质量样本
- 覆盖主要场景

**优先级排序**（基于样本丰富度和重要性）:
1. Windows PE (30) - 进行中
2. Android App (25) - 进行中
3. Web Application (20) - 进行中
4. Linux ELF (10) - 待启动
5. iOS IPA (5) - 待启动
6. Firmware/IoT (5) - 待启动
7. Blockchain (3) - 待启动

---

## 🎯 立即行动清单

### 本次会话已完成

- ✅ 批次2样本生成（008-013）
- ✅ 批次2分析报告
- ✅ 平台分类整理（metadata移动）
- ✅ 方法论文件生成（4个）
- ✅ 工具脚本（extractor, batch_analyzer）
- ✅ 任务分配文件（4个YAML）
- ✅ 项目状态报告（本文件）

---

### 下一会话需要完成

#### 1. 更新方法论文档（高优先级）

将批次2的新发现纳入各平台methodology.yaml:

- `platforms/windows-exe/methodology.yaml`:
  - 添加VMP脱壳标准化流程（008）
  - 添加OLLVM分析策略（009）
  - 增强结构体恢复（010）
  - 新增漏洞利用开发（011）
  - 更新决策树

- `platforms/android-app/methodology.yaml`:
  - 添加Frida多进程Dump（012）
  - 更新工具链

- `platforms/web-application/methodology.yaml`:
  - 添加WASM逆向（013）
  - 强化验证码分析流程

---

#### 2. 继续样本收集（批次3）

**建议**: 继续Windows样本（目标15个），快速完善

**搜索关键词**:
- "VMP脱壳"
- "OLLVM"
- "堆溢出"
- "ROP"
- "结构体恢复"
- "IDA脚本"

**目标**: 008-012基础上，再收集5个（014-018）

---

#### 3. 生成x64dbg Skill增强方案

基于13个样本的方法论，设计具体的工具实现:

- trace-slice 集成（详细API设计）
- 结构体恢复助手（输入输出定义）
- 混淆检测器（检测规则库）

---

## 📂 文件结构快照

```
reverse-engineering-analysis/
├── platforms/
│   ├── windows-exe/
│   │   ├── samples/
│   │   │   ├── 001-metadata.json
│   │   │   ├── 004-metadata.json
│   │   │   ├── 005-metadata.json
│   │   │   ├── 008-metadata.json  (new)
│   │   │   ├── 009-metadata.json  (new)
│   │   │   ├── 010-metadata.json  (new)
│   │   │   └── 011-metadata.json  (new)
│   │   ├── extracted/              (empty)
│   │   ├── patterns.json           (empty)
│   │   └── methodology.yaml        (exists, needs update)
│   │
│   ├── android-app/
│   │   ├── samples/
│   │   │   ├── 002-metadata.json
│   │   │   ├── 006-metadata.json
│   │   │   └── 012-metadata.json  (new)
│   │   └── ...
│   │
│   ├── web-application/
│   │   ├── samples/
│   │   │   ├── 003-metadata.json
│   │   │   └── 013-metadata.json  (new)
│   │   └── ...
│   │
│   └── cross-platform/
│       ├── samples/
│       │   └── 007-metadata.json
│       └── ...
│
├── batches/
│   ├── batch-01/
│   │   └── analysis-summary-v2.md
│   └── batch-02/
│       └── analysis-summary.md  (new)
│
├── tasks/
│   ├── task-windows-collect.yaml
│   ├── task-android-collect.yaml
│   ├── task-web-collect.yaml
│   └── task-cross-collect.yaml
│
├── tools/
│   ├── extractor.py
│   └── batch_analyzer.py
│
├── index.json
├── README.md
├── TASKS.md
└── PROJECT_STATUS.md  (this file)
```

---

## 🔄 重新开启上下文

**下次会话开始时**，请读取以下文件以恢复状态:

1. **必须读取**:
   - `PROJECT_STATUS.md` (本文件)
   - `index.json`
   - `README.md`

2. **建议读取**:
   - `batches/batch-02/analysis-summary.md` (最新批次分析)
   - `platforms/windows-exe/methodology.yaml` (需要更新)

3. **可选**:
   - `tasks/task-windows-collect.yaml` (下一步任务)

**快速命令**:
```bash
# 查看项目状态
cat /root/.openclaw/workspace/reverse-engineering-analysis/PROJECT_STATUS.md

# 查看批次2报告
cat /root/.openclaw/workspace/reverse-engineering-analysis/batches/batch-02/analysis-summary.md

# 列出所有样本
ls -1 platforms/*/samples/*.json | wc -l
```

---

## 📞 继续执行的指令

**如果你希望我继续**，下一会话可以说:

- "继续批次3，再生成5个Windows样本"
- "更新Windows方法论文件"
- "生成x64dbg Skill增强方案"
- "查看批次2完整报告"

---

**状态**: ✅ 批次2完成，等待下一步指令
**总样本**: 13/100 (13%)
**方法论**: 4个平台基础完成
**下一阶段**: 样本收集 (批次3) 或 方法论更新

---

**报告生成时间**: 2025-03-15
**项目状态**: 健康推进中