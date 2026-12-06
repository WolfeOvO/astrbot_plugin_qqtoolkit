from typing import Any, Optional
from astrbot.api import logger
from astrbot.core.platform.sources.aiocqhttp.aiocqhttp_message_event import (
    AiocqhttpMessageEvent,
)
from astrbot.api.event import filter
from .config import PluginConfig
from .utils import get_ats, parse_multi_input


class InfoHandle:
    def __init__(self, config: PluginConfig):
        self.cfg = config
        self._stranger_cache: dict[int, tuple[Any, float]] = {}

    def _get_target_qq(self, event: AiocqhttpMessageEvent, arg: str) -> Optional[int]:
        """解析目标 QQ：支持 @、纯数字、不填(取发送者)"""
        # 1. 先看 @
        ats = get_ats(event)
        if ats:
            return int(ats[0])
        # 2. 再看参数
        if arg and arg.strip().isdigit():
            return int(arg.strip())
        # 3. 默认取发送者
        try:
            return int(event.get_sender_id())
        except Exception:
            return None

    def _get_target_group(self, event: AiocqhttpMessageEvent, arg: str) -> Optional[int]:
        """解析目标群：支持纯数字、不填(取当前群)"""
        if arg and arg.strip().isdigit():
            return int(arg.strip())
        gid = event.get_group_id()
        if gid:
            return int(gid)
        return None

    async def get_self_info(self, event: AiocqhttpMessageEvent):
        """查看自己的 QQ 资料"""
        client = event.bot
        self_id = int(event.get_self_id())
        try:
            info = await client.get_login_info()
            text = (
                f"【个人资料】\n"
                f"QQ: {info.get('user_id', self_id)}\n"
                f"昵称: {info.get('nickname', '未知')}\n"
            )
            yield event.plain_result(text)
        except Exception as e:
            logger.error(f"获取个人资料失败: {e}")
            yield event.plain_result("获取个人资料失败")

    async def get_stranger_info(self, event: AiocqhttpMessageEvent, qq: str = ""):
        """查看陌生人资料"""
        client = event.bot
        target_qq = self._get_target_qq(event, qq)
        if not target_qq:
            yield event.plain_result("用法：陌生人信息 <QQ号> 或 @某人")
            return

        try:
            info = await client.get_stranger_info(user_id=target_qq, no_cache=True)
            text = (
                f"【陌生人资料】\n"
                f"QQ: {info.get('user_id', target_qq)}\n"
                f"昵称: {info.get('nickname', '未知')}\n"
                f"性别: {info.get('sex', '未知')}\n"
                f"年龄: {info.get('age', '未知')}\n"
                f"签名: {info.get('sign', '无')}\n"
                f"等级: {info.get('level', '未知')}\n"
            )
            yield event.plain_result(text)
        except Exception as e:
            logger.error(f"获取陌生人信息失败: {e}")
            yield event.plain_result(f"获取失败：{e}")

    async def get_group_info(self, event: AiocqhttpMessageEvent, group_id: str = ""):
        """查看群详细信息"""
        client = event.bot
        gid = self._get_target_group(event, group_id)
        if not gid:
            yield event.plain_result("用法：群信息 [群号]（群内可省略）")
            return

        try:
            info = await client.get_group_info(group_id=gid, no_cache=True)
            text = (
                f"【群信息】\n"
                f"群号: {info.get('group_id', gid)}\n"
                f"群名: {info.get('group_name', '未知')}\n"
                f"成员数: {info.get('member_count', '未知')}\n"
                f"最大成员数: {info.get('max_member_count', '未知')}\n"
                f"群主: {info.get('owner_id', '未知')}\n"
                f"创建时间: {info.get('create_time', '未知')}\n"
            )
            yield event.plain_result(text)
        except Exception as e:
            logger.error(f"获取群信息失败: {e}")
            yield event.plain_result(f"获取失败：{e}")

    async def get_member_info(self, event: AiocqhttpMessageEvent, target: str = ""):
        """查看群成员详情"""
        client = event.bot
        target_qq = self._get_target_qq(event, target)
        group_id = self._get_target_group(event, "")

        if not target_qq:
            yield event.plain_result("用法：成员信息 <@某人|QQ号> [群号]（群内可省略群号）")
            return
        if not group_id:
            yield event.plain_result("请在群内使用或指定群号")
            return

        try:
            info = await client.get_group_member_info(
                group_id=group_id, user_id=target_qq, no_cache=True
            )
            text = (
                f"【群成员详情】\n"
                f"群: {group_id}\n"
                f"QQ: {info.get('user_id', target_qq)}\n"
                f"昵称: {info.get('nickname', '未知')}\n"
                f"群名片: {info.get('card', '无')}\n"
                f"性别: {info.get('sex', '未知')}\n"
                f"年龄: {info.get('age', '未知')}\n"
                f"等级: {info.get('level', '未知')}\n"
                f"角色: {info.get('role', '成员')}\n"
                f"加群时间: {info.get('join_time', '未知')}\n"
                f"最后发言: {info.get('last_sent_time', '未知')}\n"
                f"专属头衔: {info.get('title', '无')}\n"
                f"头衔过期: {info.get('title_expire_time', '无')}\n"
                f"禁言至: {info.get('shut_up_timestamp', '无')}\n"
                f"不良记录: {info.get('unfriendly', False)}\n"
            )
            yield event.plain_result(text)
        except Exception as e:
            logger.error(f"获取群成员信息失败: {e}")
            yield event.plain_result(f"获取失败：{e}")

    async def get_group_list(self, event: AiocqhttpMessageEvent):
        """查看 Bot 加入的所有群"""
        client = event.bot
        try:
            group_list = await client.get_group_list()
            info = "\n\n".join(
                f"{i + 1}. {g['group_id']}: {g['group_name']} ({g.get('member_count', '?')}人)"
                for i, g in enumerate(group_list)
            )
            text = f"【群列表】共加入 {len(group_list)} 个群：\n\n{info}"
            yield event.plain_result(text)
        except Exception as e:
            logger.error(f"获取群列表失败: {e}")
            yield event.plain_result("获取群列表失败")

    async def get_friend_list(self, event: AiocqhttpMessageEvent):
        """查看 Bot 的所有好友"""
        client = event.bot
        try:
            friend_list = await client.get_friend_list()
            info = "\n\n".join(
                f"{i + 1}. {f['user_id']}: {f.get('nickname', '未知')}"
                for i, f in enumerate(friend_list)
            )
            text = f"【好友列表】共 {len(friend_list)} 位好友：\n{info}"
            yield event.plain_result(text)
        except Exception as e:
            logger.error(f"获取好友列表失败: {e}")
            yield event.plain_result("获取好友列表失败")
