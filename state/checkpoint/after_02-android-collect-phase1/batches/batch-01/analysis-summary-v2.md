# 批次分析报告 #1（v2）

## 样本概览（7个）

| ID | 标题 | 类型 | 难度 | 质量 |
|----|------|------|------|------|
| 001 | trace-slice | 工具开发/动态分析 | 高级 | 10 |
| 002 | 极验3逆向 | 算法还原/实战 | 中级 | 9 |
| 003 | 算法助手MCP | 方法论/GUI转API | 高级 | 9 |
| 004 | Agentic IDA | LLM驱动/架构设计 | 专家 | 10 |
| 005 | libtprt逆向 | Android加固/脱壳 | 中级 | 8 |
| 006 | unidbg MCP讨论 | 方法论反思 | 高级 | 10 |
| 007 | Win7崩溃排查 | 系统逆向/兼容性 | 高级 | 9 |

**平均质量**: 9.3/10

---

## 核心洞察（更新）

### 1. 逆向范式的三重转变

**传统** → **现代** → **AI增强**

```
传统: IDA静态 → 手动trace → 验证
现代: 动态trace → 自动切片 → 静态验证
AI增强: LLM策略 → 工具自动调用 → 知识沉淀
```

**trace-slice** 代表现代范式：用自动化（向后切片）替代人工过滤
**Agentic IDA** 代表AI增强：LLM做决策，工具执行，任务板管理

---

### 2. 场景决定工具链

不同目标需要不同工具组合：

| 场景 | 核心工具 | 辅助工具 | 关键步骤 |
|------|---------|---------|---------|
| 算法还原 | unidbg + trace-slice | Frida, IDA | 向后切片提取计算链 |
| 结构恢复 | IDA Pro | 交叉引用, 动态验证 | 跨函数收集偏移证据 |
| 加固脱壳 | Frida + Dump | 加固识别, 解密定位 | 内存转储 + 独立实现 |
| 系统分析 | 调试器 + 文档 | 逆向工程 | 理解加载器/内核行为 |
| 漏洞挖掘 | IDA + 搜索 | Frida验证, PoC | 危险函数 + 污点追踪 |

**没有银弹**，必须根据目标选择。

---

### 3. 数据依赖 vs 控制依赖

**trace-slice** 的关键区分：
- **数据依赖**（默认）: 追踪值传递（核心算法）
- **控制依赖**（可选）: 追踪分支影响（理解执行路径）

**实践建议**:
- 算法还原 → 仅数据依赖（噪音少）
- 漏洞挖掘 → 可能需要控制依赖（路径敏感）
- 混淆分析 → 数据依赖为主，控制依赖为辅

---

### 4. 生命周期理论（来自样本6）

**短生命周期** vs **长生命周期**

```
短生命周期（模拟器/单次执行）:
  补环境 → 运行 → 崩溃 → 改代码 → 重启
  适合: 代码生成（一次写，反复用）
  例子: unidbg, qemu-user

长生命周期（守护进程/服务）:
  附加 → 断点 → 触发 → 查看 → 修改 → 继续
  适合: 交互式调试（MCP）
  例子: 服务、系统进程
```

**对x64dbg的影响**:
- 普通Windows程序 → 长生命周期 → MCP适合
- 短命令行工具 → 可能需要快速重启 → Skill辅助

---

### 5. 知识沉淀的价值

**Agentic IDA** 的核心创新：**外化记忆**

```json
{
  "confirmed_facts": "已验证的事实",
  "evidence": "证据来源（工具调用）",
  "hypotheses": "待验证假设",
  "open_questions": "未解答问题",
  "do_not_repeat": "避免重复踩坑"
}
```

**为什么重要**?
- 逆向任务可能持续数天/周
- LLM上下文有限，需要外化状态
- 可审计、可复查、可迭代

**Skill增强建议**: 在x64dbg Skill中添加"任务板"和"知识库"工具

---

## 通用分析流程（Meta-Workflow v2）

### Phase 0: 场景分类（15min）

首先判断分析类型：

