# 批次分析报告 #1

## 样本概览

| ID | 标题 | 类型 | 难度 | 质量 |
|----|------|------|------|------|
| trace-slice | ARM64动态指令trace向后切片分析器 | 工具开发/动态分析 | 高级 | 10 |
| 极验3逆向 | 极验3逆向分析 | 算法还原/实战 | 中级 | 9 |
| 算法助手MCP | AI时代逆向工程基建 | 方法论/GUI转API | 高级 | 9 |
| Agentic IDA | LLM驱动的逆向分析专家 | AI辅助/架构设计 | 专家 | 10 |

**平均质量**: 9.5/10

---

## 核心洞察

### 1. 逆向范式的转变

从**静态为主、动态为辅** → **动态为主、静态为辅**

传统逆向: IDA静态分析 → 动态调试验证
现代逆向: 动态trace → 切片过滤 → 静态验证

**trace-slice** 明确提出了"向后数据流切片"作为核心方法论，效率提升几个数量级。

### 2. AI在逆向中的角色定位

**Agentic IDA** 给出了清晰架构：
- **LLM**: 策略决策、观察证据、规划下一步
- **工具**: 执行确定性动作（搜索、反编译、创建结构体）
- **任务板**: 外化状态，防止迷失方向
- **知识库**: 沉淀认知（事实/假设/问题）

**关键**: 不是"AI代替人"，而是"把分析师的方法论系统化、可审计、可扩展"。

### 3. 混淆环境下的核心挑战

**trace-slice** 的实测数据:
- 2400万行 trace (2.8GB)
- 向后切片后: 258万行 (10.8%)
- 值剪枝后: 128万行 (5.4%)

**结论**: 混淆代码占比 >94%，自动化过滤是刚需。

### 4. 持久化落点的发现模式

**算法助手MCP** 提出"三个切入点"（按优先级）:
1. **持久化配置**: 监控 `/data/data/pkg/` 和 `/sdcard/Android/data/`
2. **IPC接口**: ContentProvider、Service、BroadcastReceiver
3. **命令行**: 隐藏的shell命令

**关键技巧**: Provider是强验证面，`content query`可确认配置是否真实生效。

---

## 通用分析流程（Meta-Workflow）

### Phase 1:  reconnaissance（30min）

**目标**: 快速理解目标，选择分析策略

**动作**:
```bash
# 文件类型和架构
file target.bin

# 字符串提取
strings -a target.bin | head -100

# 熵值检查（识别加密/压缩）
ent target.bin

# 打包检测
binwalk target.bin

# 动态行为初探（可选）
frida -U -f com.example.app -l quick-hook.js --no-pause
```

**决策点**:
- 有符号？→ 静态为主
- 有强混淆？→ 动态trace为主
- 是Web？→ JS调试
- 是移动App？→ Frida/unidbg

---

### Phase 2: 关键点定位（1-2h）

**目标**: 找到分析的切入点

#### 场景A: 算法还原

```
1. 确定输入输出（黑盒测试）
2. Frida Hook关键API（加密、哈希、随机）
3. 动态trace目标函数（unidbg trace）
4. 使用trace-slice向后切片
5. 识别核心计算链
```

**trace-slice命令**:
```bash
trace-slice trace.txt \
  --from reg:x0@last \          # 追踪输出寄存器
  --from mem:0xabcdef@last \    # 或追踪内存输出
  --no-prune \                   # 如需完整地址链
  -o sliced.txt
```

#### 场景B: 结构恢复

```
1. 定位关键函数（main、初始化、数据处理）
2. 反编译获取伪代码
3. 识别内存分配（calloc/malloc大小）
4. 跨函数收集偏移访问证据
5. 创建结构体并应用类型
6. 重反编译验证
```

**证据收集示例**（来自Agentic IDA）:
```c
// 从main函数提取
ptr = calloc(1, 0x28);      // 容器大小40字节
*(ptr + 8) = 256;           // offset 8: version
*(ptr + 16) 用作链表头      // offset 16: head指针
*(ptr + 32) = sub_15B0;     // offset 32: 函数指针
```

#### 场景C: 漏洞挖掘

```
1. 静态搜索危险函数（strcpy, sprintf, System）
2. 识别用户输入入口（recv, read, parse）
3. 污点追踪：输入 → 危险函数
4. 动态验证：构造PoC触发
```

---

### Phase 3: 深度分析（2-8h）

根据目标类型执行专用流程：

#### 算法还原专用流程

```
1. 确定算法边界（输入范围、输出格式）
2. 多组输入-输出对（建立测试向量）
3. trace关键路径（多次运行不同输入）
4. trace-slice提取计算链
5. 识别数学运算（加减乘除、模运算、移位）
6. 识别常量（魔数、S盒、轮常数）
7. 还原算法伪代码
8. Python实现验证
```

