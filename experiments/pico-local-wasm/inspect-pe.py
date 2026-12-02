#!/usr/bin/env python3
"""Read direct/delay PE imports of the explicitly selected Windows runner. MIT.

Static inspection is not execution on clean Windows, does not recursively
resolve Windows DLLs and cannot enumerate arbitrary LoadLibrary calls.
"""
import argparse
import hashlib
import json
from pathlib import Path
import struct

ADDON = 'fs-ext-win32-x64-node-abi137.node'


def inspect(path):
    path = Path(path).resolve()
    data = path.read_bytes()

    def unpack(fmt, offset):
        if offset < 0 or offset + struct.calcsize(fmt) > len(data):
            raise ValueError('PE structure outside file')
        return struct.unpack_from(fmt, data, offset)

    if data[:2] != b'MZ':
        raise ValueError('Missing MZ signature')
    pe, = unpack('<I', 60)
    if data[pe:pe + 4] != b'PE\0\0':
        raise ValueError('Missing PE signature')
    machine, count = unpack('<HH', pe + 4)
    optional_size, = unpack('<H', pe + 20)
    optional = pe + 24
    magic, = unpack('<H', optional)
    if machine != 0x8664 or magic != 0x20b:
        raise ValueError('This spike inspects AMD64 PE32+ only')
    image_base, = unpack('<Q', optional + 24)
    directories, = unpack('<I', optional + 108)
    sections = []
    for i in range(count):
        virtual_size, rva, raw_size, raw = unpack('<IIII', optional + optional_size + i * 40 + 8)
        sections.append((rva, virtual_size, raw_size, raw))

    def offset(rva):
        for start, virtual_size, raw_size, raw in sections:
            if start <= rva < start + max(virtual_size, raw_size):
                result = raw + rva - start
                if rva - start >= raw_size or result >= len(data):
                    raise ValueError('RVA has no file-backed bytes')
                return result
        raise ValueError('RVA outside PE sections')

    def name(rva):
        start = offset(rva)
        end = data.find(b'\0', start, min(start + 1024, len(data)))
        if end < 0:
            raise ValueError('Unterminated PE import name')
        return data[start:end].decode('ascii')

    def imports(directory, width, name_offset, delayed=False):
        if directories <= directory:
            return []
        rva, size = unpack('<II', optional + 112 + directory * 8)
        if not rva:
            return []
        start = offset(rva)
        found = []
        for step in range(min(size // width, 16384)):
            at = start + step * width
            if at + width > len(data):
                raise ValueError('Import descriptor outside file')
            if not any(data[at:at + width]):
                return found
            name_rva, = unpack('<I', at + name_offset)
            if delayed:
                attrs, = unpack('<I', at)
                if not attrs & 1:
                    name_rva -= image_base
            found.append(name(name_rva))
        raise ValueError('Unterminated PE import descriptor list')

    return {'path': str(path), 'bytes': len(data),
            'sha256': hashlib.sha256(data).hexdigest(), 'machine': hex(machine),
            'imports': imports(1, 20, 12), 'delay_imports': imports(13, 32, 4, True)}


def main(args):
    if Path(args.node).name.lower() != 'node.exe' or Path(args.addon).name != ADDON:
        raise ValueError('Select node.exe and the exact Windows x64 Node24 ABI137 addon')
    result = {'node': inspect(args.node), 'addon': inspect(args.addon),
              'scope': 'Direct and delay PE tables only; dynamic loads/transitive DLLs not resolved.',
              'clean_windows_without_vc_redist': 'not verified'}
    encoded = json.dumps(result, indent=2, ensure_ascii=False) + '\n'
    if args.output:
        output = Path(args.output)
        if output.exists():
            raise ValueError('Choose a new output file')
        output.write_text(encoded, encoding='utf-8', newline='\n')
    print(encoded, end='')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--node', required=True)
    parser.add_argument('--addon', required=True)
    parser.add_argument('--output')
    main(parser.parse_args())
