# -*- coding: utf-8 -*-
"""
附魔金苹果合成与成就 —— 客户端逻辑
作者：LoongLy

- UiInitFinished：注册并创建成就弹窗 HUD（自定义 UI）
- ClientShapedRecipeTriggeredEvent：玩家合成物品时触发，按配方 id 判定后通知服务端
- LS_EGAR.showAchievement：服务端通知后，显示成就弹窗 + 播放升级音效
"""
import time
import mod.client.extraClientApi as clientApi

ClientSystem = clientApi.GetClientSystemCls()

# 附魔金苹果配方的 identifier
RECIPE_ID = "classic_egap_crafting:craft_enchanted_golden_apple_with_apple"

# 服务端 -> 客户端：显示成就弹窗 + 播放升级音效
EVENT_SHOW_ACHIEVEMENT = "LS_EGAR.showAchievement"
# 客户端 -> 服务端：合成通知
EVENT_CRAFT_ACHIEVEMENT = "LS_EGAR.onCraftAchievement"

# 自定义 UI：命名空间 / UI 名 / 界面类路径 / JSON 入口
UI_NAMESPACE = "egac_toast"
UI_NAME = "egac_toast"
UI_NODE = "LS_EGARScripts.CustomUi.EgacToastScreen"
UI_DEF = "egac_toast.main"

# 弹窗显示时长（秒）
TOAST_DURATION = 5.0


class LS_EGARClientSystem(ClientSystem):

    def __init__(self, namespace, systemName):
        ClientSystem.__init__(self, namespace, systemName)
        self.mToastNode = None
        self.mToastEndTime = 0
        self.ListenEvent()

    def ListenEvent(self):
        # 引擎 UI 初始化完成（必须在之后创建界面）
        self.ListenForEvent(
            clientApi.GetEngineNamespace(),
            clientApi.GetEngineSystemName(),
            "UiInitFinished",
            self,
            self.OnUIInitFinished
        )
        # 玩家合成物品（客户端事件，按配方 id 判定）
        self.ListenForEvent(
            clientApi.GetEngineNamespace(),
            clientApi.GetEngineSystemName(),
            "ClientShapedRecipeTriggeredEvent",
            self,
            self.OnShapedRecipe
        )
        # 服务端通知：显示弹窗 + 播放升级音效
        self.ListenForEvent(
            "LS_EGAR",
            "LS_EGARServerSystem",
            EVENT_SHOW_ACHIEVEMENT,
            self,
            self.OnShowAchievement
        )

    def OnUIInitFinished(self, args):
        # 注册自定义 UI（只需一次）
        try:
            clientApi.RegisterUI(UI_NAMESPACE, UI_NAME, UI_NODE, UI_DEF)
        except Exception:
            pass
        # 创建 HUD 界面（isHud=1，不阻挡玩家操作）
        try:
            self.mToastNode = clientApi.CreateUI(UI_NAMESPACE, UI_NAME, {"isHud": 1})
        except Exception:
            self.mToastNode = None
        # 兜底：直接取 ScreenNode 实例
        if not self.mToastNode:
            try:
                self.mToastNode = self.GetUI(UI_NAMESPACE, UI_NAME)
            except Exception:
                self.mToastNode = None

    def Update(self):
        # 弹窗倒计时（每 tick 检查一次，避免 ScreenNode.Update 每帧逻辑）
        if self.mToastEndTime > 0 and time.time() >= self.mToastEndTime:
            self.mToastEndTime = 0
            try:
                if self.mToastNode:
                    self.mToastNode.HideToast()
            except Exception:
                pass

    def OnShapedRecipe(self, args):
        recipeId = args.get("recipeId", "")
        if recipeId != RECIPE_ID:
            return
        # 通知服务端：本玩家合成了附魔金苹果
        eventData = self.CreateEventData()
        eventData["playerId"] = clientApi.GetLocalPlayerId()
        self.NotifyToServer(EVENT_CRAFT_ACHIEVEMENT, eventData)

    def OnShowAchievement(self, args):
        # 升级音效
        try:
            playerId = clientApi.GetLocalPlayerId()
            levelId = clientApi.GetLevelId()
            audioComp = clientApi.GetEngineCompFactory().CreateCustomAudio(levelId)
            audioComp.PlayCustomMusic("random.levelup", (0, 0, 0), 1.0, 1.0, False, playerId)
        except Exception:
            pass
        # 右上角成就弹窗
        try:
            if self.mToastNode:
                self.mToastNode.ShowToast()
                self.mToastEndTime = time.time() + TOAST_DURATION
            else:
                # 兜底：自定义 UI 拿不到时，退回原生弹窗
                gameComp = clientApi.GetEngineCompFactory().CreateGame(clientApi.GetLevelId())
                gameComp.SetPopupNotice("获得附魔金苹果", "君临天下")
        except Exception:
            pass
