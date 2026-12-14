from aggregator.connectors.base import Connector
from aggregator.connectors.cordis import CordisConnector
from aggregator.connectors.yc import YCConnector
from aggregator.connectors.resume_atlas import ResumeAtlasConnector
from aggregator.connectors.hn import HNConnector

# All connectors, by source name
CONNECTORS: dict[str, type[Connector]] = {
    CordisConnector.name: CordisConnector,
    YCConnector.name: YCConnector,
    ResumeAtlasConnector.name: ResumeAtlasConnector,
    HNConnector.name: HNConnector,
}


# Gives a new connector for the source, e.g. get_connector("cordis")
def get_connector(source: str) -> Connector:
    if source not in CONNECTORS:
        raise ValueError(f"Unknown source: {source}")
    return CONNECTORS[source]()