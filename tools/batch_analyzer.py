#!/usr/bin/env python3
"""
批次分析工具
自动读取一个批次的样本提取数据，生成分析报告

用法:
  python batch_analyzer.py --batch-dir batches/batch-01 --output batches/batch-01/analysis.md
"""

import argparse, json, os, sys
from pathlib import Path
from collections import Counter, defaultdict
from datetime import datetime

def load_sample_metadata(platforms_dir, sample_ids):
    """加载指定样本ID的元数据"""
    samples = []
    for sample_id in sample_ids:
        # 在各个平台的samples目录中查找
        platforms = ["windows-exe", "android-app", "web-application", "linux-binary", "ios-app", "firmware-iot", "blockchain", "cross-platform"]
        found = False
        for platform in platforms:
            meta_path = Path(platforms_dir) / platform / "samples" / f"{sample_id}-metadata.json"
            if meta_path.exists():
                with open(meta_path, 'r', encoding='utf-8') as f:
                    meta = json.load(f)
                    meta["_platform"] = platform
                    samples.append(meta)
                    found = True
                    break
        if not found:
            print(f"[!] Sample {sample_id} not found in any platform samples/")
    return samples

def analyze_batch(samples):
    """分析批次样本，生成统计和洞察"""
    analysis = {
        "batch_size": len(samples),
        "platforms": Counter(),
        "subtypes": Counter(),
        "analysis_types": Counter(),
        "difficulties": Counter(),
        "avg_quality": 0,
        "tags": Counter(),
        "tool_chain": Counter(),
        "key_patterns": [],
        "decision_points": []
    }

    total_quality = 0

    for s in samples:
        total_quality += s.get("quality_score", 5)

        # 统计
        analysis["platforms"][s.get("platform", "unknown")] += 1
        analysis["subtypes"][s.get("subtype", "unknown")] += 1
        analysis["analysis_types"][s.get("analysis_type", "unknown")] += 1
        analysis["difficulties"][s.get("difficulty", "unknown")] += 1

        # 标签
        for tag in s.get("tags", []):
            analysis["tags"][tag] += 1

        # 工具链
        for tool in s.get("tool_chain", []):
            analysis["tool_chain"][tool] += 1

        # 关键洞察
        for insight in s.get("key_insights", []):
            analysis["key_patterns"].append(insight)

        # 决策点
        for dp in s.get("decision_points", []):
            analysis["decision_points"].append(dp)

    analysis["avg_quality"] = total_quality / len(samples) if samples else 0

    # 去重洞察
    analysis["key_patterns"] = list(set(analysis["key_patterns"]))
    # 只保留出现次数 > 1 的
    pattern_counts = Counter(analysis["key_patterns"])
    analysis["key_patterns"] = [p for p, c in pattern_counts.most_common(10)]

    return analysis

