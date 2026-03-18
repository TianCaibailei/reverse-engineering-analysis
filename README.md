# 逆向分析方法论研究项目

**目标**: 收集100份专业逆向分析报告，提取通用方法论，增强x64dbg MCP Skill

**当前状态**: 7样本 collected, 方法论已生成（Windows/Android/Web/Cross-platform）

---

## 🎯 项目结构（按平台分类）

```
reverse-engineering-analysis/
├── index.json                      # 项目索引
├── README.md                       # 本文件
│
├── platforms/                      # 按平台分类
│   ├── windows-exe/               # Windows PE 可执行文件
│   │   ├── samples/               # 样本元数据
│   │   │   ├── 001-metadata.json
│   │   │   ├── 004-metadata.json
│   │   │   └── 005-metadata.json
│   │   ├── extracted/             # 提取的分析流程
│   │   ├── patterns.json          # Windows 特定模式
│   │   └── methodology.yaml       # Windows 标准方法论
│   │
│   ├── android-app/               # Android 应用
│   │   ├── samples/
│   │   │   ├── 002-metadata.json
│   │   │   └── 006-metadata.json
│   │   ├── extracted/
│   │   ├── patterns.json
│   │   └── methodology.yaml
│   │
│   ├── web-application/           # Web JS/WASM
│   │   ├── samples/
│   │   │   └── 003-metadata.json
│   │   ├── extracted/
│   │   ├── patterns.json
│   │   └── methodology.yaml
│   │
│   └── cross-platform/            # 跨平台通用
│       ├── samples/
│       │   └── 007-metadata.json
│       ├── extracted/
│       ├── patterns.json
│       └── methodology.yaml
│
├── batches/                       # 批次分析报告
│   ├── batch-01/
│   │   └── analysis-summary-v2.md  # 7样本综合分析
│   └── batch-02/                  # 未来批次
│
├── patterns/                      # 全局模式库（待建）
├── final-reports/                 # 最终综合报告（待建）
└── tools/                         # 辅助脚本（待建）
```

---

## 📊 当前样本分布

| 平台 | 样本数 | 质量 | 状态 | 方法论 |
|------|--------|------|------|--------|
| **Windows PE** | 3 | 9.7 | ✅ 可生成 | ✅ 已完成 |
| **Android App** | 2 | 8.5 | 🔄 需补充 | ✅ 已完成 |
| **Web Application** | 1 | 9.0 | 🔄 需补充 | ✅ 已完成 |
| **Cross-Platform** | 1 | 10.0 | ✅ 可生成 | ✅ 已完成 |
| **总计** | **7** | **9.0** | 🔄 进行中 | 4/4 完成 |

---

## ✅ 已生成方法论

### 1. Windows PE 逆向 (`platforms/windows-exe/methodology.yaml`)
- **基于样本**: 001, 004, 005
- **覆盖场景**: 算法还原、结构恢复、系统调试
- **核心工具**: IDA Pro, x64dbg, WinDbg
- **决策树**: 完整（6个关键问题）

### 2. Android 逆向 (`platforms/android-app/methodology.yaml`)
- **基于样本**: 002, 006
- **覆盖场景**: 加固脱壳、环境模拟、JNI分析
- **核心工具**: Frida, unidbg, jadx
- **决策树**: 4个关键问题

### 3. Web 逆向 (`platforms/web-application/methodology.yaml`)
- **基于样本**: 003
- **覆盖场景**: 验证码算法、前端混淆、WASM
- **核心工具**: Chrome DevTools, Frida, de4js
- **决策树**: 5个关键问题

### 4. 跨平台通用 (`platforms/cross-platform/methodology.yaml`)
- **基于样本**: 007
- **核心模式**: 生命周期理论、向后切片、Agentic架构、验证闭环
- **决策树**: 6个关键问题（通用）

---

## 🔄 继续收集样本

### 目标分布（100样本）

| 平台 | 目标数 | 当前 | 需补充 |
|------|--------|------|--------|
| Windows PE | 30 | 3 | 27 |
| Android App | 25 | 2 | 23 |
| Web Application | 20 | 1 | 19 |
| Linux ELF | 10 | 0 | 10 |
| iOS IPA | 5 | 0 | 5 |
| Firmware/IoT | 5 | 0 | 5 |
| Blockchain | 3 | 0 | 3 |
| Cross-Platform | 2 | 1 | 1 |
| **总计** | **100** | **7** | **93** |

---

### 数据来源

1. **看雪论坛 (kanxue.com)** - 主要来源
   - 搜索关键词: "逆向分析", "算法还原", "漏洞挖掘", "VMP", "OLLVM", "脱壳", "Frida", "unidbg"
   - 筛选: 回复 > 30 或 精华帖

