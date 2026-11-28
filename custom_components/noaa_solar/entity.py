"""Shared entity definitions for NOAA Solar."""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity import EntityDescription
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import ATTRIBUTION, DEFAULT_NAME, DEVICE_MANUFACTURER, DEVICE_MODEL
from .coordinator import NOAASolarUpdateCoordinator


class NOAASolarEntity(CoordinatorEntity[NOAASolarUpdateCoordinator]):
    """Base NOAA Solar entity."""

    _attr_attribution = ATTRIBUTION
    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: NOAASolarUpdateCoordinator,
        description: EntityDescription,
    ) -> None:
        """Initialize the shared NOAA entity state."""
        super().__init__(coordinator)
        self.entity_description = description
        entry = coordinator.config_entry
        self._attr_unique_id = f"{entry.entry_id}_{description.key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(entry.domain, entry.entry_id)},
            name=entry.title or DEFAULT_NAME,
            manufacturer=DEVICE_MANUFACTURER,
            model=DEVICE_MODEL,
        )
