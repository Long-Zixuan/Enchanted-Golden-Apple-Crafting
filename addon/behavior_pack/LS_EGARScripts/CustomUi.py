# -*- coding: utf-8 -*-
"""
附魔金苹果合成与成就 —— 成就弹窗界面（网易自定义 UI）
作者：LoongLy

HUD 模式：不阻挡玩家操作；显示/隐藏由客户端系统控制，避免在 ScreenNode 里做每帧逻辑。
"""
import mod.client.extraClientApi as clientApi

ScreenNode = clientApi.GetScreenNodeCls()


class EgacToastScreen(ScreenNode):

    def __init__(self, namespace, name, param):
        ScreenNode.__init__(self, namespace, name, param)
        self.mToastPanel = None

    def Create(self):
        # 取到弹窗面板控件，默认隐藏
        self.mToastPanel = self.GetBaseUIControl("/toast_panel")
        if self.mToastPanel:
            self.mToastPanel.SetVisible(False)

    def ShowToast(self):
        if self.mToastPanel:
            self.mToastPanel.SetVisible(True)

    def HideToast(self):
        if self.mToastPanel:
            self.mToastPanel.SetVisible(False)
