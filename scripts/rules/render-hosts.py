#!/usr/bin/env python3
"""Draw a factual IPv4 address map from the published eight-host inventory."""

import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT = 2600, 2360
INK, MUTED = '#172b43', '#52657b'
BLUE, GREEN, AMBER = '#2566a4', '#137b68', '#ac6516'
BACKGROUND, WHITE, LINE = '#eef3f8', '#ffffff', '#cfdae5'
FONT_DIR = Path('/usr/share/fonts/truetype/dejavu')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--inventory', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    inventory = json.loads(args.inventory.read_text(encoding='utf-8'))
    hosts = {host['id']: host for host in inventory['hosts']}
    expected = {'ai', 'gate', 'plbox2', 'chrome-magic', 'chaosframe', 'bwbox', 'pws1', 'plbox1'}
    if hosts.keys() != expected:
        raise ValueError('This reviewed layout requires the original eight-host inventory.')
    canvas = Image.new('RGB', (WIDTH, HEIGHT), BACKGROUND)
    draw = ImageDraw.Draw(canvas)

    def font(size, bold=False, mono=False):
        name = 'DejaVuSansMono' if mono else 'DejaVuSans'
        return ImageFont.truetype(str(FONT_DIR / (name + ('-Bold' if bold else '') + '.ttf')), size)

    def text(x, y, value, size=28, color=INK, bold=False, mono=False, max_width=None):
        face = font(size, bold, mono)
        if max_width and draw.textlength(value, font=face) > max_width:
            raise ValueError(f'Text exceeds reviewed layout: {value}')
        draw.text((x, y), value, font=face, fill=color)

    def box(x, y, width, height, color=LINE, fill=WHITE):
        draw.rounded_rectangle((x, y, x + width, y + height), radius=20, fill=fill, outline=color, width=3)

    def wire(points, color, dashed=False):
        if not dashed:
            draw.line(points, fill=color, width=5, joint='curve')
            return
        for start, end in zip(points, points[1:]):
            length = ((end[0] - start[0]) ** 2 + (end[1] - start[1]) ** 2) ** .5
            for distance in range(0, int(length), 22):
                a, b = distance / length, min(distance + 12, length) / length
                draw.line([(start[0] + (end[0]-start[0])*a, start[1] + (end[1]-start[1])*a),
                           (start[0] + (end[0]-start[0])*b, start[1] + (end[1]-start[1])*b)], fill=color, width=4)

    text(70, 48, 'XvX / HTKI  |  Hosts and networks', 58, bold=True)
    text(73, 132, f"IPv4 snapshot: {inventory['updated_at']}  |  Inventory v{inventory['version']}  |  Map v1.1", 27, MUTED)
    wire([(75, 211), (145, 211)], BLUE)
    text(160, 190, 'Verified interface', 26, BLUE)
    wire([(545, 211), (615, 211)], AMBER, True)
    text(630, 190, 'DNS only / identity unverified', 26, AMBER)
    text(1200, 190, 'Lines show address assignment or network membership, not traffic routes.', 25, MUTED)
    for x, label in [(75, 'PUBLIC IPv4 / EXTERNAL'), (740, 'HOSTS'), (1660, 'INTERNAL NETWORK CONTEXT')]:
        text(x, 270, label, 28, bold=True)

    centers = {'ai':410, 'gate':630, 'plbox2':875, 'chrome-magic':1090,
               'chaosframe':1365, 'bwbox':1625, 'pws1':1850, 'plbox1':2040}
    subtitles = {'ai':'HTKI / Eventhacker applications', 'gate':'Infrastructure gateway', 'plbox2':'Xen hypervisor',
                 'chrome-magic':'CM / Charlie Mike  |  flight-test-server', 'chaosframe':'Local development workstation',
                 'bwbox':'Bollwerk local host', 'pws1':'SSH timed out; host not inspected',
                 'plbox1':'Changed SSH host key; identity unverified'}
    for key, y in centers.items():
        host = hosts[key]
        dns = host['verification']['method'].startswith('dns_only')
        color = AMBER if dns else BLUE
        if host['external_ipv4']:
            wire([(590,y), (740,y)], color, dns)
            box(75,y-72,515,144,color)
            text(100,y-52,host['external_ipv4'][0],37,color,bold=True,mono=True,max_width=465)
            text(100,y+13,'DNS answer only' if dns else 'Assigned to host interface',26,MUTED)
        else:
            box(75,y-72,515,144,LINE,fill='#e8edf3')
            text(100,y-47,'External / NAT IP unknown',28,MUTED,bold=True)
            text(100,y+6,'No public IP on observed interfaces',23,MUTED)
        box(740,y-72,665,144,color)
        text(766,y-54,host['name'],38,color,bold=True)
        text(766,y+8,subtitles[key],24,MUTED,max_width=615)

    def network(y, title, first, second, height=144):
        box(1660,y,860,height,GREEN,fill='#f4fbf8')
        text(1687,y+16,title,29,GREEN,bold=True)
        text(1687,y+61,first,30,INK,mono=True)
        text(1687,y+106,second,23,MUTED)

    internal = lambda key: hosts[key]['internal_ipv4']
    if internal('ai'):
        network(338,'AI VPN / tunnel',internal('ai')[0]['address'],'Separate observed tunnel context')
        wire([(1405,410),(1660,410)],GREEN)
    else:
        network(338,'AI internal IPv4','None observed','Latest authenticated host check; container bridges omitted')
    network(558,'Gate VPN',internal('gate')[1]['address'],'Verified Gate VPN interface; no AI assignment inferred')
    wire([(1405,630),(1660,630)],GREEN)

    box(1660,760,860,405,GREEN,fill='#f4fbf8')
    text(1687,778,'PL-Box 2 guest network',30,GREEN,bold=True)
    for y,key,index in [(862,'gate',0),(971,'plbox2',0),(1080,'chrome-magic',0)]:
        text(1687,y,internal(key)[index]['address'],31,mono=True)
        text(2030,y,hosts[key]['name'],28,GREEN,bold=True)
    wire([(1405,630),(1515,630),(1515,883),(1660,883)],GREEN)
    wire([(1405,875),(1475,875),(1475,992),(1660,992)],GREEN)
    wire([(1405,1090),(1440,1090),(1440,1101),(1660,1101)],GREEN)
    text(1687,1130,'CM is a guest on PL-Box 2; NAT/forwarding not inventoried.',22,MUTED)

    network(1222,'ChaosFrame LAN',internal('chaosframe')[0]['address'],'DHCP address')
    network(1388,'ChaosFrame VPN / tunnel',internal('chaosframe')[1]['address'],'Peer: 10.8.0.5  |  inter-tunnel routes not inventoried')
    wire([(1405,1365),(1525,1365),(1525,1294),(1660,1294)],GREEN)
    wire([(1405,1365),(1525,1365),(1525,1460),(1660,1460)],GREEN)
    network(1553,'Bollwerk LAN',internal('bwbox')[0]['address'],'Private LAN; external NAT address unverified')
    wire([(1405,1625),(1660,1625)],GREEN)

    for y in (1850,2040):
        box(1660,y-72,860,144,AMBER,fill='#fff8ed')
        text(1687,y-42,'Internal addresses unknown',31,AMBER,bold=True)
        text(1687,y+10,'DNS alone does not establish a host or network assignment.',24,MUTED)
        wire([(1405,y),(1660,y)],AMBER,True)
    text(102,2127,'PL-Box 1 DNS currently returns the same public IPv4 as AI. This does not prove a separate machine.',27,AMBER)
    draw.line([(75,2192),(2525,2192)],fill=LINE,width=2)
    text(75,2220,'Source: https://htki.de/rules/hosts.json',26,MUTED)
    text(75,2265,'No inferred Internet routes, VPN peer links, firewall rules or NAT mappings. Container bridges and IPv6 are outside this snapshot.',24,MUTED)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    canvas.save(args.output,format='PNG',optimize=True)
    print(f'Created {args.output.name}: {WIDTH} x {HEIGHT} pixels; {len(hosts)} hosts')


if __name__ == '__main__':
    main()