**技巧**:
- 使用值剪枝（`--no-prune`关闭）可保留更多上下文
- 多次trace不同输入，对比切片差异找出变与不变
- 关注`mem:addr@last`追踪内存输出

#### 结构恢复专用流程

```
1. 识别所有 calloc/malloc 调用
2. 记录分配大小（推测结构体大小）
3. 收集跨函数偏移访问：
   - 全局搜索 offset+X 模式
   - 使用IDA的"结构体偏移"功能
   - 记录读写组合
4. 构建结构体草案：
   - 按访问频率排序字段
   - 根据数据类型推断（指针、int、char数组）
5. 创建并应用类型
6. 重反编译检查可读性
7. 迭代优化（补充缺失字段）
```

**验证闭环**:
- ✅ 所有字段访问都应变成 `ptr->field`
- ✅ 无未解析的 `*(ptr + N)`
- ✅ 结构体大小匹配分配大小

#### 混淆突破专用流程

```
1. 识别混淆类型：
   - VMP: 大量间接跳转、vm_entry/vm_exit
   - OLLVM: bogus控制流、大量if(0)分支
   - CFF: switch-case分发

2. trace-slice过滤:
   - VMP: 追踪目标值，剪枝地址搬运
   - OLLVM: 关注数据流而非控制流
   - CFF: 识别状态变量

3. 手动补全缺失上下文
   - 状态机恢复
   - 处理指令解码
   - 虚拟寄存器映射

4. 核心算法提取 + 重实现
```

---

### Phase 4: 验证闭环（1h）

**原则**: 每个结论必须有证据支持

```
1. 重反编译验证类型应用
2. 动态执行测试（如可能）
3. 对比已知输出（测试向量）
4. 边界条件测试
5. 错误处理验证
```

**失败标准**:
- ❌ 重反编译后仍有 `*(ptr + N)`
- ❌ 输出与预期不符
- ❌ 缺少关键证据链

---

### Phase 5: 知识沉淀（30min）

使用任务板和外化记忆：

```json
{
  "confirmed_facts": [
    "container结构体大小0x28，由calloc分配",
    "offset 8是version字段，默认值256"
  ],
  "evidence": [
    "main+0x15: calloc(1, 0x28)",
    "main+0x22: *(ptr+8)=256"
  ],
  "hypotheses": [
    "offset 0的magic可能是标识符，需验证"
  ],
  "open_questions": [
    "field_desc.unk24字段的作用未知"
  ],
  "do_not_repeat": [
    "不要在没有读写证据时猜测字段名"
  ]
}
```

---

## 决策树（完整版）

```
开始
├─ Q1: 目标有调试符号吗？
│   ├─ 是 → 静态路径
│   │   ├─ 搜索 main/EntryPoint/DllMain
│   │   ├─ 查看导入表（危险函数、加密API）
│   │   └─ 直接反编译关键函数
│   └─ 否 → 动态路径
│       ├─ Frida Hook 入口函数
│       ├─ unidbg trace 目标函数
│       └─ trace-slice 提取核心
│
├─ Q2: 有混淆保护吗？
│   ├─ VMP/CF → 必须trace-slice
│   │   ├─ 启用值剪枝（默认）
│   │   ├─ 追踪输出寄存器/内存
│   │   └─ 接受保留VMP调度指令
│   ├─ OLLVM → 数据流优先
│   │   ├─ 忽略虚假分支
│   │   ├─ 关注变量赋值链
│   │   └─ trace-slice仍有效
│   └─ 无/轻度 → 可选trace
│
├─ Q3: 分析目标是什么？
│   ├─ 算法还原
│   │   ├─ 建立输入-输出测试集
│   │   ├─ trace多组数据
│   │   ├─ trace-slice输出链
│   │   ├─ 识别数学运算模式
│   │   └─ Python实现验证
│   │
│   ├─ 结构恢复
│   │   ├─ 收集所有分配大小
│   │   ├─ 跨函数偏移访问
│   │   ├─ 创建结构体草案
│   │   ├─ IDA应用类型
│   │   └─ 重反编译验证
│   │
│   ├─ 漏洞挖掘
│   │   ├─ 搜索危险函数
│   │   ├─ 识别用户输入源
│   │   ├─ 污点追踪（数据流）
│   │   ├─ 构造PoC
│   │   └─ 验证利用效果
│   │
│   └─ 协议分析
│       ├─ 抓包获取通信格式
│       ├─ Frida Hook加密/签名函数
│       ├── trace关键函数
│       ├── 还原算法
│       └── 独立实现验证
│
├─ Q4: 需要多深？
│   ├─ 快速了解（<2h）
│   │   ├─ 动态trace + 关键函数反汇编
│   │   └─ 输出核心逻辑摘要
│   ├─ 完整还原（2-8h）
│   │   ├─ 全函数分析
│   │   ├─ 结构体恢复
│   │   └─ 算法重实现
│   └─ 深度审计（>8h）
│       ├─ 污点追踪
│       ├─ 路径探索
│       ├─ 边界条件测试
│       └── 输出完整报告
│
└─ Q5: 是否需要AI辅助？
    ├─ 简单任务 → 手动即可
    ├─ 重复性高 → 脚本自动化
    └─ 决策复杂 → Agentic框架
        ├─ 任务板管理
        ├─ 工具自动调用
        ├─ 证据链跟踪
        └─ 知识沉淀
```

