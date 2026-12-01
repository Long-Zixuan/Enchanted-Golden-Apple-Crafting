import { world, system } from "@minecraft/server";

// 触发成就的物品：附魔金苹果（Enchanted Golden Apple）
const ITEM_ID = "minecraft:enchanted_golden_apple";

// 用于记录“已获得”的动态属性键
const FLAG_KEY = "egac_overlord";

// 右上角弹窗的触发标记（通过 actionbar 传给资源包 UI）
const TOAST_TRIGGER = "egac.toast";

// 弹窗显示时长（单位：秒）
const TOAST_DURATION = 5;

// 记录每个玩家弹窗的剩余秒数
const toastRemaining = new Map();

// 每 20 刻（1 秒）检测一次所有玩家的背包
system.runInterval(() => {
  for (const player of world.getAllPlayers()) {
    try {
      // 弹窗倒计时结束后清除 actionbar
      const remain = toastRemaining.get(player.id);
      if (remain !== undefined) {
        if (remain <= 1) {
          // 到时间了：清除 actionbar，弹窗随之隐藏
          toastRemaining.delete(player.id);
          player.onScreenDisplay.setActionBar("");
        } else {
          toastRemaining.set(player.id, remain - 1);
        }
      }

      // 已经拿过这个成就，跳过
      if (player.getDynamicProperty(FLAG_KEY) === true) {
        continue;
      }

      const inventory = player.getComponent("minecraft:inventory");
      if (!inventory || !inventory.container) {
        continue;
      }

      // 扫描背包 + 快捷栏，看是否拥有附魔金苹果
      let hasItem = false;
      const size = inventory.container.size;
      for (let i = 0; i < size; i++) {
        const item = inventory.container.getItem(i);
        if (item && item.typeId === ITEM_ID) {
          hasItem = true;
          break;
        }
      }
      if (!hasItem) {
        continue;
      }

      // 标记为已获得，避免重复触发
      player.setDynamicProperty(FLAG_KEY, true);

      // 1) 对话栏广播（i18n，按玩家语言显示）
      world.sendMessage({
        translate: "ench_golden_apple_crafting.chat.achievement",
        with: [player.name],
      });

      // 2) 右上角成就弹窗（自定义 UI，见资源包 ui/hud_screen.json）
      player.onScreenDisplay.setActionBar(TOAST_TRIGGER);
      toastRemaining.set(player.id, TOAST_DURATION);

      // 3) 播放升级音效
      player.playSound("random.levelup");
    } catch (e) {
      // 单个玩家出错时不影响其他玩家
    }
  }
}, 20);
