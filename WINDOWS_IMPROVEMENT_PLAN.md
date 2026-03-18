# Windows 逆向分析能力改进计划

## 核心思维链提炼

基于30个高质量Windows PE样本分析（平均质量9.0/10），逆向工程方法论的核心思维链如下：

### 1. 向后数据流切片优先原则
- **核心洞察**：VMP脱壳、OLLVM分析、算法还原三大场景都依赖向后切片
- **思维模式**：从结果（关键寄存器/内存值）反向追踪，过滤无关指令
- **关键命令**：`trace -L` 生成完整trace，`hardware bp` 捕获精确点
- **工具需求**：trace-slice（Phase 1最高优先级）

### 2. 生命周期理论应用
- **短生命周期对象**：栈变量、临时值 - 精确切片窗口小
- **长生命周期对象**：全局变量、堆对象、结构体 - 跨函数追踪必要
- **决策点**：是否需要跨模块恢复结构体？（sample 010, 025需要）

### 3. Agentic角色隔离
- **IDA角色**：静态分析、类型恢复、伪代码
- **x64dbg角色**：动态调试、trace生成、内存状态
- **Python角色**：数据聚合、pattern匹配、自动化脚本
- **协同工作流**：IDA定位函数 → x64dbg trace → Python slice → 反馈IDA

### 4. 验证闭环自动化
- **每次关键发现** → 形成可验证假设 → 设计trace验证 → 更新决策树
- **示例**：识别加密算法后 → 构造已知输入 → 验证输出匹配 → 确认算法和key

### 5. 平台特定思维模式

#### VMP脱壳（样本008）
```
OEP定位 → Import Recovery → IAT修复 → Dump → 重构
关键：trace-slice 从OEP向后切片找到原始入口点
```

#### OLLVM分析（样本009）
```
识别bogus control flow → 过滤假块 → 数据流优先分析
关键：--no-control-dep 选项或手动切片
```

#### 堆溢出利用（样本025）
```
!heap -p -a 定位块 → 分析元数据 → House of Force条件 → 计算伪造大小
关键：堆布局可视化 + 堆喷射验证
```

#### ROP链构造（样本024）
```
!mona findmsp → gadget搜索 → chain拼接 → 跳板选择
关键：gadget-finder + 约束分析
```

#### 反调试绕过（样本014, 034）
```
ScyllaHide + patch → 断点检测 → 调试器痕迹清理 → DRx NOP
关键：组合式绕过（multiple techniques layered）
```

## 工具矩阵（现状 vs 目标）

| 场景 | 当前手动流程 | 目标自动化工具 | 节省时间 |
|------|-------------|---------------|---------|
| VMP脱壳 | 手动trace + Scylla | trace-slice + auto-IAT | 2-4h → 30min |
| OLLVM分析 | 肉眼过滤假块 | obfuscation-detector + slicer | 3-5h → 1h |
| 算法还原 | 逐条跟踪数学运算 | crypto-identifier + trace-slice | 2-6h → 20min |
| 结构恢复 | 手动偏移记录 | structure-recovery | 3-5h → 45min |
| 堆溢出 | WinDbg + 纸笔计算 | heap-analyzer | 8-12h → 2h |
| ROP利用 | Mona手动搜索 | gadget-finder | 4-6h → 1h |
| 反调试 | 多次试错 | anti-debug-bypass | 3-5h → 40min |
| CVE分析 | 补丁对比 | cve-matcher | 8-12h → 3h |

**总体预期**：平均每个样本分析时间从 **6.5小时** 降至 **1.8小时**，效率提升 **72%**

## 实施阶段

### Phase 1: 高优先级工具实现（2-3周）

#### 1. trace-slice（Week 1）
- **技术方案**：基于x64dbg trace日志，构建数据流图，向后切片
- **核心算法**：Worklist算法 + 寄存器/内存依赖分析
- **接口**：
  ```typescript
  traceSlice(trace: string, target: {register?: string, memory?: string, line?: number}, options?: {includeControlDep?: boolean, enablePruning?: boolean}): SliceResult
  ```
- **里程碑**：
  - Day 1-2: 解析trace格式，构建基本块
  - Day 3-4: 实现数据流分析（use-def chain）
  - Day 5: 切片算法 + 输出格式化
  - Weekend: 测试3个真实trace（VMP, OLLVM, 算法）

#### 2. obfuscation-detector（Week 1-2）
- **检测维度**：
  - 间接跳转密度（vm_protection）
  - 虚假块比例（OLLVM）
  - Switch密度（CFF）
  - 字符串熵值（string_encryption）
  - 反调试API调用频率