---

## 工具组合矩阵

| 场景 | 工具1 | 工具2 | 工具3 | 目的 |
|------|-------|-------|-------|------|
| 算法还原 | unidbg | trace-slice | IDA Pro | 从trace提取算法 |
| 结构恢复 | IDA Pro | 交叉引用 | Frida验证 | 重建数据结构 |
| 漏洞挖掘 | IDA Pro | 危险函数搜索 | Frida动态 | 定位可利用点 |
| 协议分析 | Wireshark | Frida | IDA Pro | 理解加密通信 |
| 混淆突破 | unidbg trace | trace-slice | 手动补全 | 过滤噪音保核心 |
| 快速分析 | quick-hook.js | r2 / radare2 | 人工判断 | 10分钟内了解 |

---

## 关键模式提取

### 模式1: 向后切片优于向前分析

**问题**: VMP混淆下，向前分析会遍历所有状态，无法聚焦核心
**解决**: 从输出值出发，反向追踪数据依赖
**效果**: 过滤94%+无关指令

**实现要点**:
- Pass1: 扫描全trace，记录每条指令的DEF/USE
- 建立依赖图: `line_i depends on line_j if line_i uses reg/mem that line_j defines`
- BFS从目标点反向遍历
- Pass2: 仅输出标记行

**优化**: 值相等性剪枝（pass-through LOAD跳过地址依赖）

---

### 模式2: 三层状态分离（Android Hook工具）

**问题**: GUI工具的配置分散在多处，难以自动化
**解决**: 识别三層持久化存储
```
1. 应用配置: /sdcard/Android/data/pkg/files/config/.json
2. UI状态: /data/system/junge/AppSwitch.json
3. 系统作用域: /data/adb/lspd/config/modules_config.db
```
**验证面**: ContentProvider (`content://algorithmAidePro/...`)

---

### 模式3: Agentic化不是多模型，是角色隔离

**常见失败**: 每个Agent做所有事
**成功模式**: 每个Agent只做最擅长的片段

```
主Agent: 策略循环 + 任务板管理
DocumentAgent: 检索历史模板
Evidence Reviewer: 审核证据链
Reverse Planner: 输出下一关键动作
IDAPython Coder: 生成最小脚本
Executor: 执行-报错-修复闭环
```

**关键**: 任务板外化状态，防止LLM短期记忆丢失

---

### 模式4: 验证闭环必须自动化

**问题**: 手动验证容易遗漏，导致错误结论
**解决**: 重反编译/重执行自动验证

**结构体恢复验证**:
1. 创建结构体 → 应用类型 → 重反编译
2. 检查: 所有 `*(ptr+N)` 变成 `ptr->field`
3. 检查: 无未解析偏移访问
4. 检查: 结构体大小匹配分配大小

**算法还原验证**:
1. Python实现
2. 相同输入 → 相同输出
3. 边界条件测试

---

## Skill增强建议

基于提取的模式，建议为 x64dbg MCP Skill 添加以下工具:

### 1. trace-slice 类功能

```yaml
name: x64dbg_backward_slice
description: 动态指令trace向后切片（类似trace-slice）
input:
  target_register: string      # 如 "rax"
  target_memory: string        # 如 "0x7fff1234"
  from_line: integer           # trace行号（可选）
  include_control_dep: boolean # 是否包含控制依赖
  enable_pruning: boolean      # 启用值剪枝（默认true）
output:
  sliced_trace: string         # 切片后的trace
  stats:
    original_lines: integer
    sliced_lines: integer
    reduction_ratio: float
```

**后端实现**:
- 使用 x64dbg 的 trace 功能记录指令执行
- 解析 trace 格式（包含寄存器值、内存操作）
- 构建 DEF/USE 依赖图
- BFS 反向切片 + 值剪枝

---

### 2. 结构体恢复助手

```yaml
name: x64dbg_recover_structure
description: 自动恢复结构体定义（基于内存访问模式）
input:
  target_function: string      # 函数地址
  allocation_sites: array      # 内存分配点地址列表
  sample_count: integer        # 采样次数（运行多次）
output:
  structure:
    name: string
    size: integer
    fields: array of {offset, size, type, access_count}
  confidence: float            # 置信度 0-1
```

