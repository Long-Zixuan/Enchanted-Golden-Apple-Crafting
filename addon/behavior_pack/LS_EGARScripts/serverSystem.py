# -*- coding: utf-8 -*-
"""
附魔金苹果合成与成就 —— 服务端逻辑
作者：LoongLy

原基岩版用 system.runInterval 每 20 tick 轮询玩家背包，
网易版改用事件监听，玩家一旦获得附魔金苹果就立即触发成就：

- ActorAcquiredItemServerEvent   ：拾取、give 等方式获得物品（玩家 id 字段为 actor）
- CraftItemOutputChangeServerEvent：从工作台等容器拿出合成产物（玩家 id 字段为 playerId）
- LS_EGAR.onCraftAchievement      ：客户端合成通知（ClientShapedRecipeTriggeredEvent 转服务端）
"""
import mod.server.extraServerApi as serverApi

ServerSystem = serverApi.GetServerSystemCls()

# 附魔金苹果的物品标识（网易版基于基岩版，兼容新旧两种写法）
ITEM_IDS = ("minecraft:enchanted_golden_apple", "minecraft:appleEnchanted")

# 服务端 -> 客户端：显示成就弹窗 + 播放升级音效
EVENT_SHOW_ACHIEVEMENT = "LS_EGAR.showAchievement"
# 客户端 -> 服务端：合成通知
EVENT_CRAFT_ACHIEVEMENT = "LS_EGAR.onCraftAchievement"


class LS_EGARServerSystem(ServerSystem):

    def __init__(self, namespace, systemName):
        ServerSystem.__init__(self, namespace, systemName)
        # 已获得成就的玩家 id，避免重复触发
        self.donePlayers = set()
        self.ListenEvent()

    def ListenEvent(self):
        # 1) 获得物品（拾取、give 等）
        self.ListenForEvent(
            serverApi.GetEngineNamespace(),
            serverApi.GetEngineSystemName(),
            "ActorAcquiredItemServerEvent",
            self,
            self.OnActorAcquiredItem
        )
        # 2) 从容器拿出合成产物（工作台、铁砧、砂轮等）
        self.ListenForEvent(
            serverApi.GetEngineNamespace(),
            serverApi.GetEngineSystemName(),
            "CraftItemOutputChangeServerEvent",
            self,
            self.OnCraftItemOutputChange
        )
        # 3) 客户端合成通知
        self.ListenForEvent(
            "LS_EGAR",
            "LS_EGARClientSystem",
            EVENT_CRAFT_ACHIEVEMENT,
            self,
            self.OnClientCraft
        )

    def OnActorAcquiredItem(self, args):
        itemDict = args.get("itemDict") or {}
        itemName = itemDict.get("newItemName") or itemDict.get("itemName") or ""
        if itemName in ITEM_IDS:
            self.GrantAchievement(args.get("actor", ""))

    def OnCraftItemOutputChange(self, args):
        itemDict = args.get("itemDict") or {}
        itemName = itemDict.get("newItemName") or itemDict.get("itemName") or ""
        if itemName in ITEM_IDS:
            self.GrantAchievement(args.get("playerId", ""))

    def OnClientCraft(self, args):
        # 客户端已通过配方 id 确认是附魔金苹果配方
        self.GrantAchievement(args.get("playerId", ""))

    def GrantAchievement(self, playerId):
        if not playerId or playerId in self.donePlayers:
            return
        self.donePlayers.add(playerId)

        try:
            nameComp = serverApi.GetEngineCompFactory().CreateName(playerId)
            playerName = nameComp.GetName()
            chatMsg = "%s 获得成就「君临天下」" % playerName

            # 1) 聊天栏广播（发给所有在线玩家，失败则至少发给本人）
            targets = [playerId]
            try:
                targets = serverApi.GetPlayerList() or [playerId]
            except Exception:
                pass
            for pid in targets:
                try:
                    msgComp = serverApi.GetEngineCompFactory().CreateMsg(pid)
                    msgComp.NotifyOneMessage(pid, chatMsg)
                except Exception:
                    pass

            # 2) 通知客户端显示成就弹窗 + 播放升级音效
            eventData = self.CreateEventData()
            self.NotifyToClient(playerId, EVENT_SHOW_ACHIEVEMENT, eventData)
        except Exception:
            pass
