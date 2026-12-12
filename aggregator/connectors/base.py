from abc import ABC, abstractmethod
from collections.abc import Iterator
from datetime import datetime

from aggregator.schemas import ProfileIn


# The contract that every connector follows
class Connector(ABC):
    # Name of the source, saved in the source column of the profiles
    name: str

    # Gives the profiles of the source one by one
    # since=None means full import, otherwise only profiles changed after that date
    @abstractmethod
    def fetch(self, since: datetime | None = None) -> Iterator[ProfileIn]:
        ...