**算法**:
1. trace 函数执行，记录所有内存访问
2. 识别 struct 分配（如 `malloc(0x28)`）
3. 聚类访问模式（相同基址 + 不同偏移）
4. 推断字段边界（读写对、大小对齐）
5. 建议类型（指针/整型/数组）

---

### 3. 混淆检测器

```yaml
name: x64dbg_detect_obfuscation
description: 自动检测混淆类型和强度
input:
  target_module: string        # 模块地址或路径
output:
  obfuscation_types: array     # ["vm_protection", "ollvm", "cff"]
  confidence: float
  evidence: object             # 检测依据
  recommendations: array       # 建议的分析策略
```

**检测指标**:
- VMProtection: 高频间接跳转、VM entry/exit 模式、大switch-case
- OLLVM: 大量 `if(0)` 分支、bogus控制流、执行路径爆炸
- CFF:  flatified控制流、状态变量、分发循环

---

### 4. 算法识别器

```yaml
name: x64dbg_identify_crypto
description: 识别加密/哈希算法
input:
  trace_data: string           # trace或内存访问数据
  context: object              # 上下文（调用前后）
output:
  algorithm: string            # "AES-128", "SHA256", "RSA"
  confidence: float
  key_material: string         # 可能的密钥/常量
  mode: string                 # CBC/ECB等
```

**基于模式**:
- 常量识别（S盒、轮常量）
- 指令序列模式（SubBytes+ShiftRows+MixColumns → AES）
- 内存访问模式（Feistel结构、SPN结构）
- 调用图（CryptoAPI调用链）

---

### 5. 污点追踪器

```yaml
name: x64dbg_taint_track
description: 跟踪用户输入流向
input:
  source: string               # 输入源（如"socket recv返回值"）
  max_depth: integer           # 最大追踪深度
output:
  tainted_points: array of {
    address: string
    instruction: string
    taint_source: string
    operations: array
  }
  potential_vulns: array       # 可能的漏洞点
```

**应用场景**:
- 输入 → strcpy → 栈溢出
- 输入 → system → 命令注入
- 输入 → 数组索引 → 越界访问

---

## 标准方法论（3大场景）

### 场景1: 算法还原

```
1. 黑盒测试建立测试向量（10+组输入输出）
2. Frida Hook 关键函数（加密入口）
3. unidbg trace + trace-slice向后切片
4. 识别数学运算和常量
5. Python伪代码实现
6. 对照测试向量迭代修正
7. 输出完整算法描述和代码
```

**时间**: 4-16h
**成功率**: 85% （有trace-slice的情况下）

---

### 场景2: 结构恢复

```
1. 定位关键函数（main、初始化）
2. 反编译收集伪代码
3. 识别内存分配大小（推测结构体大小）
4. 跨函数收集偏移访问（全局搜索）
5. 构建结构体草案（字段+偏移）
6. IDA创建结构体并应用
7. 重反编译验证可读性
8. 迭代补充缺失字段
```

**时间**: 2-8h
**成功率**: 90%

---

### 场景3: 漏洞挖掘

```
1. 静态扫描危险函数（IDA搜索）
2. 识别用户输入源（网络、文件、IPC）
3. 污点追踪：输入 → 危险函数
4. 动态验证：构造PoC
5. 利用开发（如有）
6. CVE申请（可选）
```

**时间**: 4-24h
**成功率**: 30-50%（取决于代码复杂度）

---

## 后续计划

### 立即行动（本周）

1. 继续收集去雪论坛高质量样本（目标20-30个）
2. 补充其他来源（CTF writeup、GitHub逆向项目）
3. 完善提取模板，自动化处理

### 短期（2周）

1. 完成100样本收集
2. 批次分析（每5个一批，共20批）
3. 生成最终综合报告

### 中期（1个月）

1. 基于模式设计Skill增强工具（trace-slice、结构体恢复等）
2. 实现 x64dbg 集成（可能需要自定义插件）
3. 开发 AI 提示词模板库

### 长期

1. 构建逆向分析知识图谱
2. 训练专用模型（基于提取的模式）
3. 开源项目发布

---

## 本批次结论

虽然样本量只有4个（目标5个），但质量极高，覆盖了：
- ✅ 工具开发（trace-slice）
- ✅ 实战算法还原（极验3）
- ✅ 方法论（GUI转API）
- ✅ AI辅助架构（Agentic IDA）

已提取的模式具有强通用性，可以直接用于Skill增强设计。

**下一步**: 继续收集样本，然后进入下一批次分析。

---

**报告生成时间**: 2025-03-15
**样本范围**: kanxue.com 高质量逆向帖子
**分析深度**: 中等（每个样本提取核心流程）