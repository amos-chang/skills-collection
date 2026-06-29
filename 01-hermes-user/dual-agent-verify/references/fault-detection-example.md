# 故障检测双模型示例

来自实际会话（2026-06-11），用户提问："如果让你用双模型检测故障呢？"

## 工作流

```
Agent A（生成模型）：列出假设清单（按可能性排序）
Agent B（校验模型）：逐一通过 terminal/read_file 验证
Agent A（修正）：根据验证结果重排序并输出修复建议
```

## 示例：服务启动失败

### Agent A 输出
```
可能原因：
1. 端口被占用
2. 配置文件错误
3. 依赖缺失
4. 权限问题
```

### Agent B 验证

| 假设 | 验证命令 | 结果 | 状态 |
|------|----------|------|------|
| 端口被占用 | `lsof -i :8080` | PID 1234 占用 | ✅ 支持 |
| 配置文件错误 | `cat /app/config.yaml` | YAML syntax error line 12 | ✅ 支持 |
| 依赖缺失 | `pip list | grep flask` | flask not found | ✅ 支持 |
| 权限问题 | `ls -la /app/logs` | permission denied | ✅ 支持 |

### Agent A 修正后输出
```
最高优先级修复：
1. 配置文件第12行YAML语法错误 → 先修config
2. 端口8080被PID 1234占用 → kill或改端口
3. 缺少flask依赖 → pip install flask
4. 日志目录权限 → chmod 755
```

## 优势
- 避免误判：Agent A 不会把"端口占用"和"配置错误"混为一谈
- 可追溯：每个结论都有工具输出支撑
- 效率：并行验证多个假设，比单模型逐个试错快
