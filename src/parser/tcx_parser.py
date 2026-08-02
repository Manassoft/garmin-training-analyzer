from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional
import xml.etree.ElementTree as ET


@dataclass
class TrackPoint:
    time: datetime
    latitude: Optional[float]
    longitude: Optional[float]
    altitude: Optional[float]
    distance: float
    heart_rate: Optional[int]
    cadence: Optional[int]


class TcxParser:
    NS = {
        "tcx": "http://www.garmin.com/xmlschemas/TrainingCenterDatabase/v2"
    }

    def parse(self, filename: str) -> List[TrackPoint]:
        tree = ET.parse(filename)
        root = tree.getroot()

        points: List[TrackPoint] = []

        for tp in root.findall(".//tcx:Trackpoint", self.NS):

            time_node = tp.find("tcx:Time", self.NS)

            if time_node is None:
                continue

            time = datetime.fromisoformat(
                time_node.text.replace("Z", "+00:00")
            )

            altitude = self._float(tp, "tcx:AltitudeMeters")
            distance = self._float(tp, "tcx:DistanceMeters") or 0.0

            lat = None
            lon = None

            pos = tp.find("tcx:Position", self.NS)

            if pos is not None:
                lat = self._float(pos, "tcx:LatitudeDegrees")
                lon = self._float(pos, "tcx:LongitudeDegrees")

            hr = None

            hr_node = tp.find(
                "tcx:HeartRateBpm/tcx:Value",
                self.NS
            )

            if hr_node is not None:
                hr = int(hr_node.text)

            cadence = None

            cad_node = tp.find("tcx:Cadence", self.NS)

            if cad_node is not None:
                cadence = int(cad_node.text)

            points.append(
                TrackPoint(
                    time=time,
                    latitude=lat,
                    longitude=lon,
                    altitude=altitude,
                    distance=distance,
                    heart_rate=hr,
                    cadence=cadence,
                )
            )

        return points

    def _float(self, node, path):

        child = node.find(path, self.NS)

        if child is None:
            return None

        return float(child.text)