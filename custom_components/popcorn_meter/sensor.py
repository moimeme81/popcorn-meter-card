"""Odds sensors."""

from homeassistant.components.sensor import SensorEntity, SensorStateClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import PERCENTAGE
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .coordinator import PopcornCoordinator

NAMES = {"impeachment": "Impeachment odds", "removal": "Removal odds"}


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add one sensor per tracked market."""
    coordinator = entry.runtime_data
    async_add_entities(OddsSensor(coordinator, entry, key) for key in coordinator.tracked)


class OddsSensor(CoordinatorEntity[PopcornCoordinator], SensorEntity):
    """Market odds as a percentage."""

    _attr_native_unit_of_measurement = PERCENTAGE
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_icon = "mdi:popcorn"

    def __init__(
        self, coordinator: PopcornCoordinator, entry: ConfigEntry, key: str
    ) -> None:
        super().__init__(coordinator)
        self._key = key
        if key == "custom":
            self._attr_name = entry.title
            self._attr_unique_id = f"popcorn_meter_{entry.entry_id}"
            return
        if key in entry.data.get("names", {}):
            self._attr_name = entry.data["names"][key]
            self._attr_unique_id = f"popcorn_meter_{entry.entry_id}_{key}"
            return
        self._attr_name = NAMES[key]
        self._attr_unique_id = f"popcorn_meter_{key}"
        # fixed ids, so the card finds them without any setup
        self.entity_id = f"sensor.popcorn_{key}_odds"

    @property
    def native_value(self) -> int | None:
        return self.coordinator.data.get(self._key)

    @property
    def extra_state_attributes(self) -> dict[str, str]:
        outcome = self.coordinator.outcomes.get(self._key)
        return {"outcome": outcome} if outcome else {}

    @property
    def available(self) -> bool:
        return super().available and self.native_value is not None
