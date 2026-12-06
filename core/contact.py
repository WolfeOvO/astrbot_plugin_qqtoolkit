import random
from typing import Optional

from astrbot.core.platform.sources.aiocqhttp.aiocqhttp_message_event import (
    AiocqhttpMessageEvent,
)
from .utils import get_ats


class ContactHandle:
    def __init__(self, config):
        self.cfg = config

    @staticmethod
    async def _cqhttp_send(
        event: AiocqhttpMessageEvent, payload: dict
    ) -> Optional[dict]:
        """用 aiocqhttp 发送消息"""
        if event.is_private_chat():
            payload["user_id"] = int(event.get_sender_id())
            action = "send_private_msg"
        else:
            payload["group_id"] = int(event.get_group_id())
            action = "send_group_msg"

        try:
            result = await event.bot.api.call_action(action, **payload)
            event.stop_event()
            return result
        except Exception as e:
            raise Exception(f"发送消息失败: {e}")

    async def _send_contact(
        self, event: AiocqhttpMessageEvent, *, uid: Optional[int] = None, gid: Optional[int] = None
    ) -> bool:
        """发送 QQ / 群名片（二选一）"""
        if uid is not None:
            contact = {"type": "qq", "id": int(uid)}
        elif gid is not None:
            contact = {"type": "group", "id": int(gid)}
        else:
            return False

        payload = {"message": [{"type": "contact", "data": contact}]}
        try:
            await self._cqhttp_send(event, payload)
            return True
        except Exception as e:
            logger.error(f"发送名片失败: {e}")
            return False

    async def _get_random_target(self, client) -> tuple[list[int], list[int]]:
        """当没有目标时，随机补一个"""
        if random.random() < 0.5:
            friend_list = await client.get_friend_list()
            if friend_list:
                return [random.choice(friend_list)["user_id"]], []
        else:
            group_list = await client.get_group_list()
            if group_list:
                return [], [random.choice(group_list)["group_id"]]
        return [], []

    async def share(self, event: AiocqhttpMessageEvent, target: str = ""):
        """推荐/分享联系人：推荐 <@某人|QQ号|群号>"""
        args = target.split() if target else event.message_str.split()[1:]
        gids = [int(arg) for arg in args if arg.isdigit() and len(arg) >= 5]  # 群号通常较长
        uids = [int(uid) for uid in get_ats(event)]
        # 纯数字参数可能是 QQ 或群号，按长度启发式区分
        for arg in args:
            if arg.isdigit() and arg not in [str(u) for u in uids]:
                if len(arg) <= 11:  # QQ 号通常 <= 11 位
                    uids.append(int(arg))
                else:
                    gids.append(int(arg))

        if not uids and not gids:
            uids, gids = await self._get_random_target(client=event.bot)

        sent_any = False
        if uids:
            for uid in uids:
                if await self._send_contact(event, uid=uid):
                    sent_any = True
        if gids:
            for gid in gids:
                if await self._send_contact(event, gid=gid):
                    sent_any = True

        if not sent_any:
            yield event.plain_result("发送失败：未找到有效目标或发送出错")
        else:
            yield event.plain_result("名片已发送")
