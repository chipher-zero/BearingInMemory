#!/usr/bin/env python3
"""Remove only endpoint-less SLX wire drawings left by native block deletion.

Simulink's conserving-line handle API cannot safely identify these drawings.
Never remove a line containing two or more port endpoints, or edit devices.
Only the explicitly generated inference plant is accepted as a target.
"""
import argparse
from pathlib import Path
import os
import tempfile
from xml.etree import ElementTree as ET
from zipfile import ZipFile


def clean(path):
    path = Path(path).resolve()
    if path.name != 'SKY130_1S1R_InferenceReady.slx':
        raise ValueError('Only the generated inference model may be cleaned')
    count = 0
    fd, temporary = tempfile.mkstemp(prefix='edf_slx_', suffix='.slx', dir=path.parent)
    os.close(fd)
    try:
        with ZipFile(path) as source, ZipFile(temporary, 'w') as target:
            for item in source.infolist():
                payload = source.read(item.filename)
                if item.filename.startswith('simulink/systems/') and item.filename.endswith('.xml'):
                    root = ET.fromstring(payload)
                    for line in list(root.findall('Line')):
                        endpoints = [p.text for p in line.iter('P') if p.get('Name') in ('Src', 'Dst')]
                        if len(endpoints) < 2:
                            root.remove(line)
                            count += 1
                    payload = ET.tostring(root, encoding='utf-8', xml_declaration=True)
                target.writestr(item, payload)
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)
    print(f'Removed {count} orphan wire drawings; device blocks and connected nets retained.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('model', type=Path)
    clean(parser.parse_args().model)
