# NOTICE

Davis Vantage Weather (ha_int_davis), a Home Assistant integration for Davis Vantage weather stations.

Copyright 2026 trooperthorn

This project is licensed under the GNU General Public License, version 3 only (SPDX identifier: GPL-3.0-only). The full license text is in the `LICENSE` file. Home Assistant installs only the `custom_components/davis_vantage` directory, so that directory carries its own copies of `LICENSE` and of this notice, and the full third-party notices are in `custom_components/davis_vantage/licenses`.

This program is distributed in the hope that it will be useful, but WITHOUT ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the GNU General Public License for more details.

Parts of this project are derived from the works listed below. Each keeps its original copyright notice. trooperthorn modified them in 2026. Each modified Python and YAML file states this in its header; this notice records the modification for the JSON and README files, which carry no header. The images in `assets` and `brand` are unmodified copies.

## PyVantagePro

- License: GNU General Public License, version 3. PyVantagePro grants no "any later version" option, which is why this project is licensed under version 3 only.
- Copyright notice, from the headers of `pyvantagepro/parser.py`, `pyvantagepro/device.py` and `pyvantagepro/utils.py`:

      :copyright: Copyright 2012 Salem Harrache and contributors, see AUTHORS.

  The parser module also states:

      Original Author: Patrick C. McGinty (pyweather@tuxcoder.com)

- AUTHORS: the file lists Salem Harrache as development lead and Lionel Darras for patches and suggestions, and names PyWeather by Patrick C. McGinty as the original basis. See https://github.com/MarcoGos/PyVantagePro/blob/v0.3.28/AUTHORS.rst.
- Project: https://github.com/LionelDarras/PyVantagePro
- Version used: https://github.com/trooperthorn/PyVantagePro at commit 3ff12a6820a25c2458351a16b191da5843e78a63. That fork changed only the README and packaging metadata; its code is identical to https://github.com/MarcoGos/PyVantagePro tag v0.3.28, which includes changes by Marco Gosselink made from 2023 to 2026.
- Derived path: `custom_components/davis_vantage/protocol.py`, which keeps the CRC class and table, the retry decorator, `DataParser`, the LOOP, HILOWS and archive parsers, the date and time packing helpers, and the console command sequence of the `VantagePro2` class.

## PyWeather

- License: GNU General Public License, version 2.0 or, at your option, any higher version, which allows its use under version 3.
- Copyright notice, from `setup.py`:

      (c) 2010 Patrick C. McGinty <pyweather@tuxcoder.com>
      (c) 2005 Christopher Blunck <chris@wxnet.org>

- Project: https://github.com/cmcginty/PyWeather
- Version: commit e2c6b896cc310600c4930fcf0f51edab1932e858, the latest PyWeather commit when PyVantagePro's parser module was written in June 2012.
- Derived path: `custom_components/davis_vantage/protocol.py`, through PyVantagePro: the CRC table, the LOOP and revision B archive record layouts, and the decoding of packed dates and times.

## davis_vantage

- License: MIT. The full notice is in `custom_components/davis_vantage/licenses/MIT-davis_vantage.txt`.
- Copyright notice: `Copyright (c) 2026 MarcoGos`
- Project: https://github.com/MarcoGos/davis_vantage
- Version: imported on 2026-08-17. `utils.py` and the translations match tag v1.8.2 (commit 38779f0dbfbd3d58c055818af45a7592178fbb58, 2026-05-14) most closely.
- Derived paths, all under `custom_components/davis_vantage`: `__init__.py`, `binary_sensor.py`, `client.py`, `config_flow.py`, `const.py`, `coordinator.py`, `sensor.py`, `services.py`, `services.yaml`, `utils.py`, `icons.json`, `strings.json`, `translations/de.json`, `translations/en.json`, `translations/fr.json`, `translations/it.json`, `translations/nl.json`, and the images in `assets` and `brand`. The hardware tables and footnotes in `README.md` follow its README.

## PyLink

- License: BSD-style license with three conditions. The full notice is in `custom_components/davis_vantage/licenses/BSD-PyLink.txt`.
- Copyright notice: `Copyright (c) 2011-2012 by Salem Harrache and contributors.`
- Project: https://github.com/LionelDarras/PyLink. Marco Gosselink merged it into PyVantagePro as `pyvantagepro/link.py`.
- Version: `pyvantagepro/link.py` at the PyVantagePro commit named above.
- Derived path: the `DavisSerialXLink` class in `custom_components/davis_vantage/client.py`, which follows the interface of PyLink's `SerialLink`.

## Davis trademarks

The images in `custom_components/davis_vantage/assets` and `custom_components/davis_vantage/brand` show the Davis logo, which carries a registered trademark symbol. The Davis name and logo are trademarks of Davis Instruments. The images are included only to identify the supported hardware. They are not covered by the GNU General Public License or by any other license above, and no license in this project grants any right in those trademarks.
