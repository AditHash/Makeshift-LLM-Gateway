from abc import ABC, abstractmethod

from gateway.schemas import UnifiedRequest, UnifiedResponse


class BaseAdapter(ABC):
    """Every provider adapter implements this same interface.

    call() is the only thing the router/gateway invokes from outside;
    to_provider()/from_provider() are the two translation steps each
    concrete adapter fills in.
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
