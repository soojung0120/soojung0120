from pathlib import Path
from datetime import date, timedelta
import re
import xml.etree.ElementTree as ET

path = Path('profile-3d-contrib/profile-purple-animate.svg')
NS = 'http://www.w3.org/2000/svg'
ET.register_namespace('', NS)
q = lambda tag: f'{{{NS}}}{tag}'
root = ET.parse(path).getroot()
for child in list(root):
    if child.get('id') == 'garden-custom':
        root.remove(child)
period = re.search(r'(\d{4}-\d{2}-\d{2})\s*/\s*(\d{4}-\d{2}-\d{2})', ' '.join(root.itertext()))
if not period:
    raise ValueError('Date range not found')
start, end = map(date.fromisoformat, period.groups())
if root.get('viewBox') != '0 0 1280 850':
    raise ValueError('Unexpected SVG layout')
# The upstream layout places Sunday at the upper edge of each week.
first_sunday = start - timedelta(days=(start.weekday()+1)%7)
layer = ET.SubElement(root, q('g'), {'id':'garden-custom'})
def add(tag, attrs, parent=layer, text=None):
    node = ET.SubElement(parent, q(tag), {k:str(v) for k,v in attrs.items()})
    node.text = text
    return node
for i in range((end-start).days+1):
    day = start + timedelta(days=i)
    if day.day != 1: continue
    week = (day-first_sunday).days//7
    x = 140 + 20*week + 22
    y = 154.18 + 11.547*week - 17
    label = day.strftime('%b %Y' if day.month == 1 else '%b')
    add('text', {'x':x,'y':y,'fill':'#C5B7D8','font-size':12,'text-anchor':'middle'}, text=label)
# Preserve the language chart; place the legend in unused space above it.
defs = add('defs', {})
grad = add('linearGradient', {'id':'garden-spectrum'}, defs)
for i,c in enumerate(['#40345F','#6950A1','#9671D4','#C5A5EF','#F2D0F0']):
    add('stop', {'offset':f'{25*i}%','stop-color':c}, grad)
add('text', {'x':55,'y':465,'fill':'#C5B7D8','font-size':13}, text='Contribution spectrum')
add('rect', {'x':55,'y':476,'width':190,'height':9,'rx':4,'fill':'url(#garden-spectrum)'})
add('text', {'x':55,'y':501,'fill':'#9F91B5','font-size':11}, text='Less')
add('text', {'x':245,'y':501,'fill':'#9F91B5','font-size':11,'text-anchor':'end'}, text='More')
ET.ElementTree(root).write(path, encoding='utf-8', xml_declaration=True)

