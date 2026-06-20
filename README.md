# RedGuard - 店铺运营监控与风险预警系统

RedGuard 是一款店铺运营监控与风险预警系统，帮助商家实时监控店铺数据，及时发现异常并预警。

## 功能列表

- **店铺数据监控**：实时监控店铺关键运营数据
- **异常检测**：智能识别运营数据异常
- **风险预警**：多渠道自动发送预警通知
- **日报生成**：自动生成店铺运营日报
- **数据可视化**：运营数据图表展示

## 使用环境

- 操作系统：Windows 10 / Windows 11
- Python 3.11+（如需运行源码）
- 或直接运行编译后的 `RedGuard.exe`

## 使用方法

### 方式一：运行编译版本
1. 从 Releases 下载最新版本的 `RedGuard.exe`
2. 双击运行即可

### 方式二：源码运行
```bash
pip install -r requirements.txt
python main.py
```

## 文件说明

| 文件 | 说明 |
|------|------|
| main.py | 程序主入口 |
| engine.py | 核心引擎模块 |
| license.py | 许可证管理 |
| _loader.py | 加载器 |
| build_obfuscated.py | 代码混淆打包脚本 |
| src/main.py | 源代码主模块 |
| src/engine.py | 源代码引擎 |
| src/license_verify.py | 源代码许可证验证 |

## 许可证

MIT License

---

> 🤖 **更多AI工具推荐 → 关注小红书 @工具箱里的猫**  
> 跨境电商运营技巧、AI搜索工具推荐、效率神器分享，每天更新。
