"""A cover drawn from a track's own arrangement. See brief.md."""

from __future__ import annotations

from setart.track import TrackCover

from .track import TRACK


class AcidClave(TrackCover):
    name = "acid-clave"
    description = "5:30 at 128 BPM in C minor, cut out of paper."
    track = TRACK


TEMPLATE = AcidClave