```
├─ 算法还原？（需要提取数学运算、密钥派生）
├─ 结构恢复？（需要重建数据结构）
├─ 加固脱壳？（需要解密、Dump）
├─ 漏洞挖掘？（需要找可利用点）
├─ 协议分析？（需要理解通信格式）
├─ 兼容性问题？（需要系统/加载器知识）
└─ 其他？
```

**决策影响**:
- 工具链选择
- 时间预估
- 深度要求

---

### Phase 1: 快速 reconnaissance（30min）

**目标**: 10分钟内了解目标特征

**动作**:
```bash
# 1. 文件基础信息
file target.exe
strings -a target.exe | head -50

# 2. 打包/保护检测
binwalk target.exe
ent target.exe  # 熵值

# 3. 导入表/导出表（快速静态）
IDA → Imports 标签
# 或使用 python-peframe

# 4. 动态行为初探（可选）
# 如果是短生命周期，直接跑一次观察
./target.exe 2>&1 | head -20
```

**输出**: 特征清单
- 架构: x86/x64/ARM
- 符号: 有/无
- 保护: 无/UPX/VMP/自定义
- 依赖: 哪些DLL/库
- 行为: 网络/文件/注册表

---

### Phase 2: 策略选择（15min）

基于 Phase 0 + Phase 1 选择主策略：

#### 策略A: 静态主导（有符号，轻度混淆）

```
1. IDA反编译关键函数
2. 搜索字符串/导入函数
3. 交叉引用定位算法入口
4. 手动数据流追踪
5. 结构体恢复（如需要）
```

**时间**: 2-8h
**适合**: 商业软件、开源项目、轻度保护

---

#### 策略B: 动态主导（无符号，重度混淆）

```
1. Frida/unidbg 动态trace
2. 使用trace-slice向后切片
3. 识别核心计算链
4. 静态验证关键点
5. 重实现验证
```

**时间**: 4-16h
**适合**: VMP、OLLVM、强混淆

---

#### 策略C: 加固脱壳（移动端）

```
1. 识别加固类型（文件名、字符串）
2. Frida Dump内存（libil2cpp.so, classes.dex）
3. 定位解密函数
4. 动态trace或静态分析
5. 实现独立解密工具
6. 批量处理
```

**时间**: 4-12h
**适合**: 腾讯、网易、360等加固

---

#### 策略D: 系统兼容性（Windows加载问题）

```
1. 复现问题（特定OS版本）
2. 调试器附加，获取崩溃堆栈
3. 识别关键模块/变量
4. 硬件断点监控状态变化
5. 理解系统加载机制
6. 实验验证假设（修改PE、注册表等）
7. 开发自动化修复工具
```

**时间**: 2-8h
**适合**: 加载器、驱动、系统调用问题

---

### Phase 3: 深度执行（场景相关）

#### 算法还原详细流程

```
1. 建立测试向量（10+组输入输出）
   - 黑盒测试，记录输入→输出
   - 边界条件、特殊值

2. 动态trace关键函数
   - unidbg trace --function target_func
   - 多次运行不同输入

3. trace-slice提取
   # 追踪输出寄存器
   trace-slice trace.txt --from reg:x0@last -o sliced.txt
   # 或追踪输出内存地址
   trace-slice trace.txt --from mem:0x7fff1234@last -o sliced.txt

4. 识别数学模式
   - 加减乘除、模运算
   - 移位（<<, >>, rol, ror）
   - 查表（S-box, P-box）
   - 常量（魔数、轮常数）

5. Python伪代码
   - 忽略细节，先还原逻辑
   - 用大整数（Python int自动大数）
   - 对照测试向量

6. 迭代修正
   - 失败→检查trace遗漏
   - 边界条件处理
   - 精度问题（浮点、定点）

7. 输出完整实现
   - C/Python/JavaScript
   - 包含测试向量验证
```

**关键技巧**:
- 多次trace对比，识别变与不变
- 关注内存写入（结果存储）
- 忽略VM调度指令（trace-slice已过滤）

---

#### 结构恢复详细流程

