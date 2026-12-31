# Moj Elektro for Home Assistant

This is [borut-s's fork](https://github.com/borut-s/homeassistant-mojelektro) of
[frlequ/homeassistant-mojelektro](https://github.com/frlequ/homeassistant-mojelektro).
The branch for 0.3.0 is under review. It keeps the original `mojelektro` domain.
Install only one copy of this integration.

## Changes in 0.3.0

- Restore registration on Home Assistant 2026.12 and read the manifest once outside the event loop.
- Include the last calendar day of each agreed power period.
- Assign quarter-hour readings to the Slovenian tariff schedule in effect at the start of the interval.
  The [new schedule](https://www.uro.si/w/koliko-omreznine-v-prihajajoci-sezoni-2026) takes effect on 1 January 2027.
- Keep all 24 sensors registered even when some readings are missing.

Related upstream proposals include [#59](https://github.com/frlequ/homeassistant-mojelektro/pull/59),
[#60](https://github.com/frlequ/homeassistant-mojelektro/pull/60),
[#67](https://github.com/frlequ/homeassistant-mojelektro/pull/67) and
[#69](https://github.com/frlequ/homeassistant-mojelektro/pull/69).

This is an updated version of the custom component for integrating electric utility meter data into Home Assistant. It no longer requires a local certificate to access Moj Elektro but utilizes a **new API** service provided by Informatika.si.

![Screenshot of a Moj Electro in Home Assistant using Apex Chart Card.](/assets/energy.jpg)
<sub> *Example of Moj Elektro API using Apex Chart Card. You can find yaml in https://github.com/frlequ/mojelektro-apex-chart </sub> 


> [!NOTE]
> **Note about data:** This integration gathers energy information with a **24-hour delay** because API doesn't provide real-time data. Unfortunately, this delay leads to inaccurate readings, especially between midnight and 6 a.m as data aggregates. The problem lies with Moj Elektro, and there's no way around it.


## Setup API

1. Log in to Mojelektro.si using any available login options.
2. Under `Moj Profil`, find the option to create a token `Kreiraj žeton`. Use unlimited expiration and click  `Create Token.`
4. Copy the newly generated token. You'll need it in the configuration step.
5. Your `meter_id` is `EIMM` number found und `Merilna mesta/merilne točke`


## Installation

Back up Home Assistant before switching versions. For manual review, copy
`custom_components/mojelektro` from the review branch into your Home Assistant
`custom_components` directory and restart Home Assistant. Keep your existing
configuration entry. An update from the original HACS repository can overwrite a manual copy.

Once published, use the fork URL as a HACS custom repository of type Integration.

## Offline tests

In a virtual environment with Python 3.11 or newer, run `python -m pip install aiohttp`
and `python -m unittest discover -s tests -v`.

## Configuration
In Home Assistant
1. Go to Settings > Add integration > search > Moj Elektro
2. Enter credentials:

![Screenshot of a Moj Electro setup in Home Assistant.](/assets/setup.jpg)

> [!NOTE]
> _As for version 0.2.0 there is no need for `configuration.yaml` file edit!_

## Network Tariff Blocks
If you are also searching for current tariff blocks (omrežnina), you can find integration here:

https://github.com/frlequ/home-assistant-network-tariff

and the custom card:

https://github.com/frlequ/network-tariff-card

## Roadmap

- [X] Add energy output sensors
- [X] Add config flow (Home Assistant UI setup)
- [X] Add decimals options for meters
- [X] Add tariff block power
- [X] Add energy consumption by blocks
- [ ] Add option to save to long term statistics
- [X] Multi-language Support
    - [X] English
    - [ ] Slovenian


## Report any issues

Thanks and consider giving me a 🌟 star

<a href="https://www.buymeacoffee.com/frlequ" target="_blank"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me A Coffee" style="height: 60px !important;width: 217px !important;" ></a>
