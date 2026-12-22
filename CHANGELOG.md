# Changelog

## 1.0.1b2 (2026-12-22)

- Fixed: when SBM is slow to answer whether the system is switched off for the whole building, a change and its new value wait for that check 5 seconds at most, not up to 30 seconds per request.
- Fixed: when SBM stops accepting the login token before it expires, the integration logs in again. SBM answers such a token with status 500, which the integration took for an outage, so the entities could stay unavailable for up to a day.
- Fixed: when the answer to a change is lost, for example in a timeout, the state is fetched at once. SBM may have taken the change, but until now the old value could stay for 2 minutes.
- Fixed: a firmware version that SBM does not report at a restart or reload no longer clears the known one.
- Fixed: the check for a system switched off for the whole building runs every 10 minutes; it often slipped to 12.
- Fixed: with both outdoor sensors enabled, the outdoor weather is fetched once at startup, not twice.
- Fixed: a broken, far too large number from SBM shows as unknown, and no longer makes every thermostat unavailable. A humidity outside 0–100 %, for example -1 %, shows as unknown too.
- The diagnostics show the last error, and when SBM last answered whether the system is switched off for the whole building.
- When SBM answers the login with an error that the integration does not know, for example for a locked account, the message says so instead of looking like any other outage. The text of SBM stays out of the log.

## 1.0.1b1 (2026-12-22)

- Fixed: when changes follow each other quickly, for example two target temperatures or the System switch off and on, every new value shows at once. Until now the second one could take up to 10 seconds, or 2 minutes when SBM was slow, and toggling the switch meanwhile could send the wrong command.
- Fixed: when SBM does not answer whether the system is switched off for the whole building, changes no longer wait for that check every time; it is tried again a minute later at the earliest.

## 1.0.0 (2026-11-14)

- Fixed: a login answered with status 401 or 403 no longer asks for the password again. SBM refuses a wrong password or username only with status 500, so these come from elsewhere, for example the API gateway; the next poll retries instead.
- Fixed: when the check for a system switched off for the whole building fails, the next poll (2 minutes later) tries again instead of waiting 10 minutes. A failed check at startup no longer shows a switched-off building as on for 10 minutes.
- Fixed: a room name that SBM does not report at a restart or reload no longer renames the device to `Thermostat <id>`; the last known name stays, like at a poll.

## 0.3.0 (2026-11-10)

- New: a condensation risk sensor for every thermostat (disabled by default), the notice on the room card of the SBM Fizikus app: `none`, `high_humidity` ("Magas páratartalom") or `cooling_disabled` ("Hűtés letiltva", condensation is expected).

## 0.2.1 (2026-11-08)

- Fixed: room names changed in SBM update at the next poll without a reload. Custom names in Home Assistant and existing entity IDs are preserved; a missing room name keeps the last known name.
- Fixed: a login response with a missing or invalid token is treated as an API failure instead of invalid credentials. Home Assistant retries automatically instead of asking for the password again.
- Fixed: building API responses are also redacted in error messages, so building addresses stay out of logs when a request fails or returns invalid JSON.

## 0.2.0 (2026-11-07)

- Fixed: a wrong password or username is recognized. SBM refuses a login with status 500, which the integration took for an outage: the setup said it could not connect, and after a password change the entities stayed unavailable without asking for the new password. Now the setup says the username or password is invalid, and Home Assistant asks for the password again. Other failures of SBM still count as an outage.
- Fixed: the dew point is rounded to 0.1 °C (`13.0 °C`, not `13.04477696992492 °C`). SBM sends it with full precision. The values recorded before stay as they are.
- The device of the apartment shows a new firmware version at the next poll, without a reload or restart.
- New: a system switched off for the whole building shows as off. The climate entities and the system mode show `off`, and the System switch is unavailable, like in the SBM Fizikus app. The integration checks it every 10 minutes.
- New: forward and return water temperature and flow rate sensors on the device of the apartment (disabled by default), the values of the "Statisztika" page of the SBM Fizikus app.
- New: a child lock switch for every thermostat (a configuration switch, disabled by default) locks its buttons, like the room card of the SBM Fizikus app.
- When Home Assistant asks for the password again, the username can be changed too, for example after a new email address in the SBM Fizikus app. The account must have access to the apartment. The other apartments of the account get the new login too.

## 0.1.3 (2026-11-07)

- Changed: the entities no longer become unavailable when SBM reports the relay module as disconnected. Like the SBM Fizikus app, the integration now uses only the connection of the thermostats, so a real failure of the relay module does not show in Home Assistant.
- The log says when SBM reports the thermostats as disconnected, and when they are back.

## 0.1.2 (2026-11-05)

- More detailed debug logs: every request to SBM with its answer, status and duration, the parsed state, and the cause of every failed call. The username, the password hash, the token and the address of the building stay out of the log.
- The log now also says, without debug logging, when SBM cannot be reached at startup, when SBM can be reached again, when the relay module and the thermostats are back, and why SBM could not be reached while adding the integration or during a reauthentication.

## 0.1.1 (2026-11-04)

- Fixed: the humidity of the thermostats is shown as a whole number, like SBM reports it (`62 %`, not `62.0 %`), on the humidity sensor and the climate entity. The recorder history is not affected.

## 0.1.0 (2026-11-04)

The first release.

- Set up from the UI with the SBM username and password. Only a hash of the password is stored. When SBM refuses the login, Home Assistant asks for the password again.
- Every apartment of the account can be set up, each as its own entry. When the account has more than one apartment that is not set up yet, the setup asks which one. A new password entered for one apartment updates the other apartments of the account too.
- A climate entity for every thermostat: measured temperature and humidity, target temperature, heating, cooling or off (read only: heating or cooling is set centrally for the building), and whether the thermostat is active.
- A switch on the device of the apartment switches the SBM Fizikus system on and off, like the app. While the system is off, the climate entities show off and stay available.
- Sensors for every thermostat: humidity (enabled by default), dew point, temperature, target temperature and system mode (disabled by default).
- Outdoor temperature and humidity of the building, on the device of the apartment (disabled by default). SBM is asked for them only while one of them is enabled.
- Thermostats added to the apartment later show up at the next poll, without a reload.
- The device of the apartment shows the firmware version that SBM reports.
- Diagnostics, with the username and the password hash removed.
- English and Hungarian translations.
- Requires Home Assistant 2026.11 or newer.