def generate_markdown_report(batch_id, samples, analysis, output_path):
    """生成 Markdown 格式的分析报告"""
    now = datetime.now().strftime("%Y-%m-%d")

    md = f"""# 批次分析报告 #{batch_id}

**生成时间**: {now}
**批次样本数**: {analysis['batch_size']}
**平均质量**: {analysis['avg_quality']:.1f}/10

---

## 📊 样本概览

| ID | 标题 | 平台 | 类型 | 难度 | 质量 |
|----|------|------|------|------|------|
"""

    for s in samples:
        title_short = s.get('title', 'Unknown')[:50] + "..." if len(s.get('title', '')) > 50 else s.get('title', 'Unknown')
        md += f"| {s['id']} | {title_short} | {s.get('platform','-')} | {s.get('subtype','-')} | {s.get('difficulty','-')} | {s.get('quality_score','-')} |\n"

    md += """
---

## 📈 统计摘要

### 平台分布
"""
    for platform, count in analysis["platforms"].most_common():
        md += f"- **{platform}**: {count} 个样本\n"

    md += "\n### 分析类型\n"
    for atype, count in analysis["analysis_types"].most_common():
        md += f"- **{atype}**: {count}\n"

    md += "\n### 难度分布\n"
    for diff, count in analysis["difficulties"].most_common():
        md += f"- **{diff}**: {count}\n"

    md += "\n### 最常出现标签（Top 10）\n"
    for tag, count in analysis["tags"].most_common(10):
        md += f"- `{tag}` ({count})\n"

    md += "\n### 工具链组合（Top 10）\n"
    for tool, count in analysis["tool_chain"].most_common(10):
        md += f"- `{tool}` ({count})\n"

    md += """
---

## 🔑 关键模式与洞察

### 重复出现的模式（Top 10）

"""
    for pattern in analysis["key_patterns"]:
        md += f"- {pattern}\n"

    md += "\n### 决策点汇总\n"
    # 去重决策点
    unique_decisions = []
    seen_questions = set()
    for dp in analysis["decision_points"]:
        q = dp.get("question", "")
        if q and q not in seen_questions:
            unique_decisions.append(dp)
            seen_questions.add(q)

    # 只显示前15个
    for dp in unique_decisions[:15]:
        md += f"- **Q**: {dp.get('question','')}\n"
        if dp.get('answer'):
            md += f"  **A**: {dp['answer']}\n"
        if dp.get('reason'):
            md += f"  **原因**: {dp['reason']}\n"
        md += "\n"

    md += """
---

## 🎯 平台特定洞察

### Windows PE
（如果有Windows样本，此处填充）

### Android
（如果有Android样本，此处填充）

### Web
（如果有Web样本，此处填充）

---

## 📋 建议下一步

1. **补充样本**: 本批次样本数较少，建议继续收集同类型样本
2. **完善方法论**: 基于本批次模式，更新相应平台的方法论文件
3. **工具增强**: 根据高频工具，考虑集成到 x64dbg Skill

---

## 📚 参考样本列表

"""
    for s in samples:
        md += f"- **{s['id']}**: {s.get('title','Unknown')}\n"
        if "original_url" in s:
            md += f"  URL: {s['original_url']}\n"
        md += "\n"

    md += f"""
---

**报告生成工具**: `tools/batch_analyzer.py`
**数据来源**: `platforms/*/samples/*-metadata.json`

"""

    # 确保输出目录存在
    output_path_obj = Path(output_path)
    output_path_obj.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path_obj, 'w', encoding='utf-8') as f:
        f.write(md)

    print(f"[+] Batch analysis report saved to: {output_path}")

def main():
    parser = argparse.ArgumentParser(description='Analyze a batch of reverse engineering samples')
    parser.add_argument('--batch-dir', required=True, help='Batch directory (e.g., batches/batch-01)')
    parser.add_argument('--sample-ids', help='Comma-separated sample IDs (if not provided, auto-detect from batch dir)')
    parser.add_argument('--output', required=True, help='Output Markdown file path')
    parser.add_argument('--batch-id', help='Batch ID (e.g., batch-01)')
    args = parser.parse_args()

    batch_dir = Path(args.batch_dir)

    # 获取样本ID
    if args.sample_ids:
        sample_ids = args.sample_ids.split(',')
    else:
        # 从 batch_dir 名称推断
        batch_id = args.batch_id or batch_dir.name
        # 假设样本ID在 batch_dir/samples/ 或直接列出
        samples_dir = batch_dir / "samples"
        if samples_dir.exists():
            sample_files = list(samples_dir.glob("*.json"))
            sample_ids = [f.stem.replace("-metadata", "") for f in sample_files]
        else:
            print(f"[!] Cannot auto-detect samples in {batch_dir}")
            sys.exit(1)

    # 加载元数据
    platforms_dir = Path("platforms")
    samples = load_sample_metadata(platforms_dir, sample_ids)

    if not samples:
        print("[!] No samples loaded")
        sys.exit(1)

    print(f"[+] Loaded {len(samples)} samples")

    # 分析
    analysis = analyze_batch(samples)

    # 生成报告
    batch_id = args.batch_id or batch_dir.name
    generate_markdown_report(batch_id, samples, analysis, args.output)

if __name__ == "__main__":
    main()