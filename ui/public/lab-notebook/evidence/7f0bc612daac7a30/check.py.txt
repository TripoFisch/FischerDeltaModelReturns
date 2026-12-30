"""Offline browser check of geographic positions and the actual ambient canvas."""
import json
import os
from pathlib import Path
import sys

import numpy as np
from playwright.sync_api import sync_playwright
from fdmr_plugins.flooded import ground


def data(web):
    region = Path('regions/sf-bay-delta')
    sample = json.loads((web/'pulse.json').read_bytes())
    pools = sample['g']
    indices = {v['id']: i for i, v in enumerate(pools)}
    water = np.zeros((241, len(pools)))
    for name, block in ground.load(region):
        dx = ground.raster_longitude_m(region, name, block)
        active = np.flatnonzero(np.isfinite(block.bed))
        volumes = np.load(web/(name+'.npy'))
        assert volumes.shape == (241, len(active))
        for j, cell in enumerate(active):
            i = indices[f'{name}:{cell}']
            lon, lat = block.where(int(cell), longitude_m=dx)
            pools[i] = dict(id=pools[i]['id'], lon=lon, lat=lat, points=[[lon, lat]],
                            area_m2=block.dx**2, bottom_m=block.bed[cell], floodplain_cell=True)
            water[:, i] = volumes[:, j]
    frames = [dict(step=int(k), volume=water[int(k)].tolist(), want=want)
              for k, want in sample['steps'].items()]
    return dict(pools=pools, frames=frames)


def check(folder, web):
    origin = 'https://sturgeon.invalid/'
    script = (folder/'draw.js').read_bytes()
    markup = b'<html><body><main style="position:relative;width:1200px;height:900px"></main></body></html>'

    def serve(route):
        url = route.request.url
        if url == origin:
            return route.fulfill(content_type='text/html',body=markup)
        if url == origin+'draw.js':
            return route.fulfill(content_type='text/javascript',body=script)
        return route.abort()
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True, executable_path=os.environ['SHELL_BIN'],
                                     args=['--disable-background-networking', '--host-resolver-rules=MAP * ~NOTFOUND'])
        page = browser.new_page(service_workers='block', viewport={'width':1240,'height':940})
        page.route('**/*', serve)
        page.goto(origin)
        page.add_style_tag(content=Path('ui/public/palette.css').read_text())
        errors = []
        page.on('pageerror',lambda exc:errors.append(str(exc)))
        result = page.evaluate("async input => (await import('./draw.js')).draw(input)", data(web))
        assert not errors
        assert len(result['results']) == 54 and result['ground'] == 3099
        result['browser'] = browser.version
        browser.close()
        return result


if __name__ == '__main__':
    print(json.dumps(check(*map(Path, sys.argv[1:])), indent=2, allow_nan=False))
