from abc import ABC, abstractmethod
from collections.abc import Iterator

from gateway.schemas import StreamChunk, UnifiedRequest, UnifiedResponse


class BaseAdapter(ABC):
    """Every provider adapter implements this same interface.

    call()/stream() are the only things the router/gateway invokes from
    outside; to_provider()/from_provider() are the two translation steps
    each concrete adapter fills in for the non-streaming path.
    """

    @abstractmethod
    def to_provider(self, request: UnifiedRequest) -> dict:
        """Translate a UnifiedRequest into this provider's raw request shape."""
        ...

    @abstractmethod
    def from_provider(self, raw_response) -> UnifiedResponse:
        """Translate this provider's raw response into a UnifiedResponse."""
        ...

    @abstractmethod
    def call(self, request: UnifiedRequest) -> UnifiedResponse:
        """to_provider() -> call the real SDK -> from_provider()."""
        ...

    @abstractmethod
    def stream(self, request: UnifiedRequest) -> Iterator[StreamChunk]:
        """to_provider() -> call the real SDK in streaming mode -> yield a
        StreamChunk per incremental delta."""
        ...
