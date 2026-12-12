from aggregator.connectors.base import Connector
from aggregator.connectors.cordis import CordisConnector

# All connectors, by source name
CONNECTORS: dict[str, type[Connector]] = {
    CordisConnector.name: CordisConnector,
}


# Gives a new connector for the source, e.g. get_connector("cordis")
def get_connector(source: str) -> Connector:
    if source not in CONNECTORS:
        raise ValueError(f"Unknown source: {source}")
    return CONNECTORS[source]()