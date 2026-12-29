"""Set up the default odds, or track any Kalshi market."""

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.helpers.selector import (
    SelectOptionDict,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
)

from .api import (
    KalshiError,
    async_open_markets,
    async_series_title,
    has_outcomes,
    parse_link,
    price,
)
from .const import DOMAIN

LATEST = "latest"
LEADER = "leader"


def label(market: dict[str, Any]) -> str:
    """Odds first, then the outcome, short enough for a phone."""
    text = market.get("yes_sub_title") or market.get("title") or market["ticker"]
    return f"{round(price(market) * 100)}% | {text} (closes {market['close_time'][:10]})"


class PopcornConfigFlow(ConfigFlow, domain=DOMAIN):
    """Add Popcorn Meter."""

    VERSION = 1

    def __init__(self) -> None:
        self._series = ""
        self._within = ""
        self._markets: list[dict[str, Any]] = []

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            link = user_input.get("link", "").strip()
            if not link:
                if any(not e.data for e in self._async_current_entries()):
                    return self.async_abort(reason="already_configured")
                return self.async_create_entry(title="Impeach-o-Meter", data={})
            series, ticker = parse_link(link)
            if not series:
                errors["base"] = "bad_link"
            else:
                try:
                    markets = await async_open_markets(self.hass, series)
                except KalshiError:
                    errors["base"] = "cannot_connect"
                else:
                    self._series = series
                    matching = [m for m in markets if m["ticker"].startswith(ticker)]
                    self._markets = matching or markets
                    self._within = ticker if matching else series
                    if self._markets:
                        return await self.async_step_market()
                    errors["base"] = "no_markets"
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({vol.Optional("link"): str}),
            errors=errors,
        )

    async def async_step_market(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        outcomes = has_outcomes(self._markets)
        if outcomes:
            first = SelectOptionDict(value=LEADER, label="Front-runner (automatic)")
            shown = sorted(self._markets, key=price, reverse=True)
        else:
            first = SelectOptionDict(value=LATEST, label="Latest deadline (automatic)")
            shown = self._markets
        errors: dict[str, str] = {}
        if user_input is not None:
            if chosen := user_input["markets"]:
                return await self._async_create(
                    chosen, user_input.get("name", "").strip()
                )
            errors["base"] = "nothing_selected"
        options = [first] + [
            SelectOptionDict(value=m["ticker"], label=label(m)) for m in shown
        ]
        return self.async_show_form(
            step_id="market",
            data_schema=vol.Schema(
                {
                    vol.Required("markets", default=[first["value"]]): SelectSelector(
                        SelectSelectorConfig(
                            options=options,
                            multiple=True,
                            mode=SelectSelectorMode.DROPDOWN,
                        )
                    ),
                    vol.Optional("name"): str,
                }
            ),
            errors=errors,
        )

    async def _async_create(self, chosen: list[str], name: str) -> ConfigFlowResult:
        """One entry with a sensor per chosen market."""
        await self.async_set_unique_id(f"{self._within}:{','.join(sorted(chosen))}")
        self._abort_if_unique_id_configured()
        title = name or await async_series_title(self.hass, self._series)
        markets = {m["ticker"]: m for m in self._markets}
        names: dict[str, str] = {}
        for ticker in chosen:
            if ticker == LEADER:
                names[ticker] = f"{title} front-runner"
            elif ticker == LATEST:
                names[ticker] = title
            else:
                market = markets[ticker]
                outcome = market.get("yes_sub_title") or ticker
                if len(chosen) > 1:
                    names[ticker] = f"{title} {outcome}"
                else:
                    names[ticker] = name or f"{title} {outcome}"
        return self.async_create_entry(
            title=names[chosen[0]] if len(chosen) == 1 else title,
            data={"series": self._series, "within": self._within, "names": names},
        )
