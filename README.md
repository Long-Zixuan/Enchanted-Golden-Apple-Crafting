# 附魔金苹果合成与成就（网易版）

基岩版组件 [classic-enchanted-golden-apple-crafting](..) 的网易我的世界移植版。作者：LoongLy。

包名 / 命名空间：`LS_EGAR`

## 主要改动

- **成就检测逻辑**：原版用 `system.runInterval` 每 20 tick 轮询玩家背包；网易版改用事件监听，玩家一获得附魔金苹果就立即触发，不再轮询：
  - `ActorAcquiredItemServerEvent`（拾取、give 等获得物品，服务端）
  - `CraftItemOutputChangeServerEvent`（从工作台等容器拿出合成产物，服务端）
  - `ClientShapedRecipeTriggeredEvent`（玩家合成时，客户端按配方 id 判定后 `NotifyToServer` 通知服务端）
- **成就弹窗**：原版的自定义 JSON UI（`hud_screen.json` + actionbar 触发）改为网易客户端
  `SetPopupNotice` 弹窗（服务端通过自定义事件通知客户端显示）。
- **升级音效**：与弹窗一起由客户端系统监听服务端自定义事件后调用
  `PlayCustomMusic("random.levelup", ...)` 播放。

## 目录结构

```
NE/
├── behavior_pack/             # 行为包
│   ├── manifest.json
│   ├── pack_icon.png
│   ├── entities/              # 网易行为包必需的文件夹（纯脚本 Addon 也要有，可为空）
│   ├── LS_EGARScripts/        # Python 脚本目录（必须以 Scripts 结尾）
│   │   ├── __init__.py
│   │   ├── modMain.py         # 入口（文件名固定）
│   │   ├── serverSystem.py    # 服务端：监听获得物品事件
│   │   └── clientSystem.py    # 客户端：播放升级音效
│   └── netease_recipes/       # 网易版自定义配方目录
│       └── craft_enchanted_golden_apple_with_apple.json
└── resource_pack/             # 资源包
    ├── manifest.json
    ├── pack_icon.png
    └── texts/                 # 语言文件
```

## 备注

- 附魔金苹果物品标识兼容新旧两种写法：`minecraft:enchanted_golden_apple` 与 `minecraft:appleEnchanted`。
- 配方放在网易专用的 `netease_recipes/` 目录下（原版 `recipes/` 在网易版不生效）。
- 原版配方中的 `unlock`（配方书解锁）字段网易版不支持，已移除。
