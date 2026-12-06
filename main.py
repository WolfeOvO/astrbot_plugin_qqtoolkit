from typing import Any, Dict, List, Optional
import pandas as pd
from datetime import datetime
from io import BytesIO
import base64
from astrbot.api.star import Star, register, Context
from astrbot.core.platform.message_type import MessageType
from astrbot.api import logger
from astrbot.api.event import filter
from astrbot.core.platform.sources.aiocqhttp.aiocqhttp_message_event import (
    AiocqhttpMessageEvent,
)
from astrbot.core.star.filter.permission import PermissionType

from .core.config import PluginConfig
from .core.info import InfoHandle
from .core.export import ExportHandle
from .core.contact import ContactHandle


@register(
    "astrbot_plugin_qqtoolkit",
    "WolfeOvO",
    "QQ 信息工具箱：个人资料、群信息、群成员查询、Excel 导出、联系人推荐",
    "1.0.0",
    "https://github.com/WolfeOvO/astrbot_plugin_qqtoolkit",
)
class QQToolkitPlugin(Star):
    def __init__(self, context: Context, config: Any):
        super().__init__(context)
        self.cfg = PluginConfig(config)
        self.info = InfoHandle(self.cfg)
        self.export = ExportHandle(self.cfg)
        self.contact = ContactHandle(self.cfg)

    # ============== 个人/群/成员信息查询 ==============

    @filter.command("个人资料", alias={"我的资料", "查资料"})
    async def get_self_info(self, event: AiocqhttpMessageEvent):
        """查看自己的 QQ 资料"""
        async for msg in self.info.get_self_info(event):
            yield msg

    @filter.command("陌生人信息", alias={"查陌生人", "陌生人"})
    async def get_stranger_info(self, event: AiocqhttpMessageEvent, qq: str = ""):
        """查看陌生人资料：陌生人信息 <QQ号> 或 @某人"""
        async for msg in self.info.get_stranger_info(event, qq):
            yield msg

    @filter.command("群信息", alias={"查群信息", "群详情"})
    async def get_group_info(self, event: AiocqhttpMessageEvent, group_id: str = ""):
        """查看群详细信息：群信息 [群号]（群内可省略）"""
        async for msg in self.info.get_group_info(event, group_id):
            yield msg

    @filter.command("成员信息", alias={"查成员", "群成员详情"})
    async def get_member_info(self, event: AiocqhttpMessageEvent, target: str = ""):
        """查看群成员详情：成员信息 <@某人|QQ号> [群号]（群内可省略群号）"""
        async for msg in self.info.get_member_info(event, target):
            yield msg

    # ============== 列表查看 ==============

    @filter.permission_type(PermissionType.ADMIN)
    @filter.command("群列表")
    async def get_group_list(self, event: AiocqhttpMessageEvent):
        """查看 Bot 加入的所有群"""
        async for msg in self.info.get_group_list(event):
            yield msg

    @filter.permission_type(PermissionType.ADMIN)
    @filter.command("好友列表")
    async def get_friend_list(self, event: AiocqhttpMessageEvent):
        """查看 Bot 的所有好友"""
        async for msg in self.info.get_friend_list(event):
            yield msg

    # ============== Excel 导出 ==============

    @filter.command("导出群成员", alias={"导出群数据", "群成员导出"})
    async def export_group_members(self, event: AiocqhttpMessageEvent, group_id: str = ""):
        """导出指定群成员到 Excel：导出群成员 [群号]（群内可省略）"""
        async for msg in self.export.export_group(event, group_id):
            yield msg

    @filter.permission_type(PermissionType.ADMIN)
    @filter.command("导出所有群成员", alias={"全量导出", "导出全部群"})
    async def export_all_groups(self, event: AiocqhttpMessageEvent):
        """导出所有群成员到多 Sheet Excel（仅管理员）"""
        async for msg in self.export.export_all_groups(event):
            yield msg

    # ============== 联系人推荐 ==============

    @filter.command("推荐", alias={"名片", "分享联系人"})
    async def share_contact(self, event: AiocqhttpMessageEvent, target: str = ""):
        """推荐/分享联系人：推荐 <@某人|QQ号|群号>"""
        async for msg in self.contact.share(event, target):
            yield msg
