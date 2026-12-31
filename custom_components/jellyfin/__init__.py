"""The Jellyfin integration."""

# File modificato rispetto all'integrazione ufficiale di Home Assistant
# da Salvatore Lentini - DomHouse.it (vedi NOTICE)

from typing import Any

from homeassistant.const import CONF_URL
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed, ConfigEntryNotReady
from homeassistant.helpers import (
    config_validation as cv,
    device_registry as dr,
    entity_registry as er,
)
from homeassistant.helpers.typing import ConfigType

from .client_wrapper import CannotConnect, InvalidAuth, create_client, validate_input
from .const import (
    CONF_CLIENT_DEVICE_ID,
    CONF_STABLE_IDS,
    STABLE_IDS_VERSION,
    DEFAULT_NAME,
    DOMAIN,
    LOGGER,
    PLATFORMS,
)
from .coordinator import JellyfinConfigEntry, JellyfinDataUpdateCoordinator
from .services import async_setup_services

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Set up the Jellyfin component."""
    async_setup_services(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: JellyfinConfigEntry) -> None:
    """Set up Jellyfin from a config entry."""
    if CONF_CLIENT_DEVICE_ID not in entry.data:
        entry_data = entry.data.copy()
        entry_data[CONF_CLIENT_DEVICE_ID] = entry.entry_id
        hass.config_entries.async_update_entry(entry, data=entry_data)

    device_id = entry.data[CONF_CLIENT_DEVICE_ID]
    device_name = ascii(hass.config.location_name)

    client = create_client(device_id=device_id, device_name=device_name)

    try:
        user_id, connect_result = await validate_input(hass, dict(entry.data), client)
    except CannotConnect as ex:
        raise ConfigEntryNotReady("Cannot connect to Jellyfin server") from ex
    except InvalidAuth as ex:
        raise ConfigEntryAuthFailed(ex) from ex

    server_info: dict[str, Any] = connect_result["Servers"][0]

    coordinator = JellyfinDataUpdateCoordinator(
        hass, entry, client, server_info, user_id
    )
    await coordinator.async_config_entry_first_refresh()

    device_registry = dr.async_get(hass)
    device_registry.async_get_or_create(
        config_entry_id=entry.entry_id,
        entry_type=dr.DeviceEntryType.SERVICE,
        identifiers={(DOMAIN, coordinator.server_id)},
        manufacturer=DEFAULT_NAME,
        name=coordinator.server_name,
        sw_version=coordinator.server_version,
    )

    if entry.data.get(CONF_STABLE_IDS) != STABLE_IDS_VERSION:
        _async_cleanup_session_entities(hass, entry, coordinator.server_id)

    entry.runtime_data = coordinator
    entry.async_on_unload(client.stop)

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)


async def async_migrate_entry(hass: HomeAssistant, entry: JellyfinConfigEntry) -> None:
    """Migrate an old config entry."""
    if entry.version == 1 and entry.minor_version < 2:
        new_data = {**entry.data, CONF_URL: entry.data[CONF_URL].rstrip("/")}
        hass.config_entries.async_update_entry(entry, data=new_data, minor_version=2)


async def async_unload_entry(hass: HomeAssistant, entry: JellyfinConfigEntry) -> None:
    """Unload a config entry."""
    await hass.config_entries.async_unload_platforms_or_raise(entry, PLATFORMS)


async def async_remove_config_entry_device(
    hass: HomeAssistant,
    config_entry: JellyfinConfigEntry,
    device_entry: dr.AnyDeviceEntry,
) -> bool:
    """Remove device from a config entry."""
    coordinator = config_entry.runtime_data

    return not device_entry.identifiers.intersection(
        (
            (DOMAIN, coordinator.server_id),
            *((DOMAIN, device_id) for device_id in coordinator.device_ids),
        )
    )


def _async_cleanup_session_entities(
    hass: HomeAssistant, entry: JellyfinConfigEntry, server_id: str
) -> None:
    """DomHouse: one-time removal of the old per-session client entities/devices.

    The original integration used the session Id in the unique_id, leaving
    a trail of orphaned media_player/remote entities. They are removed once,
    so the new per-device entities get clean entity_ids (no _2, _3...).
    """
    ent_reg = er.async_get(hass)
    removed = 0
    for entity in er.async_entries_for_config_entry(ent_reg, entry.entry_id):
        if entity.domain in ("media_player", "remote"):
            ent_reg.async_remove(entity.entity_id)
            removed += 1

    dev_reg = dr.async_get(hass)
    for device in list(dr.async_entries_for_config_entry(dev_reg, entry.entry_id)):
        if (DOMAIN, server_id) in device.identifiers:
            continue
        dev_reg.async_remove_device(device.id)

    LOGGER.info("Jellyfin DomHouse: removed %s old per-session client entities", removed)
    hass.config_entries.async_update_entry(
        entry, data={**entry.data, CONF_STABLE_IDS: STABLE_IDS_VERSION}
    )