```
1. 定位关键函数
   - 搜索: main, init, create, new
   - 查看调用图（IDA xref）

2. 反编译收集证据
   - 记录所有 calloc/malloc 大小
   - 识别结构体指针传递
   - 收集偏移访问模式

3. 跨函数证据聚合
   # 全局搜索 *(ptr + N) 模式
   # IDA: Search → Text → "*(_QWORD *)("
   # 或使用脚本提取所有偏移

4. 构建结构体草案
   struct_name   size   evidence
   container     0x28   calloc(1,0x28), *(ptr+8), *(ptr+16)...
   node          0x38   calloc(1,0x38), *(v6+32)...

   字段排序按访问频率:
   offset  type    access_count   inferred_name
   +0x00   uint64  15             magic
   +0x08   uint32  8              version
   +0x10   ptr*    12             head
   ...

5. IDA创建并应用
   # 手动或通过IDAPython
   idc.AddStruc(-1, "container", False)
   idc.AddStrucMember(id, "magic", 0, FF_QWORD, -1, 8)
   ...

6. 重反编译验证
   - 所有 *(ptr+N) 变成 ptr->field
   - 无未解析偏移
   - 可读性显著提升

7. 迭代优化
   - 补充缺失字段（通过交叉引用）
   - 修正类型（指针vs整数）
   - 命名优化（语义化）
```

**验证闭环**:
```python
def validate_structure(struct, evidence):
    # 检查所有偏移访问是否都被覆盖
    for access in evidence.offsets:
        if not struct.has_field(access.offset):
            return False, f"Missing offset {access.offset}"
    
    # 检查大小匹配
    if struct.size != evidence.allocation_size:
        return False, f"Size mismatch: {struct.size} vs {evidence.allocation_size}"
    
    return True, "OK"
```

---

#### 加固脱壳详细流程

```
1. 加固识别
   # Android示例
   libtprt.so      → 腾讯
   libnessus.so    → 网易
   libjiagu.so     → 360
   libshell.so     → 腾讯/爱加密

2. 选择Dump方法
   - Frida: 脚本读取内存
   - 调试器: 直接转储
   - 自定义Dump

3. 定位解密函数
   # 方法1: 字符串搜索
   IDA: Search → String → "global-metadata.dat"
   # 交叉引用找到解密调用

   # 方法2: 动态监控
   Frida hook open/read，查看解密后的内存

4. trace解密过程
   # 如果解密逻辑复杂
   unidbg trace -f decrypt_func -o trace.txt
   trace-slice trace.txt --from reg:x0@last -o key_slice.txt

5. 提取算法
   - 静态分析函数
   - 或从trace提取关键运算
   - 识别AES/自定义

6. 独立实现
   - Python/C++/Java
   - 使用测试向量验证
   - 边界条件处理

7. 批量处理
   # 编写批量脚本
   for apk in *.apk; do
       python decrypt.py $apk decrypted/
   done
```

**案例**: libtprt解密global-metadata.dat
- 固定偏移解密
- 多层嵌套（可能）
- Dump libil2cpp.so + 元数据

---

### Phase 4: 验证闭环

**原则**: 每个结论必须有可重复的证据

```
1. 重编译验证（结构体）
   - 应用类型 → 重反编译
   - 检查可读性提升

2. 动态执行验证（算法）
   - Python实现 → 相同输入 → 相同输出
   - 边界测试、异常输入

3. PoC验证（漏洞）
   - 构造PoC → 触发
   - 验证控制流/数据流

4. 跨环境验证（兼容性）
   - 多版本OS
   - 多配置
```

**失败标准**:
- ❌ 无法复现
- ❌ 输出不一致
- ❌ 缺少关键证据

---

### Phase 5: 知识沉淀

**必须记录**:

```markdown
## 分析报告模板

### 目标
简述分析什么

### 工具链
- IDA Pro 7.6
- Frida 15.1
- unidbg + trace-slice

### 关键发现
1. **发现1**: 描述 + 证据位置
2. **发现2**: ...

### 证据链
- [x] 反编译 main@0x401000 看到...
- [x] trace 函数 XYZ 确认...
- [x] 测试向量验证算法正确性

### 未解决问题
- 某个偏移的作用未知
- 某个常量的来源

### 时间统计
- reconnaissance: 30min
- deep analysis: 4h
- verification: 1h
- total: 5.5h

### 可复用模式
- 向后切片用于算法提取
- 跨函数偏移收集方法
- ...
```

