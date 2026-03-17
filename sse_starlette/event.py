import io
import re
import json
from typing import Optional, Any, Union


class ServerSentEvent:
    """
    Helper class to format data for Server-Sent Events (SSE).
    """

    _LINE_SEP_EXPR = re.compile(r"\r\n|\r|\n")
    DEFAULT_SEPARATOR = "\r\n"

    def __init__(
        self,
        data: Optional[Any] = None,
        *,
        event: Optional[str] = None,
        id: Optional[str] = None,
        retry: Optional[int] = None,
        comment: Optional[str] = None,
        sep: Optional[str] = None,
    ) -> None:
        self.data = data
        self.event = event
        self.id = id
        self.retry = retry
        self.comment = comment
        self._sep = sep if sep is not None else self.DEFAULT_SEPARATOR

    def encode(self) -> bytes:
        """TODO: Implement this function"""
        lines = []
    
        # Comment field (starts with :)
        if self.comment is not None:
            lines.append(f":{self.comment}")
    
        # Event field
        if self.event is not None:
            lines.append(f"event:{self.event}")
    
        # ID field
        if self.id is not None:
            lines.append(f"id:{self.id}")
    
        # Retry field
        if self.retry is not None:
            lines.append(f"retry:{self.retry}")
    
        # Data field - can be multiple lines
        if self.data is not None:
            data_str = str(self.data)
            # Split by any newline character and prefix each with "data:"
            for line in self._LINE_SEP_EXPR.split(data_str):
                lines.append(f"data:{line}")
    
        # Join all lines with the separator and add an extra separator at the end
        # to create the empty line that terminates the event
        return (self._sep.join(lines) + self._sep).encode('utf-8')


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
                separators=(",", ":"),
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
