# AGENTS.md

## Project

Home Assistant custom integration `noaa_solar` ("NOAA Solar", class prefix `NOAASolar`), installed through HACS.
It polls <https://services.swpc.noaa.gov/> for solar-wind and solar-activity sensors and for SUVI 304 / LASCO C3
images, which it stitches into videos under HA's `local` media dir (`<media>/noaa_solar/{images,videos}`).
The Home Assistant version is pinned in `requirements.txt` and `hacs.json`; keep the two equal.

## Commands

- `scripts/setup`: install `requirements.txt` and create `data/media`.
- `scripts/develop`: run Home Assistant on port 8123 with `config/` and this integration.
  Only one instance can run at a time; don't start one while another worker or the developer is using it.
- `scripts/lint`: `ruff check --fix` + `ruff format`, the same checks as the CI lint job.
- Logs: `config/home-assistant.log` (debug level for `custom_components.noaa_solar`).

## Definition of done

- `scripts/lint` is clean.
- New user-facing strings are in both `strings.json` and `translations/en.json`.
- If you changed Python, `manifest.json` or translations and Home Assistant is running, restart it and check the log.
- Do NOT write tests unless asked; there is no test suite.

## Module map

All code is in `custom_components/noaa_solar/`. Data flows one way: `api` → coordinators → entities.

- `api.py`: `NOAASpaceApi`, aiohttp client for the SWPC JSON and image endpoints, plus its error types.
- `coordinator.py`: `NOAASolarUpdateCoordinator` maps API errors to `UpdateFailed`/`ConfigEntryAuthFailed`.
  Subclasses provide the sensor data and `NOAASolarVideoUpdateCoordinator` (frames to disk, periodic video).
- `__init__.py`: builds the coordinators in a dict keyed by name (`mag_field`, `wind_speed`, `activity`,
  `suvi_304`, `lasco_c3`), stores them in `entry.runtime_data` (`data.py`) and holds `async_migrate_entry`.
- `entity.py`: `NOAASolarEntity`, the base for every entity: device info, attribution, unique ID, `has_entity_name`.
- `sensor.py`, `image.py`: a tuple of `EntityDescription`s per platform and one entity class each.
  A description names its coordinator by the dict key above.
- `config_flow.py`: user step only. Entry unique ID is the host; `VERSION` is the entry data version.
- `utils/`: blocking image and video helpers (Pillow, ffmpeg); call them through `hass.async_add_executor_job`.

## Non-obvious rules

- Entity classes inherit `(PlatformEntity, NOAASolarEntity)` in that order.
- Unique IDs are `{entry_id}_{description.key}`.
- Entity names come from `translation_key` and become part of each friendly name and, on new installs, the
  entity ID.
- Changing config entry data means bumping `VERSION` in `config_flow.py` and adding a step to `async_migrate_entry`.
- Ask before any breaking change (unique IDs, entity IDs, names, state or attribute format, config entry data,
  removed options).

## Git

- Use the `conventional-changes` skills for branches, commits and pull requests.
- Commit only when asked, every time. Never push and never offer to push; the developer pushes.
