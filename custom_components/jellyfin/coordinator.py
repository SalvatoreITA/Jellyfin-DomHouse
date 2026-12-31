"""Data update coordinator for the Jellyfin integration."""

# File modificato rispetto all'integrazione ufficiale di Home Assistant
# da Salvatore Lentini - DomHouse.it (vedi NOTICE)

from datetime import timedelta
from typing import Any, override

from jellyfin_apiclient_python import JellyfinClient

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator
from homeassistant.util import slugify

from .const import CONF_CLIENT_DEVICE_ID, DOMAIN, LOGGER, USER_APP_NAME


def device_key(session: dict[str, Any]) -> str:
    """Stable key of a client: its device name (DeviceId changes on some apps)."""
    if name := slugify(session.get("DeviceName") or ""):
        return f"name-{name}"
    return session["DeviceId"]


def _session_rank(session: dict[str, Any]) -> tuple[bool, str]:
    """Order sessions of the same device: playing first, then most recent."""
    return ("NowPlayingItem" in session, session.get("LastActivityDate") or "")


type JellyfinConfigEntry = ConfigEntry[JellyfinDataUpdateCoordinator]


class JellyfinDataUpdateCoordinator(DataUpdateCoordinator[dict[str, dict[str, Any]]]):
    """Data update coordinator for the Jellyfin integration."""

    config_entry: JellyfinConfigEntry

    def __init__(
        self,
        hass: HomeAssistant,
        config_entry: JellyfinConfigEntry,
        api_client: JellyfinClient,
        system_info: dict[str, Any],
        user_id: str,
    ) -> None:
        """Initialize the coordinator."""
        super().__init__(
            hass=hass,
            logger=LOGGER,
            config_entry=config_entry,
            name=DOMAIN,
            update_interval=timedelta(seconds=10),
        )
        self.api_client = api_client
        self.server_id: str = system_info["Id"]
        self.server_name: str = system_info["Name"]
        self.server_version: str | None = system_info.get("Version")
        self.client_device_id: str = config_entry.data[CONF_CLIENT_DEVICE_ID]
        self.user_id: str = user_id

        self.session_ids: set[str] = set()
        self.remote_session_ids: set[str] = set()
        self.device_ids: set[str] = set()

    @override
    async def _async_update_data(self) -> dict[str, dict[str, Any]]:
        """Get the latest data from Jellyfin."""
        sessions = await self.hass.async_add_executor_job(
            self.api_client.jellyfin.sessions
        )

        if sessions is None:
            return {}

        # DomHouse: le sessioni sono indicizzate per nome dispositivo e non per
        # session Id (cambia a ogni riconnessione) né per DeviceId (alcune app,
        # es. Jellyfin Android TV su Fire TV, lo rigenerano), così ogni client
        # mantiene sempre la stessa entità e lo stesso dispositivo in HA.
        sessions_by_device: dict[str, dict[str, Any]] = {}
        for session in sessions:
            device_id = session.get("DeviceId")
            if (
                not device_id
                or device_id == self.client_device_id
                or session.get("Client") == USER_APP_NAME
                # Tools like Jellystat report sessions as the server itself
                or device_id == self.server_id
            ):
                continue
            key = device_key(session)
            current = sessions_by_device.get(key)
            if current is None or _session_rank(session) >= _session_rank(current):
                sessions_by_device[key] = session

        self.device_ids = set(sessions_by_device)

        return sessions_by_device
