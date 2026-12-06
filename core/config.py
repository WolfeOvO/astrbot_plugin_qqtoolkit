from __future__ import annotations
from collections.abc import Mapping, MutableMapping
from types import MappingProxyType
from typing import Any, get_type_hints
from typing import Union, get_args, get_origin

from astrbot.api import logger
from astrbot.core.config.astrbot_config import AstrBotConfig
from astrbot.core.star.context import Context


class ConfigNode:
    """
    配置节点, 把 dict 变成强类型对象。

    规则：
    - schema 来自子类类型注解
    - 声明字段：读写，写回底层 dict
    - 未声明字段和下划线字段：仅挂载属性，不写回
    - 支持 ConfigNode 多层嵌套（lazy + cache）
    """

    _SCHEMA_CACHE: dict[type, dict[str, type]] = {}
    _FIELDS_CACHE: dict[type, set[str]] = {}

    @classmethod
    def _schema(cls) -> dict[str, type]:
        return cls._SCHEMA_CACHE.setdefault(cls, get_type_hints(cls))

    @classmethod
    def _fields(cls) -> set[str]:
        return cls._FIELDS_CACHE.setdefault(
            cls,
            {k for k in cls._schema() if not k.startswith("_")},
        )

    @staticmethod
    def _is_optional(tp: type) -> bool:
        if get_origin(tp) is Union:
            return type(None) in get_args(tp)
        # Python 3.10+ UnionType
        try:
            from types import UnionType
            if get_origin(tp) is UnionType:
                return type(None) in get_args(tp)
        except ImportError:
            pass
        return False

    def __init__(self, data: MutableMapping[str, Any]):
        object.__setattr__(self, "_data", data)
        object.__setattr__(self, "_children", {})
        for key, tp in self._schema().items():
            if key.startswith("_"):
                continue
            if key in data:
                continue
            if hasattr(self.__class__, key):
                continue
            if self._is_optional(tp):
                continue
            logger.warning(f"[config:{self.__class__.__name__}] 缺少字段: {key}")

    def __getattr__(self, key: str) -> Any:
        if key in self._fields():
            value = self._data.get(key)
            tp = self._schema().get(key)

            if isinstance(tp, type) and issubclass(tp, ConfigNode):
                children: dict[str, ConfigNode] = self.__dict__["_children"]
                if key not in children:
                    if not isinstance(value, MutableMapping):
                        raise TypeError(
                            f"[config:{self.__class__.__name__}] "
                            f"字段 {key} 期望 dict，实际是 {type(value).__name__}"
                        )
                    children[key] = tp(value)
                return children[key]

            return value

        if key in self.__dict__:
            return self.__dict__[key]

        raise AttributeError(key)

    def __setattr__(self, key: str, value: Any) -> None:
        if key in self._fields():
            self._data[key] = value
            return
        object.__setattr__(self, key, value)

    def raw_data(self) -> Mapping[str, Any]:
        """
        底层配置 dict 的只读视图
        """
        return MappingProxyType(self._data)

    def save_config(self) -> None:
        """
        保存配置到磁盘（仅允许在根节点调用）
        """
        if not isinstance(self._data, AstrBotConfig):
            raise RuntimeError(
                f"{self.__class__.__name__}.save_config() 只能在根配置节点上调用"
            )
        self._data.save_config()


# ====================== 插件自定义配置 ======================


class ExportConfig(ConfigNode):
    """导出相关配置"""
    excel_engine: str = "openpyxl"
    max_sheet_name_len: int = 30
    timestamp_fields: list[str] = [
        "join_time",
        "last_sent_time",
        "title_expire_time",
        "shut_up_timestamp",
    ]
    char_clean_fields: list[str] = ["nickname", "card", "title"]


class InfoConfig(ConfigNode):
    """信息查询相关配置"""
    max_stranger_cache: int = 100
    stranger_cache_ttl: int = 300


class PluginConfig(ConfigNode):
    export: ExportConfig
    info: InfoConfig

    def __init__(self, config: AstrBotConfig):
        super().__init__(config)

        # 管理员 ID（从全局配置获取）
        self.admins_id = self._clean_ids(config.get("admins_id", []))
        self.admin_id = self.admins_id[0] if self.admins_id else None

        self.save_config()

    @staticmethod
    def _clean_ids(ids: list) -> list[str]:
        """过滤并规范化数字 ID"""
        return [str(i) for i in ids if str(i).isdigit()]