**存储位置**:
- 本地: Markdown文件
- 团队: Wiki/Confluence
- 知识库: 可搜索数据库

---

## 决策树（v2）

```
开始
├─ Q1: 目标类型？
│   ├─ 算法还原 → 策略A
│   ├─ 结构恢复 → 策略B
│   ├─ 加固脱壳 → 策略C
│   ├─ 系统兼容 → 策略D
│   └─ 漏洞挖掘 → 策略E
│
├─ Q2: 有符号吗？
│   ├─ 是 → 静态优先
│   │   ├─ 混淆轻 → 直接IDA
│   │   └─ 混淆重 → 动态trace辅助
│   └─ 否 → 动态优先
│       ├─ 可trace → unidbg + trace-slice
│       └─ 难trace → Frida采样
│
├─ Q3: 混淆类型？
│   ├─ VMP → trace-slice（值剪枝）
│   ├─ OLLVM → 数据流优先，忽略虚假分支
│   ├─ CFF → 识别状态机
│   └─ 未知 → 先trace再判断
│
├─ Q4: 生命周期？
│   ├─ 短（<10s） → 代码生成（Skill）
│   │   └─ 补环境是主要成本
│   └─ 长（>10m） → 交互调试（MCP）
│       └─ 适合断点、单步
│
└─ Q5: 深度需求？
    ├─ 快速了解（<2h）
    │   └─ 关键函数反汇编 + 摘要
    ├─ 完整还原（2-8h）
    │   └─ 全流程 + 结构体/算法恢复
    └─ 深度审计（>8h）
        └─ 污点追踪 + 路径探索 + PoC
```

---

## 工具组合矩阵（扩展）

| 场景 | 工具1 | 工具2 | 工具3 | 工具4 | 目的 |
|------|-------|-------|-------|-------|------|
| 算法还原 | unidbg | trace-slice | IDA | Python | 从trace提取算法 |
| 结构恢复 | IDA | 交叉引用 | Frida验证 | 重编译 | 重建数据结构 |
| 加固脱壳 | Frida | Dump工具 | IDA | 独立实现 | 解密并批量处理 |
| 系统兼容 | x64dbg | 文档 | 实验工具 | 修复工具 | 理解加载器行为 |
| 漏洞挖掘 | IDA | 危险搜索 | Frida | PoC | 定位可利用点 |
| 快速分析 | r2 | quick-hook | 人工 | - | 10分钟了解 |
| AI辅助 | Claude Code | Skill | 脚本生成 | - | 代码生成而非操作 |

---

## 关键模式（7个样本）

### 模式1: 向后切片优于向前分析

**来源**: trace-slice
**问题**: VMP混淆下，向前分析会遍历所有状态，无法聚焦
**解决**: 从输出值出发，反向追踪数据依赖
**效果**: 过滤94%+无关指令
**实现**: DEF/USE记录 + BFS反向遍历 + 值剪枝

---

### 模式2: 三层状态分离（Android Hook）

**来源**: 算法助手MCP
**问题**: GUI工具的配置分散，难以自动化
**解决**: 识别三层存储
```
1. 应用配置: /sdcard/Android/data/pkg/files/config/.json
2. UI状态: /data/system/junge/AppSwitch.json
3. 系统作用域: /data/adb/lspd/config/modules_config.db
```
**验证面**: ContentProvider
**应用**: 任何Android Hook工具自动化

---

### 模式3: Agentic化是角色隔离，不是多模型

**来源**: Agentic IDA
**问题**: 多Agent系统失败原因：每个Agent做所有事
**解决**: 每个Agent只做最擅长、最可验证的片段
```
主Agent: 策略循环 + 任务板
DocumentAgent: 检索历史
Evidence Reviewer: 审核证据链
Reverse Planner: 输出下一关键动作
IDAPython Coder: 生成最小脚本
Executor: 执行-修复闭环
```
**关键**: 任务板外化状态，防止LLM短期记忆丢失

---

### 模式4: 验证闭环必须自动化

**来源**: Agentic IDA
**问题**: 手动验证易遗漏，导致错误结论
**解决**: 重反编译/重执行自动验证

