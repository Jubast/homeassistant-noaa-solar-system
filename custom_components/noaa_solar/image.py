"""Platform for image integration."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from homeassistant.components.image import ImageEntity, ImageEntityDescription
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import LOGGER
from .coordinator import NOAASolarVideoUpdateCoordinator
from .data import NOAASolarConfigEntry
from .entity import NOAASolarEntity
from .utils.image_utils import read_image_bytes_from_disk


@dataclass(frozen=True, kw_only=True)
class NOAASolarImageEntityDescription(ImageEntityDescription):
    """Describes a NOAA Solar image."""

    coordinator: str


IMAGES: tuple[NOAASolarImageEntityDescription, ...] = (
    NOAASolarImageEntityDescription(
        key="suvi_304_image",
        translation_key="suvi_304_image",
        coordinator="suvi_304",
    ),
    NOAASolarImageEntityDescription(
        key="lasco_c3_image",
        translation_key="lasco_c3_image",
        coordinator="lasco_c3",
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: NOAASolarConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Add NOAA Solar Image entities."""
    LOGGER.info("Setup NOAA Space Image Entities")

    coordinators = entry.runtime_data.coordinators
    async_add_entities(
        (NOAASolarImage(hass, coordinators[desc.coordinator], desc) for desc in IMAGES),
        True,
    )


class NOAASolarImage(ImageEntity, NOAASolarEntity):
    """NOAA Solar image showing the latest downloaded frame."""

    _attr_content_type = "image/png"
    coordinator: NOAASolarVideoUpdateCoordinator

    def __init__(
        self,
        hass: HomeAssistant,
        coordinator: NOAASolarVideoUpdateCoordinator,
        description: NOAASolarImageEntityDescription,
    ) -> None:
        """Initialize the NOAA Solar image entity."""
        ImageEntity.__init__(self, hass)
        NOAASolarEntity.__init__(self, coordinator, description)

    @property
    def image_last_updated(self) -> datetime | None:
        """The time when the latest frame was downloaded."""
        if not self.coordinator.data:
            return None
        return self.coordinator.data.get("latest_image_updated")

    async def async_image(self) -> bytes | None:
        """Return bytes of the latest downloaded frame."""
        if not self.coordinator.data:
            return None
        latest = self.coordinator.data.get("latest_image")
        if latest is None:
            return None
        try:
            return await self.hass.async_add_executor_job(
                read_image_bytes_from_disk, latest
            )
        except FileNotFoundError:
            return None
