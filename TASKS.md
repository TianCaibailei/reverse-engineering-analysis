# 逆向分析样本收集 - 任务分配

**项目目标**: 收集100个高质量逆向分析样本，提取方法论，增强x64dbg Skill

**当前状态**: 7/100 (7%) - 需加速收集

---

## 🎯 任务列表（4个并行任务）

### 任务1: Windows PE 逆向样本收集

**文件**: `tasks/task-windows-collect.yaml`

**目标**: 收集30个Windows PE逆向样本（当前3个，需27个）

**优先级**: ⭐⭐⭐⭐⭐（最高 - 已有基础，样本丰富）

**搜索范围**: 看雪论坛 - Windows板块、软件逆向板块

**关键词**:
- "逆向分析"
- "x64dbg"
- "IDA Pro"
- "VMP脱壳"
- "OLLVM"
- "结构体恢复"
- "漏洞挖掘"

**筛选标准**:
- 回复数 > 30
- 或精华帖
- 平均质量目标 > 8.5

**重点子类型**:
1. VMP脱壳实战 (5-8个)
2. OLLVM混淆分析 (4-6个)
3. 结构体恢复 (3-5个)
4. 漏洞挖掘 (5-8个)
5. 系统调试/兼容性 (3-5个)

**预计时间**: 2-3小时

---

### 任务2: Android 逆向样本收集

**文件**: `tasks/task-android-collect.yaml`

**目标**: 收集25个Android逆向样本（当前2个，需23个）

**优先级**: ⭐⭐⭐⭐⭐（高 - 已有基础，样本丰富）

**搜索范围**: 看雪论坛 - Android安全板块

**关键词**:
- "Android逆向"
- "Frida"
- "unidbg"
- "脱壳"
- "加固"
- "so逆向"
- "JNI"

**重点子类型**:
1. 各种加固脱壳（腾讯、网易、360）各2-3个
2. Frida高级Hook (5-8个)
3. unidbg环境补全 (3-5个)
4. JNI层分析 (3-5个)
5. 反调试绕过 (3-5个)

**预计时间**: 2-3小时

---

### 任务3: Web 逆向样本收集

**文件**: `tasks/task-web-collect.yaml`

**目标**: 收集20个Web逆向样本（当前1个，需19个）

**优先级**: ⭐⭐⭐⭐（中高 - 样本较少，需补充）

**搜索范围**: 看雪论坛 - Web安全板块

**关键词**:
- "JavaScript逆向"
- "WASM"
- "混淆"
- "验证码"
- "爬虫对抗"
- "签名算法"

**重点子类型**:
1. 验证码算法 (5-8个)
2. WASM逆向 (4-6个)
3. 前端签名算法 (5-8个)
4. 反爬虫技术 (3-5个)
5. JS VM混淆 (3-5个)

**预计时间**: 1.5-2小时

---

### 任务4: 跨平台样本收集（Linux/iOS/Firmware/Blockchain）

**文件**: `tasks/task-cross-collect.yaml`

**目标**:
- Linux ELF: 10个
- iOS IPA: 5个
- Firmware/IoT: 5个
- Blockchain: 3个
**总计**: 23个（当前0个）

**优先级**: ⭐⭐⭐（中 - 样本稀缺但质量高）

**搜索范围**: 看雪各相关板块

**重点子类型**:
- **Linux**: pwn、栈溢出、堆溢出、ROP
- **iOS**: 代码签名、越狱检测、反调试
- **IoT**: 固件提取、路由器漏洞、qemu模拟
- **Blockchain**: 智能合约漏洞、EVM审计

**预计时间**: 3-4小时

---

## 📊 总体进度

| 平台 | 目标 | 当前 | 需补 | 优先级 |
|------|------|------|------|--------|
| Windows PE | 30 | 3 | 27 | ⭐⭐⭐⭐⭐ |
| Android App | 25 | 2 | 23 | ⭐⭐⭐⭐⭐ |
| Web Application | 20 | 1 | 19 | ⭐⭐⭐⭐ |
| Linux ELF | 10 | 0 | 10 | ⭐⭐⭐ |
| iOS IPA | 5 | 0 | 5 | ⭐⭐⭐ |
| Firmware/IoT | 5 | 0 | 5 | ⭐⭐⭐ |
| Blockchain | 3 | 0 | 3 | ⭐⭐⭐ |
| **总计** | **98** | **6** | **92** | - |

*注: 跨平台通用方法论样本单独计算（1个）*

---

## 🛠️ 执行流程

### 步骤1: 搜索帖子