**结构体验证**:
- ✅ 所有 *(ptr+N) → ptr->field
- ✅ 无未解析偏移
- ✅ 大小匹配分配大小

**算法验证**:
- ✅ Python实现
- ✅ 相同输入 → 相同输出
- ✅ 边界条件

---

### 模式5: 短生命周期适合代码生成

**来源**: unidbg MCP讨论
**问题**: unidbg场景MCP效果差
**原因**:
- 补环境需要编辑代码（MCP做不到）
- 每次重启状态丢失
- 需要算法验证（MCP只能读，不能算）

**解决**: Skill机制（代码生成）
- 一次生成，反复使用
- 代码即文档
- 声明式配置

**应用**: 模拟器、POC、短命令工具

---

### 模式6: 硬件断点是强大武器

**来源**: Win7崩溃排查
**问题**: 监控全局变量写入，找出初始化点
**工具**: x64dbg硬件断点（写访问）
```
bp = SetHardwareBreakpoint(addr, 4, "access")
```
**场景**:
- 全局变量初始化追踪
- 关键状态变化
- 内存泄漏追踪

---

### 模式7: 导入表顺序影响加载

**来源**: Win7崩溃排查
**发现**: Windows 7加载器缺陷
- 导入表顺序 → DLL加载顺序 → DllMain执行顺序
- 如果系统DLL在用户DLL之后，可能DllMain被遗漏
- 导致全局变量未初始化，崩溃

**解决方案**: 重排导入表（系统DLL在前）
**工具**: reorder_imports（C++实现）
**适用**: 系统级兼容性问题、加载顺序敏感

---

## 场景化标准流程

### 场景1: 算法还原（5.5h基准）

```
Phase 0: 分类 (15min)
  - 确认是算法还原（有输入输出）
  - 估计复杂度（简单密码/自定义算法）

Phase 1: reconnaissance (30min)
  - 黑盒测试，建立测试向量（10组）
  - 识别加密API调用（Frida hook）
  - 确定目标函数

Phase 2: 策略选择 (15min)
  - 无符号 + 中度混淆 → 动态trace
  - 使用unidbg trace函数

Phase 3: 执行 (4h)
  - trace 3-5次（不同输入）
  - trace-slice提取核心链（--from reg:x0@last）
  - 识别数学运算（加减乘除、移位、模）
  - 识别常量（S盒、轮常数）
  - Python伪代码实现
  - 对照测试向量迭代（2-3轮）

Phase 4: 验证 (1h)
  - 完整测试向量（20组）
  - 边界条件
  - 性能测试（如需要）

Phase 5: 沉淀 (30min)
  - 生成完整Python实现
  - 文档（算法描述、使用示例）
  - 提交到知识库

Total: ~6h
成功率: 85%
```

---

### 场景2: 结构恢复（4h基准）

```
Phase 0: 分类 (10min)
  - 确认需要结构体（看到calloc/ malloc）
  - 估计结构体数量（1-3个）

Phase 1: reconnaissance (30min)
  - IDA加载，查看导入表
  - 搜索main/init函数
  - 快速反编译，识别关键函数

Phase 2: 策略选择 (10min)
  - 有符号 → 静态分析为主
  - 无符号 → 结合动态trace

Phase 3: 执行 (2.5h)
  - 收集所有内存分配点（大小）
  - 全局搜索偏移访问（*(ptr+N)）
  - 构建结构体草案（字段+偏移+类型）
  - IDA创建结构体
  - 应用类型到变量
  - 重反编译验证（50%可读性提升为成功）

Phase 4: 验证 (30min)
  - 检查所有偏移是否覆盖
  - 大小匹配分配大小
  - 关键函数可读性提升

Phase 5: 沉淀 (30min)
  - 导出结构体定义（C头文件）
  - 文档（字段含义、使用场景）
  - 交叉引用图

Total: ~4h
成功率: 90%
```

---

### 场景3: 加固脱壳（8h基准）

