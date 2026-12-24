import sys

from aggregator.tasks import sync_source


# Puts one sync job on the etl queue
# Usage: python -m aggregator.enqueue <source> [full]
def main() -> None:
    source = sys.argv[1]
    full = len(sys.argv) > 2 and sys.argv[2] == "full"
    result = sync_source.delay(source, full)
    print(f"Queued sync of {source} (full={full}), job id: {result.id}")


if __name__ == "__main__":
    main()