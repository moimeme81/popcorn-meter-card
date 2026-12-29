"""Odds sensors."""

from homeassistant.components.sensor import SensorEntity, SensorStateClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import PERCENTAGE
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import SERIES
from .coordinator import PopcornCoordinator

NAMES = {"impeachment": "Impeachment odds", "removal": "Removal odds"}


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add one sensor per series."""
    async_add_entities(OddsSensor(entry.runtime_data, key) for key in SERIES)


class OddsSensor(CoordinatorEntity[PopcornCoordinator], SensorEntity):
    """Market odds as a percentage."""

    _attr_native_unit_of_measurement = PERCENTAGE
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_icon = "mdi:popcorn"

    def __init__(self, coordinator: PopcornCoordinator, key: str) -> None:
        super().__init__(coordinator)
        self._key = key
        self._attr_name = NAMES[key]
        self._attr_unique_id = f"popcorn_meter_{key}"
        # fixed ids, so the card finds them without any setup
        self.entity_id = f"sensor.popcorn_{key}_odds"

    @property
    def native_value(self) -> int | None:
        return self.coordinator.data.get(self._key)

    @property
    def available(self) -> bool:
        return super().available and self.native_value is not None