```
Phase 0: 分类 (20min)
  - 识别加固类型（文件名、特征字符串）
  - 确定目标（so/dex/dll）

Phase 1: reconnaissance (1h)
  - 文件分析（file, strings, entropy）
  - 加固识别（libtprt, libnessus等）
  - 搜索已知Dump脚本

Phase 2: 策略选择 (20min)
  - 加固已知 → 用现成脚本
  - 加固未知 → 手动分析

Phase 3: 执行 (5h)
  - Frida Dump内存（so库、dex）
  - 定位解密函数（字符串交叉引用）
  - 动态trace解密过程
  - 静态分析或trace-slice提取算法
  - Python实现解密
  - 验证（Dump文件是否有效）

Phase 4: 验证 (1h)
  - 解密后文件完整性
  - 可二次加载（IDA打开）
  - 符号恢复（如有）

Phase 5: 沉淀 (30min)
  - 解密工具代码
  - 加固特征库更新
  - 批量处理脚本

Total: ~8h
成功率: 70%（取决于加固强度）
```

---

## Skill增强方案（基于模式）

### 核心新增工具（x64dbg MCP Skill）

#### 1. trace-slice 集成

```yaml
name: x64dbg_backward_slice
description: 动态指令trace向后数据流切片
input:
  target:
    type: object
    properties:
      register: {type: string}   # "rax"
      memory: {type: string}     # "0x7fff1234"
      line: {type: integer}      # trace行号（可选）
  options:
    include_control_dep: {type: boolean, default: false}
    enable_pruning: {type: boolean, default: true}
    start_seq: {type: integer}   # 限定trace范围
    end_seq: {type: integer}
output:
  sliced_trace: string           # 切片后trace（文本）
  stats:
    original_lines: integer
    sliced_lines: integer
    reduction_ratio: float
  execution_time_ms: integer
```

**实现路径**:
- 使用 x64dbg 的 trace 功能（`trace` 命令）
- 记录每条指令的寄存器/内存变化
- 后端实现 DEF/USE 依赖图 + BFS
- 值剪枝优化

**应用场景**:
- 算法还原：`--from reg:rax@last`
- 加密密钥追踪：`--from mem:key_addr@last`

---

#### 2. 结构体恢复助手

```yaml
name: x64dbg_recover_structure
description: 自动恢复结构体定义（基于内存访问模式）
input:
  target_function: string        # 函数地址
  options:
    sample_count: {type: integer, default: 3}  # 采样次数
    min_accesses: {type: integer, default: 2} # 最小访问次数
output:
  structures:
    - name: string
      size: integer
      fields:
        - offset: integer
          size: integer
          type: "pointer|uint32|uint64|array|..."
          access_count: integer
          inferred_name: string
  confidence: float
  evidence_summary: string
```

**算法**:
1. trace函数执行（多次不同输入）
2. 记录所有内存访问（地址+大小+读写）
3. 聚类: 相同基址 + 不同偏移 → 候选结构体
4. 字段推断:
   - 8字节读写 + 用作指针 → 指针类型
   - 4字节整数 + 频繁修改 → uint32
   - 固定大小数组访问 → 数组
5. 验证: 结构体总大小 ≈ 分配大小

---

#### 3. 混淆检测器

```yaml
name: x64dbg_detect_obfuscation
description: 自动检测混淆类型和强度
input:
  target_module: string
  trace_sample: string           # 可选，已有trace文件
output:
  obfuscation_types:
    - "vm_protection"
    - "ollvm"
    - "cff"
    - "anti_debug"
    - "string_encryption"
  confidence: float
  evidence:
    indirect_jumps: integer      # 间接跳转频率
    bogus_blocks: integer        # 虚假块数量
    switch_density: float        # switch-case密度
    entropy: float               # 代码段熵值
  recommendations:
    - "使用trace-slice提取核心算法"
    - "关注数据流而非控制流"
    - "需要多次trace不同输入"
```

**检测指标**:
- **VMProtection**: 高频 `jmp [reg]`, `call [reg]`，大 switch
- **OLLVM**: 大量 `if (0)` 分支，执行路径爆炸
- **CFF**: switch 分发，状态变量
- **字符串加密**: 加密常量、运行时解密

---

#### 4. 算法识别器

