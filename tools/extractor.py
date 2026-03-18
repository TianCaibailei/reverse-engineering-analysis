#!/usr/bin/env python3
"""
逆向分析样本提取工具
将非结构化文章转换为标准化元数据 + 分析流程

用法:
  python extractor.py --input raw/kanxue-123.html --platform windows-exe --output extracted/123.json
"""

import argparse, json, re, sys, os
from datetime import datetime
from pathlib import Path

def extract_kanxue_sample(html_content, sample_id):
    """
    提取看雪论坛帖子的结构化信息

    返回: dict (metadata + analysis_flow + insights)
    """
    # 1. 基础元数据
    metadata = {
        "id": sample_id,
        "source": "kanxue.com",
        "extraction_date": datetime.now().strftime("%Y-%m-%d"),
        "raw_content_available": True
    }

    # 2. 提取标题 (从 <title> 或 h1)
    title_match = re.search(r'<title[^>]*>(.+?)</title>', html_content, re.DOTALL)
    if title_match:
        metadata["title"] = title_match.group(1).strip()
    else:
        h1_match = re.search(r'<h1[^>]*>(.+?)</h1>', html_content, re.DOTALL)
        metadata["title"] = h1_match.group(1).strip() if h1_match else "Unknown"

    # 3. 提取作者 (常见模式: "作者: xxx" 或 "发表于")
    author_match = re.search(r'(?:作者|Posted by)[:：]\s*([^\s<]+)', html_content)
    metadata["author"] = author_match.group(1) if author_match else "Unknown"

    # 4. 提取日期 (常见格式: 2025-03-15)
    date_match = re.search(r'(\d{4})[-/](\d{1,2})[-/](\d{1,2})', html_content)
    if date_match:
        metadata["date"] = f"{date_match.group(1)}-{date_match.group(2).zfill(2)}-{date_match.group(3).zfill(2)}"

    # 5. 提取回复数和查看数 (看雪特定: "回复 \d+ 查看 \d+")
    stats_match = re.search(r'回复\s+(\d+)\s+查看\s+(\d+)', html_content)
    if stats_match:
        metadata["replies"] = int(stats_match.group(1))
        metadata["views"] = int(stats_match.group(2))
    else:
        metadata["replies"] = 0
        metadata["views"] = 0

    # 6. 计算质量分数 (基于回复数、长度、是否有代码)
    quality = 5  # 基础分
    if metadata["replies"] > 30:
        quality += 3
    elif metadata["replies"] > 10:
        quality += 1

    content_length = len(html_content)
    if content_length > 10000:
        quality += 1
    if re.search(r'<pre|<code', html_content):
        quality += 1  # 有代码块

    metadata["quality_score"] = min(10, quality)

    # 7. 提取标签 (基于标题和内容关键词)
    tags = []
    title_lower = metadata["title"].lower()
    content_lower = html_content.lower()

    keyword_map = {
        "trace": ["trace", "切片", "向后切片"],
        "vmp": ["vmp", "虚拟机"],
        "ollvm": ["ollvm", "控制流平坦化"],
        "frida": ["frida", "hook"],
        "unidbg": ["unidbg"],
        "ida": ["ida", "ida pro"],
        "structure": ["结构体", "struct"],
        "android": ["android", "apk", "so"],
        "ios": ["ios", "ipa"],
        "web": ["javascript", "js", "web", "wasm"],
        "crypto": ["aes", "rsa", "加密", "解密"],
        "kernel": ["内核", "driver", "kernel"],
        "malware": ["恶意", "病毒", "trojan"]
    }

    for tag, keywords in keyword_map.items():
        for kw in keywords:
            if kw in title_lower or kw in content_lower:
                tags.append(tag)
                break

    metadata["tags"] = list(set(tags))

    # 8. 推断平台
    platform = "cross-platform"  # 默认
    if any(t in tags for t in ["android"]):
        platform = "android-app"
    elif any(t in tags for t in ["ios"]):
        platform = "ios-app"
    elif any(t in tags for t in ["web", "wasm"]):
        platform = "web-application"
    elif any(t in tags for t in ["kernel", "driver"]):
        platform = "windows-exe"  # Windows kernel
    elif any(t in tags for t in ["malware", "pe"]):
        platform = "windows-exe"
    elif re.search(r'\.so\b|\.elf\b|linux', content_lower):
        platform = "linux-binary"

    metadata["platform"] = platform

    # 9. 提取分析流程（简化版 - 需要人工验证）
    analysis_flow = {
        "extraction_method": "automated_with_manual_review",
        "confidence": "medium",
        "steps": [
            {
                "phase": "reconnaissance",
                "estimated_duration_min": 30,
                "typical_actions": ["file", "strings", "imports"]
            }
        ],
        "total_duration_h_estimate": 4
    }

    # 10. 提取关键洞察（基于标签推断）
    insights = []
    if "trace" in tags:
        insights.append("使用向后切片技术提取核心算法")
    if "vmp" in tags:
        insights.append("虚拟机保护，需要trace-slice过滤噪音")
    if "frida" in tags:
        insights.append("使用Frida动态Hook辅助分析")
    if "unidbg" in tags:
        insights.append("使用unidbg模拟器补环境")
    if "structure" in tags:
        insights.append("进行结构体恢复工作")
    if "crypto" in tags:
        insights.append("涉及加密算法还原")

    # 11. 推断工具链
    tool_chain = []
    if platform == "android-app":
        tool_chain.extend(["apktool", "jadx", "frida"])
        if "unidbg" in tags:
            tool_chain.append("unidbg")
    elif platform == "windows-exe":
        tool_chain.extend(["ida-pro", "x64dbg"])
        if "vmp" in tags:
            tool_chain.append("trace-slice")
    elif platform == "web-application":
        tool_chain.extend(["chrome-devtools", "de4js"])
        if "wasm" in tags:
            tool_chain.extend(["wasm-objdump", "wasm2wat"])

    metadata["tool_chain"] = tool_chain
    metadata["analysis_flow"] = analysis_flow
    metadata["key_insights"] = insights
    metadata["extraction_status"] = "needs_review"  # 需要人工验证

    return metadata

def main():
    parser = argparse.ArgumentParser(description='Extract reverse engineering sample metadata')
    parser.add_argument('--input', required=True, help='Input HTML file path')
    parser.add_argument('--platform', help='Override platform detection')
    parser.add_argument('--output', required=True, help='Output JSON file path')
    parser.add_argument('--sample-id', required=True, help='Sample ID (e.g., 001)')
    args = parser.parse_args()

    # 读取输入
    with open(args.input, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()

    # 提取
    metadata = extract_kanxue_sample(content, args.sample_id)

    if args.platform:
        metadata["platform"] = args.platform

    # 写入输出
    output_dir = os.path.dirname(args.output)
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)

    with open(args.output, 'w', encoding='utf-8') as f:
        json.dump(metadata, f, ensure_ascii=False, indent=2)

    print(f"[+] Extracted metadata saved to: {args.output}")
    print(f"    Title: {metadata['title'][:60]}...")
    print(f"    Platform: {metadata['platform']}")
    print(f"    Quality: {metadata['quality_score']}/10")
    print(f"    Tags: {', '.join(metadata['tags'])}")

if __name__ == "__main__":
    main()