from model.series_point import SeriesPoint


def moving_average(series: list[SeriesPoint], window: int = 5) -> list[SeriesPoint]:
    """
    Klouzavý průměr datové řady.
    Zachovává vzdálenost každého bodu.
    """

    result = []

    for i in range(len(series)):

        start = max(0, i - window + 1)

        subset = [
            p.value
            for p in series[start:i + 1]
            if p.value is not None
        ]

        if subset:
            value = sum(subset) / len(subset)
        else:
            value = None

        result.append(
            SeriesPoint(
                distance=series[i].distance,
                value=value
            )
        )

    return result