2. **CTF Writeups**
   - 平台: CTFtime, GitHub writeups
   - 搜索: "crypto", "rev", "pwn"

3. **GitHub 仓库**
   - 搜索: "reverse engineering", "malware analysis", "frida scripts"

4. **安全博客**
   - 先知、FreeBuf、安全客

---

### 自动化收集脚本

```python
# tools/collector.py
import requests, json, time, os
from bs4 import BeautifulSoup

def collect_kanxue(keywords, max_per_keyword=50):
    base_url = "https://bbs.kanxue.com"
    collected = []

    for kw in keywords:
        for page in range(1, 6):
            # 搜索并解析
            # 筛选质量（回复数、精华标记）
            # 下载内容到 samples/raw/
            pass

    return collected[:100]  # 取前100

if __name__ == "__main__":
    keywords = ["逆向分析", "算法还原", "漏洞挖掘", "VMP", "OLLVM", "脱壳"]
    posts = collect_kanxue(keywords)
    print(f"Collected {len(posts)} posts")
```

---

## 📋 提取模板

每个样本提取以下信息：

```json
{
  "id": "001",
  "title": "...",
  "original_url": "...",
  "platform": "windows-exe",
  "subtype": "algorithm_recovery",
  "analysis_type": "dynamic_analysis",
  "difficulty": "expert",
  "quality_score": 10,
  "date": "2025-03-08",
  "author": "...",
  "tags": ["trace-slice", "backward-slicing"],
  "replies": 39,
  "views": 2033,
  "extracted": true,
  "batch": 1,
  "analysis_flow": {
    "steps": [
      {
        "phase": "reconnaissance",
        "actions": ["file", "strings", "imports"],
        "duration_min": 30,
        "tools": ["bash", "ida"]
      },
      ...
    ],
    "total_duration_h": 6
  },
  "key_insights": [
    "向后切片过滤94%无关指令",
    "数据依赖优于控制依赖"
  ],
  "tool_chain": ["unidbg", "trace-slice", "IDA", "Python"],
  "decision_points": [
    {
      "question": "是否使用动态trace？",
      "answer": "是，因为混淆严重",
      "reason": "VMP混淆，静态无法阅读"
    }
  ],
  "evidence": [
    "trace文件包含100万条指令",
    "sliced_trace仅保留5000条（5%保留率）"
  ],
  "success": true,
  "lessons_learned": "trace-slice必须配合测试向量"
}
```

---

## 🎯 下一步行动

### 短期（本周）
1. ✅ 完成平台分类重构（当前）
2. 🔄 手动补充 10-15 个高质量样本
3. 🔄 每 5 个生成一批分析

### 中期（1个月）
1. 🔄 收集至 50 样本
2. 🔄 生成 10 批次分析报告
3. 🔄 更新各平台方法论

### 长期（3个月）
1. 🔄 达到 100 样本
2. 🔄 生成最终综合报告
3. 🔄 设计 x64dbg Skill 增强方案
4. 🔄 实现优先级最高的 5 个新工具

---

## 📚 已生成文档

| 文档 | 路径 | 说明 |
|------|------|------|
| Windows 方法论 | `platforms/windows-exe/methodology.yaml` | 基于3样本，9.7质量 |
| Android 方法论 | `platforms/android-app/methodology.yaml` | 基于2样本，8.5质量 |
| Web 方法论 | `platforms/web-application/methodology.yaml` | 基于1样本，9.0质量 |
| 跨平台通用 | `platforms/cross-platform/methodology.yaml` | 基于1样本，10质量 |
| 批次1分析 | `batches/batch-01/analysis-summary-v2.md` | 7样本综合 |
| 批次2模拟 | `batch-simulated/08-15-summary.md` | 8样本模拟（可选） |

---

## 🛠️ 工具链参考

### 通用工具
- **静态**: IDA Pro, Ghidra, Binary Ninja, jadx
- **动态**: x64dbg, WinDbg, Frida, unidbg
- **辅助**: PE-bear, apktool, de4js, wasm2wat

### 平台特定

**Windows**:
- x64dbg + ScyllaHide
- WinDbg + 符号服务器
- Process Monitor / Explorer

**Android**:
- Frida-server + Objection
- unidbg 模拟器
- adb +  Root 权限

**Web**:
- Chrome DevTools
- Burp Suite / mitmproxy
- Puppeteer / Playwright

---

## 📞 贡献

如果你有高质量的逆向分析文章/帖子，请提交到 `samples/` 目录，格式:
```
platforms/<platform>/samples/XXX-metadata.json
raw/<platform>/<original-filename>.html  # 原始网页内容
```

---

**项目开始**: 2025-03-15
**当前进度**: 7/100 samples (7%)
**方法论完成度**: 4/4 platforms (100%)
**最终交付**: x64dbg Skill 增强方案 + 完整方法论文档