```yaml
name: x64dbg_identify_crypto
description: 识别加密/哈希算法
input:
  trace_data: string
  context:
    function_address: string
    input_data: string           # 可选，已知输入
    output_data: string          # 可选，已知输出
output:
  algorithm: string              # "AES-128-CBC", "SHA256", "RSA-1024"
  confidence: float
  key_material:
    - type: "round_key|sbox|modulus"
      data: string
      location: string
  mode: string                   # CBC/ECB/CTR/etc
  implementation_hints: string   # 实现建议
```

**识别模式**:
- **AES**: SubBytes+ShiftRows+MixColumns+AddRoundKey
- **RSA**: 大数模幂运算， Montgomery reduction
- **SHA**: Merkle–Damgård 结构，轮函数
- **DES**: Feistel网络，16轮

---

#### 5. 污点追踪器

```yaml
name: x64dbg_taint_track
description: 跟踪用户输入流向，发现潜在漏洞
input:
  source: string                # 输入源标识
  max_depth: {type: integer, default: 100}
  stop_at: array                # 停止条件（危险函数）
output:
  tainted_points:
    - address: string
      instruction: string
      source: string
      operations: array
      potential_vuln: string    # "stack_overflow", "command_injection"
  summary:
    total_tainted: integer
    reaches_dangerous_func: boolean
    critical_path: array
```

**危险函数库**（内置）:
- strcpy, sprintf, gets → 栈溢出
- system, execve, ShellExecute → 命令注入
- strcat → 缓冲区溢出
- memcpy → 任意内存拷贝

---

### 提示词模板（AI辅助）

```yaml
# Claude/其他LLM使用的提示词

prompt_templates:
  algorithm_analysis: |
    你是一个逆向分析专家。目标：提取算法逻辑。
    
    工具可用性:
    - 已安装 x64dbg MCP Skill
    - 可以使用: x64dbg_backward_slice, x64dbg_read_memory, x64dbg_disassemble
    
    分析步骤:
    1. 使用 x64dbg_attach 附加到进程
    2. 在疑似加密函数设置断点
    3. 运行并触发断点
    4. 使用 x64dbg_backward_slice 追踪输出寄存器
    5. 分析切片中的数学运算
    6. Python实现并验证
    
    当前目标: {goal}
    输入: {input_hex}
    期望输出: {output_hex}
    
    请开始分析。

  structure_recovery: |
    目标: 恢复数据结构
    
    步骤:
    1. 定位关键函数（main、初始化）
    2. 反汇编查看 calloc/malloc
    3. 搜索 *(ptr+offset) 模式
    4. 跨函数收集偏移证据
    5. 创建结构体并应用
    6. 重反编译验证
    
    请按此流程操作。

  vulnerability_hunt: |
    目标: 寻找潜在漏洞
    
    检查清单:
    - [ ] 搜索危险函数（strcpy, sprintf, gets, system）
    - [ ] 识别用户输入源（recv, read, parse）
    - [ ] 污点追踪：输入 → 危险函数
    - [ ] 检查边界条件
    - [ ] 构造PoC验证
    
    请系统性地执行以上步骤。
```

---

## 最终报告结构（100样本后）

完成100样本收集后，将生成:

```
final-report/
├── comprehensive-analysis.md      # 综合分析（50页）
├── standard-methodology.yaml      # 标准方法论（5大场景）
├── workflow-decision-tree.json    # 完整决策树
├── pattern-catalog.json           # 模式库（50+模式）
├── tool-combination-matrix.csv    # 工具组合矩阵
├── ai-prompts.yaml                # AI提示词模板库
├── skill-enhancement-plan.yaml    # Skill增强详细设计
├── case-studies/                  # 典型案例（20个）
│   ├── algorithm-recovery-01.md
│   ├── structure-recovery-01.md
│   └── ...
└── knowledge-graph/               # 知识图谱
    ├── nodes.json
    └── edges.json
```

---

## 当前进度

- ✅ 样本收集: 7/100
- ✅ 提取模板: 完成
- ✅ 批次1分析: 完成（7样本）
- 🔄 继续收集: 进行中

**下一步**: 继续从去雪论坛抓取高质量逆向帖子，目标达到20样本后做批次2分析。

---

**报告生成**: 2025-03-15
**分析深度**: 中等（每个样本提取核心流程）
**下次更新**: 达到20样本后