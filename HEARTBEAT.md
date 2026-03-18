# 心跳检查清单

## 定期检查（每30分钟）

- [ ] 检查是否有新任务需要执行
- [ ] 监控 `logs/orchestrator.log` 是否有错误
- [ ] 验证输出文件是否正确生成
- [ ] 检查 `state/progress.json` 是否更新

## 手动干预触发条件

- 检查点目录 `state/checkpoint/` 数量异常
- `orchestrator.log` 中出现重复错误
- 输出文件大小异常（如0字节）

## 当前状态

- Stage 01 已完成：Windows 方法论 + Skill 增强方案已生成
- Stage 02 进行中：Android 样本收集 Phase 1 (目标: 8个样本)
- 下一个阶段：`02-android-collect-phase2` (Phase 1完成后)
- 进度：Windows 30/30, Android 3/25 → 正在收集, Web 2/20

## 自动化建议

使用 cron 每30分钟执行：
```bash
*/30 * * * * cd /root/.openclaw/workspace/reverse-engineering-analysis && /usr/bin/python3 orchestrator.py >> logs/cron.log 2>&1
```