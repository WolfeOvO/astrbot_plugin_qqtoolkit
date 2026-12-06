# QQ 信息工具箱 (astrbot_plugin_qqtoolkit)

> 一个为 AstrBot 设计的 QQ 信息查询与管理插件，融合了个人资料、群信息、群成员查询、Excel 导出和联系人推荐等功能。

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![AstrBot](https://img.shields.io/badge/AstrBot-4.x-blue.svg)](https://github.com/Soulter/AstrBot)

## ✨ 功能特性

### 命令式操作

- **个人资料** (`#个人资料` / `#我的资料` / `#查资料`) - 查看自己的 QQ 资料
- **陌生人信息** (`#陌生人信息 <QQ号>` 或 @某人) - 查看陌生人资料  
- **群信息** (`#群信息` / `#查群信息` / `#群详情`) - 查看当前群的详细信息
- **成员信息** (`#成员信息 <@某人|QQ号>`) - 查看群成员详细资料
- **群列表** (`#群列表`) - 查看 Bot 加入的所有群（仅管理员）
- **好友列表** (`#好友列表`) - 查看 Bot 的所有好友（仅管理员）
- **导出群成员** (`#导出群成员` / `#导出群数据`) - 将当前群成员信息导出为 Excel 文件
- **导出所有群成员** (`#导出所有群成员`) - 导出所有群成员到多 Sheet Excel（仅管理员）
- **联系人推荐** (`#推荐 <@某人|QQ号|群号>`) - 推荐/分享联系人

### LLM 工具调用

插件为 LLM 提供了以下工具函数，支持自然语言调用（**确保不受模型上下文污染，始终返回真实群成员数据**）：

- `get_self_profile()` - 获取用户个人资料
- `get_stranger_info(qq)` - 获取陌生人信息
- `get_group_info(group_id)` - 获取群信息
- `get_group_member_list(group_id)` - 获取群成员列表（真实数据，不受 LLM 上下文影响）
- `get_group_member_info(group_id, user_id)` - 获取群成员详细信息
- `export_group_members(group_id)` - 导出群成员为 Excel
- `recommend_contacts()` - 基于互动推荐联系人

## 📦 安装

### 1. 克隆插件

```bash
cd /path/to/AstrBot/data/plugins/
git clone https://github.com/WolfeOvO/astrbot_plugin_qqtoolkit.git
```

### 2. 安装依赖

```bash
pip install pandas openpyxl
```

### 3. 重启 AstrBot

重启 AstrBot 后插件会自动加载。

## 🚀 使用示例

### 命令模式

```
用户: #个人资料
Bot: [显示用户的 QQ 资料]

用户: #群信息
Bot: [显示当前群的详细信息]

用户: #导出群成员
Bot: [生成并发送 Excel 文件]
```

### 自然语言模式

```
用户: 帮我看看这个群有多少人
Bot: [调用 get_group_info 工具获取群信息并回复]

用户: 导出一下当前群的成员信息
Bot: [调用 export_group_members 工具生成 Excel 并发送]

用户: 这个群里有没有张三？
Bot: [调用 get_group_member_list 工具查询并回复]
```

## ⚙️ 配置

插件支持以下配置项（可在 AstrBot 管理页面配置）：

- `max_members_display` - 成员列表最大显示数量（默认：50）
- `excel_filename_template` - Excel 文件名模板（默认：`群成员信息_{group_id}_{date}.xlsx`）

## 🔧 技术栈

- **AstrBot 4.x API** - 插件框架
- **pandas** - 数据处理
- **openpyxl** - Excel 生成
- **aiocqhttp** - QQ 协议交互

## 📁 项目结构

```
astrbot_plugin_qqtoolkit/
├── main.py                 # 插件主入口，定义命令和工具
├── metadata.yaml           # 插件元数据
├── _conf_schema.json       # 配置 schema
├── core/
│   ├── __init__.py
│   ├── config.py          # 配置管理
│   ├── info.py            # 信息查询逻辑
│   ├── export.py          # Excel 导出逻辑
│   ├── contact.py         # 联系人推荐逻辑
│   └── utils.py           # 工具函数
└── README.md
```

## 🎯 设计理念

本插件的核心设计原则：

1. **真实数据优先** - 所有群成员查询都直接调用 QQ 协议 API，确保不受 LLM 上下文污染
2. **融合胜于重复** - 整合了多个信息类插件的功能，避免功能重复
3. **命令 + LLM 双模式** - 既支持传统命令式操作，也支持自然语言交互
4. **权限分离** - 敏感操作（导出所有群、查看群列表）限制为管理员权限

## 🙏 致谢

本插件融合并改进了以下插件的功能：

- [astrbot_plugin_group_information](https://github.com/Futureppo/astrbot_plugin_group_information) by Futureppo - 群信息查询与 Excel 导出
- [astrbot_plugin_relationship](https://github.com/Zhalslar/astrbot_plugin_relationship) - 好友与群列表管理
- `群成员查询` by 糯米茨 - 群成员信息查询

感谢这些插件作者的创意与贡献！

## 📄 许可证

MIT License

## 👤 作者

**WolfeOvO**

- GitHub: [@WolfeOvO](https://github.com/WolfeOvO)

## 🐛 问题反馈

如遇到问题或有功能建议，请[提交 Issue](https://github.com/WolfeOvO/astrbot_plugin_qqtoolkit/issues)。

---

**注意：** 本插件需要 AstrBot 运行在支持 QQ 协议的平台上（如 aiocqhttp / NapCat）。

