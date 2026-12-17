"""Translate only entire, known caption rows on a COPY of old LCD data."""
from pathlib import Path
from guides import line
import json
mapping=json.loads(Path(__file__).with_name('labels9.json').read_text())
def annotated(raw):
    image=bytearray(raw)
    assert len(image)==768
    for y,inv,old,new in mapping:
        encoded=lambda t:bytes(v^(255 if inv else 0) for v in line(t))
        if image[y*12:y*12+60]==encoded(old):
            image[y*12:y*12+60]=encoded(new)
    return bytes(image)