在浏览器中访问 https://bbs.kanxue.com，使用任务文件中的关键词搜索

**快速搜索链接**（直接点击）:
- [看雪论坛 - 逆向分析搜索](https://bbs.kanxue.com/search.htm?keyword=%E9%80%86%E5%90%91%E5%88%86%E6%9E%90)
- [看雪论坛 - Android安全](https://bbs.kanxue.com/forum-246-1.htm)
- [看雪论坛 - Web安全](https://bbs.kanxue.com/forum-243-1.htm)
- [看雪论坛 - 移动安全](https://bbs.kanxue.com/forum-245-1.htm)

---

### 步骤2: 记录候选帖子

对于每个找到的帖子，记录:
```markdown
- [ ] 标题
- [ ] URL
- [ ] 回复数
- [ ] 是否精华
- [ ] 质量初评（1-10）
```

使用这个格式保存到临时文件 `collected/windows-candidates.txt` 等

---

### 步骤3: 下载HTML内容

对于选中的高质量帖子:
```bash
# 创建目录结构
mkdir -p raw/windows-exe

# 使用浏览器保存
# 在帖子页面 → Ctrl+S → 保存为"网页, 完整"
# 移动到 raw/windows-exe/thread-XXXXX.html

# 或使用 curl
curl -o "raw/windows-exe/thread-XXXXX.html" "https://bbs.kanxue.com/thread-XXXXX.htm"
```

---

### 步骤4: 自动提取元数据

```bash
# 单个提取
python tools/extractor.py \
  --input raw/windows-exe/thread-290217.html \
  --sample-id 008 \
  --platform windows-exe \
  --output platforms/windows-exe/samples/008-metadata.json

# 批量提取（需自己写循环或手动执行）
```

---

### 步骤5: 生成批次报告

每收集5个样本，生成一批分析:

```bash
python tools/batch_analyzer.py \
  --batch-dir batches/batch-02 \
  --sample-ids 008,009,010,011,012 \
  --output batches/batch-02/analysis.md \
  --batch-id batch-02
```

---

## 🎯 快速启动建议

### 方案A: 专注单一平台（推荐）

**选择Windows平台**（因为样本最多，已有基础）

1. 执行任务1的全部搜索
2. 找到30个候选，筛选出27个高质量
3. 下载HTML，批量提取元数据
4. 生成批次2、批次3、批次4、批次5、批次6报告

**时间**: 3-4小时完成Windows全部收集

**优势**: 快速完成一个平台的方法论强化

---

### 方案B: 多平台并行

同时进行多个任务:
- 第1小时: Windows搜索10个
- 第2小时: Android搜索10个
- 第3小时: Web搜索8个
- 第4小时: 其他平台搜索5个

**优势**: 快速增加总样本数
**劣势**: 每个平台方法论完善慢

---

### 方案C: 我先写爬虫自动化

我可以编写一个完整的爬虫，自动:
1. 搜索看雪论坛
2. 解析结果页
3. 过滤高质量帖子
4. 下载HTML内容
5. 自动调用extractor

**时间**: 1小时编写 + 测试

**风险**: 看雪可能有反爬机制（验证码、频率限制）

---

## 📞 如何开始？

**立即开始**:

1. **打开看雪论坛**，使用任务1的关键词搜索
2. **复制前5个高质量帖子链接**发给我
3. **我帮你提取元数据**并生成批次2报告
4. **重复**直到完成

**或让我写爬虫**:

回复"写爬虫"，我立即编写自动化脚本

**或先看报告**:

回复"查看批次1报告"，我展示已完成的分析

---

## 📂 文件结构

```
reverse-engineering-analysis/
├── tasks/
│   ├── task-windows-collect.yaml   ← 任务1
│   ├── task-android-collect.yaml   ← 任务2
│   ├── task-web-collect.yaml       ← 任务3
│   └── task-cross-collect.yaml     ← 任务4
├── platforms/
│   ├── windows-exe/samples/        ← Windows样本元数据
│   ├── android-app/samples/        ← Android样本元数据
│   └── ...
├── raw/                            ← 原始HTML文件
├── tools/
│   ├── extractor.py                ← 元数据提取工具
│   └── batch_analyzer.py           ← 批次报告生成器
├── batches/
│   └── batch-01/analysis-summary-v2.md  ← 已有报告
└── TASKS.md                        ← 本文件
```

---

**现在你决定**:

A. 我立即开始搜索，你给我第一个任务（Windows）的5个帖子链接
B. 你先写自动化爬虫脚本
C. 我们讨论一下策略调整

请告诉我你的选择！