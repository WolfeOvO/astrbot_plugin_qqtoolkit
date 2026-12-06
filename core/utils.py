from typing import List, Tuple, Set
from astrbot.core.platform.sources.aiocqhttp.aiocqhttp_message_event import (
    AiocqhttpMessageEvent,
)


def get_ats(event: AiocqhttpMessageEvent) -> List[str]:
    """提取消息中的 @ 用户 ID 列表"""
    ats = []
    if hasattr(event, "message_obj") and event.message_obj:
        for seg in event.message_obj.message:
            if seg.type == "at" and seg.data.get("qq") != "all":
                ats.append(str(seg.data["qq"]))
    return ats


def parse_multi_input(raw: str, total: int) -> Tuple[Set[int], Set[str]]:
    """
    解析多目标输入：支持序号、ID、区间（如 1-3）、空格分隔
    返回: (indexes_set, ids_set)
    """
    indexes: Set[int] = set()
    ids: Set[str] = set()

    # 移除命令本身，只保留参数部分
    parts = raw.strip().split()
    if len(parts) <= 1:
        return indexes, ids

    for token in parts[1:]:
        if "-" in token and token.replace("-", "").isdigit():
            # 区间
            try:
                start, end = map(int, token.split("-", 1))
                if start > end:
                    start, end = end, start
                for i in range(start - 1, min(end, total)):
                    if 0 <= i < total:
                        indexes.add(i)
            except ValueError:
                pass
        elif token.isdigit():
            # 可能是序号或 ID
            num = int(token)
            if 1 <= num <= total:
                indexes.add(num - 1)
            else:
                ids.add(token)
        # 忽略非数字 token

    return indexes, ids


async def get_nickname(client, group_id: int, user_id: int) -> str:
    """获取群内昵称"""
    try:
        info = await client.get_group_member_info(group_id=group_id, user_id=user_id)
        return info.get("card") or info.get("nickname", str(user_id))
    except Exception:
        return str(user_id)
