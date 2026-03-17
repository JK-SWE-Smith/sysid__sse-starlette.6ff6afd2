import io
import re
import json
from typing import Optional, Any, Union


class ServerSentEvent:
    """
    Helper class to format data for Server-Sent Events (SSE).
    """
    _LINE_SEP_EXPR = re.compile('\\r\\n|\\r|\\n')
    DEFAULT_SEPARATOR = '\r\n'

    def __init__(self, data: Optional[Any]=None, *, event: Optional[str]=
        None, id: Optional[str]=None, retry: Optional[int]=None, comment:
        Optional[str]=None, sep: Optional[str]=None) ->None:
        """TODO: Implement this function"""
        self.data = data
        self.event = event
        self.id = id
        self.retry = retry
        self.comment = comment
        self.sep = sep if sep is not None else self.DEFAULT_SEPARATOR

    def encode(self) ->bytes:
        """TODO: Implement this function"""
        lines = []
        
        # Add comment (if any)
        if self.comment is not None:
            for line in self._LINE_SEP_EXPR.split(self.comment):
                lines.append(f":{line}")
        
        # Add event (if any)
        if self.event is not None:
            lines.append(f"event:{self.event}")
        
        # Add id (if any)
        if self.id is not None:
            lines.append(f"id:{self.id}")
        
        # Add retry (if any)
        if self.retry is not None:
            lines.append(f"retry:{self.retry}")
        
        # Add data (if any)
        if self.data is not None:
            for line in self._LINE_SEP_EXPR.split(str(self.data)):
                lines.append(f"data:{line}")
        
        # Join with separator and add final separator
        return (self.sep.join(lines) + self.sep).encode('utf-8')


class JSONServerSentEvent(ServerSentEvent):
    """
    Helper class to format JSON data for Server-Sent Events (SSE).
    """

    def __init__(
        self,
        data: Optional[Any] = None,
        *args,
        **kwargs,
    ) -> None:
        super().__init__(
            json.dumps(
                data,
                ensure_ascii=False,
                allow_nan=False,
                indent=None,
                separators=(", ", ": "),
            )
            if data is not None
            else None,
            *args,
            **kwargs,
        )


def ensure_bytes(data: Union[bytes, dict, ServerSentEvent, Any], sep: str) -> bytes:
    if isinstance(data, bytes):
        return data
    if isinstance(data, ServerSentEvent):
        return data.encode()
    if isinstance(data, dict):
        data["sep"] = sep
        return ServerSentEvent(**data).encode()
    return ServerSentEvent(str(data), sep=sep).encode()
