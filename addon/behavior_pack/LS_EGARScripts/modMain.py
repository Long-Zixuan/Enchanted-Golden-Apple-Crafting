# -*- coding: utf-8 -*-
"""
附魔金苹果合成与成就 —— 网易版 Mod 入口
作者：LoongLy
"""
from mod.common.mod import Mod
import mod.server.extraServerApi as serverApi
import mod.client.extraClientApi as clientApi


@Mod.Binding(name="LS_EGAR", version="1.0.0")
class LS_EGAR(object):

    @Mod.InitServer()
    def serverInit(self):
        serverApi.RegisterSystem(
            "LS_EGAR",
            "LS_EGARServerSystem",
            "LS_EGARScripts.serverSystem.LS_EGARServerSystem"
        )

    @Mod.InitClient()
    def clientInit(self):
        clientApi.RegisterSystem(
            "LS_EGAR",
            "LS_EGARClientSystem",
            "LS_EGARScripts.clientSystem.LS_EGARClientSystem"
        )