- **输出**：类型列表 + 置信度 + 建议
- **集成**：可独立运行或作为trace-slice前置

#### 3. structure-recovery（Week 2）
- **数据源**：多次函数调用的内存访问trace
- **聚类算法**：相同偏移的访问合并为同一字段
- **类型推断**：访问大小 → 数据类型（byte/word/dword/qword）
- **命名建议**：基于访问模式（read/write）和上下文
- **输出**：结构体定义（C样式）

#### 4. crypto-identifier（Week 2-3）
- **特征库**：AES, DES, RSA, SHA系列, MD5, RC4等
- **匹配方式**：常量值（S-box, round constants）、运算模式（GF multiply）、数据变换（permutation）
- **辅助输入**：已知明文-密文对（提高准确率）
- **输出**：算法名称 + 参数（key size, mode） + 位置

#### 5. taint-tracker（Week 3）
- **污点源**：文件读取、网络接收、用户输入
- **传播分析**：寄存器 → 内存 → 寄存器
- **危险函数库**：memcpy, strcpy, sprintf, system, exec
- **报告**：污染点列表 + 关键路径 + 潜在漏洞类型

### Phase 2: 中优先级工具（3-4周）
- heap-analyzer: 堆块可视化 + 元数据分析
- gadget-finder: ROP gadget搜索 + chain生成
- protocol-reverse: TLV/二进制协议自动解析
- cve-matcher: 补丁差异对比 + CVE匹配
- anti-debug-bypass: 组合式反调试绕过

### Phase 3: 集成与发布（1周）
- CLI统一入口（commander）
- x64dbg插件集成（HTTP server）
- 文档 + 示例 + 教程
- npm/nuget包发布

## 技术架构设计

```
┌─────────────────────────────────────────────┐
│           x64dbg + MCP Server               │
│  (提供 trace, memory, register access)     │
└──────────────┬──────────────────────────────┘
               │ HTTP JSON-RPC
               ▼
┌─────────────────────────────────────────────┐
│           x64dbg-skill-cli                  │
│  ┌─────────────────────────────────────┐   │
│  │ trace-slice (trace → slice)         │   │
│  │ obfuscation-detector (detect types) │   │
│  │ structure-recovery (struct infer)   │   │
│  │ crypto-identifier (algo detect)     │   │
│  │ taint-tracker (taint propagation)   │   │
│  │ [Phase2 tools...]                   │   │
│  └─────────────────────────────────────┘   │
└─────────────────────────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────────┐
│           Python辅助脚本库                  │
│  (IDA IDAPython, pwntools, pycrypto)      │
└─────────────────────────────────────────────┘
```

## 立即行动项（Next 48 Hours）

1. **搭建项目骨架**
   - 创建 `x64dbg-skill/` 项目目录
   - 初始化 npm/TypeScript 配置
   - 设计 package.json + tsconfig.json

2. **实现 trace-slice MVP**
   - 解析x64dbg trace格式（line-seq, addr, disasm, regs, mem）
   - 构建use-def链（简化版：只处理通用寄存器+关键内存）
   - 向后遍历直到收敛或达到边界
   - 输出过滤后的trace

3. **测试验证**
   - 从batches/中选取3个代表性trace文件
   - 验证切片结果是否符合预期（已知VMP/OLLVM模式）
   - 性能指标：<5s处理1万行trace

4. **文档化**
   - 编写README（快速开始）
   - API文档（TypeDoc注释）
   - 示例：VMP脱壳、OLLVM分析完整流程

## 风险与缓解

| 风险 | 影响 | 缓解措施 |
|------|------|---------|
| trace格式变化 | 工具失效 | 使用健壮解析器 + 格式检测 |
| 大数据性能 | 处理慢 | 增量处理 + 进度显示 |
| 准确性不足 | 误报/漏报 | 可调参数 + 置信度输出 |
| x64dbg集成复杂 | 部署困难 | 提供独立CLI + Docker镜像 |

## 成功标准（Phase 1完成时）

- [ ] trace-slice 处理1万行trace < 3秒
- [ ] obfuscation-detector 准确率 > 85%（测试集）
- [ ] structure-recovery 恢复率 > 70%（已知结构体验证）
- [ ] crypto-identifier 识别主流算法 > 90%
- [ ] taint-tracker 污染点定位准确率 > 80%
- [ ] 完整文档 + 5个示例场景
- [ ] npm包发布（x64dbg-skill-cli）

---

**开始执行**: 立即创建项目骨架，优先实现 trace-slice MVP。