from datetime import datetime
from typing import Optional
import xml.etree.ElementTree as ET

from model.trackpoint import TrackPoint
from model.workout import Workout


class TcxParser:
    """
    Parser Garmin TCX souborů.
    """

    NS = {
        "tcx": "http://www.garmin.com/xmlschemas/TrainingCenterDatabase/v2",
        "tpx": "http://www.garmin.com/xmlschemas/ActivityExtension/v2",
    }

    def parse(self, filename: str) -> Workout:

        tree = ET.parse(filename)
        root = tree.getroot()

        workout = Workout()

        for tp in root.findall(
            ".//tcx:Trackpoint",
            self.NS
        ):

            point = self._parse_trackpoint(tp)

            if point is not None:
                workout.points.append(point)

        return workout

    # ---------------------------------------------------------

    def _parse_trackpoint(
        self,
        tp
    ) -> Optional[TrackPoint]:

        time_node = tp.find(
            "tcx:Time",
            self.NS
        )

        if time_node is None:
            return None

        time = datetime.fromisoformat(
            time_node.text.replace("Z", "+00:00")
        )

        # -----------------------------------------------------
        # GPS
        # -----------------------------------------------------

        latitude = None
        longitude = None

        position = tp.find(
            "tcx:Position",
            self.NS
        )

        if position is not None:

            latitude = self._float(
                position,
                "tcx:LatitudeDegrees"
            )

            longitude = self._float(
                position,
                "tcx:LongitudeDegrees"
            )

        # -----------------------------------------------------
        # výška
        # -----------------------------------------------------

        altitude = self._float(
            tp,
            "tcx:AltitudeMeters"
        )

        # -----------------------------------------------------
        # vzdálenost
        # -----------------------------------------------------

        distance = self._float(
            tp,
            "tcx:DistanceMeters"
        )

        if distance is None:
            distance = 0.0

        # -----------------------------------------------------
        # tep
        # -----------------------------------------------------

        heart_rate = self._int(
            tp,
            "tcx:HeartRateBpm/tcx:Value"
        )

        # -----------------------------------------------------
        # kadence
        # -----------------------------------------------------

        cadence = self._int(
            tp,
            "tcx:Cadence"
        )

        # -----------------------------------------------------
        # rychlost
        # Garmin Activity Extensions
        # -----------------------------------------------------

        speed = self._float(
            tp,
            "tcx:Extensions/"
            "tpx:TPX/"
            "tpx:Speed"
        )

        # -----------------------------------------------------
        # TrackPoint
        # -----------------------------------------------------

        return TrackPoint(
            time=time,
            latitude=latitude,
            longitude=longitude,
            altitude=altitude,
            distance=distance,
            heart_rate=heart_rate,
            cadence=cadence,
            speed=speed,
        )

    # ---------------------------------------------------------

    def _float(
        self,
        node,
        path
    ) -> Optional[float]:

        child = node.find(
            path,
            self.NS
        )

        if child is None:
            return None

        try:
            return float(child.text)

        except (TypeError, ValueError):
            return None

    # ---------------------------------------------------------

    def _int(
        self,
        node,
        path
    ) -> Optional[int]:

        child = node.find(
            path,
            self.NS
        )

        if child is None:
            return None

        try:
            return int(child.text)

        except (TypeError, ValueError):
            return None