"""Platform for sensor integration."""

from __future__ import annotations

from dataclasses import dataclass

from homeassistant.components.sensor import (
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import LOGGER
from .data import NOAASolarConfigEntry
from .entity import NOAASolarEntity


@dataclass(frozen=True, kw_only=True)
class NOAASolarSensorEntityDescription(SensorEntityDescription):
    """Describes a NOAA Solar sensor."""

    coordinator: str
    data_key: str


SENSORS: tuple[NOAASolarSensorEntityDescription, ...] = (
    NOAASolarSensorEntityDescription(
        key="mag_field_bt",
        translation_key="mag_field_bt",
        coordinator="mag_field",
        data_key="Bt",
        native_unit_of_measurement="nT",
        state_class=SensorStateClass.MEASUREMENT,
    ),
    NOAASolarSensorEntityDescription(
        key="mag_field_bz",
        translation_key="mag_field_bz",
        coordinator="mag_field",
        data_key="Bz",
        native_unit_of_measurement="nT",
        state_class=SensorStateClass.MEASUREMENT,
    ),
    NOAASolarSensorEntityDescription(
        key="wind_speed",
        translation_key="wind_speed",
        coordinator="wind_speed",
        data_key="WindSpeed",
        native_unit_of_measurement="km/s",
        state_class=SensorStateClass.MEASUREMENT,
    ),
    NOAASolarSensorEntityDescription(
        key="activity_flux",
        translation_key="activity_flux",
        coordinator="activity",
        data_key="Flux",
        native_unit_of_measurement="sfu",
        state_class=SensorStateClass.MEASUREMENT,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,  # noqa: ARG001
    entry: NOAASolarConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Add NOAA Solar Sensor entities."""
    LOGGER.info("Setup NOAA Space Sensor Entities")

    coordinators = entry.runtime_data.coordinators
    async_add_entities(
        (NOAASolarSensor(coordinators[desc.coordinator], desc) for desc in SENSORS),
        True,
    )


class NOAASolarSensor(SensorEntity, NOAASolarEntity):
    """NOAA Solar sensor reading one value from its coordinator."""

    entity_description: NOAASolarSensorEntityDescription

    @property
    def native_value(self) -> float | None:
        """Return the state of the sensor."""
        return self.coordinator.data.get(self.entity_description.data_key)
