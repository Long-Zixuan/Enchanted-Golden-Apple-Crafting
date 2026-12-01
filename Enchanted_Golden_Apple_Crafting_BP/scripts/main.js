import { world, system } from "@minecraft/server";

// 触发成就的物品：附魔金苹果（Enchanted Golden Apple）
const ITEM_ID = "minecraft:enchanted_golden_apple";

// 成就名称与描述（与 Java 版 lang 保持一致：zh_cn → 君临天下）
const ACHIEVEMENT_TITLE = "君临天下";
const ACHIEVEMENT_DESC = "获得附魔金苹果";

// 用于记录“已获得”的动态属性键
const FLAG_KEY = "egac_overlord";

// 每 20 刻（1 秒）检测一次所有玩家的背包
system.runInterval(() => {
  for (const player of world.getAllPlayers()) {
    try {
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

      // 1) 对话栏广播：XXX 获取成就「君临天下」
      world.sendMessage(`§e${player.name}§r 获取成就 §6§l「${ACHIEVEMENT_TITLE}」§r`);

      // 2) 屏幕上方弹出成就标题 + 副标题
      player.onScreenDisplay.setTitle(`§6§l${ACHIEVEMENT_TITLE}`);
      player.onScreenDisplay.updateSubtitle(`§7${ACHIEVEMENT_DESC}`);

      // 3) 播放升级音效
      player.playSound("random.levelup");
    } catch (e) {
      // 单个玩家出错时不影响其他玩家
    }
  }
}, 20);
