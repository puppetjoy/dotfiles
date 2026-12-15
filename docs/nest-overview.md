# Eagle Sway display

Sway starts `nest-overview.service` for Joy on Eagle. It needs the separately
provisioned Firefox profile in `~/.local/share/nest-overview/firefox` with
its reader certificate. Keep this profile private and dedicated to the kiosk:
it automatically selects its client certificate. Do not copy it into Git.

Close Firefox normally or run `systemctl --user stop nest-overview` to leave
it off until the next session. Use `systemctl --user restart nest-overview`
to reopen it. Firefox opens a local reconnecting screen immediately. It
tries to load Grafana’s icon with the enrolled identity, allowing 15 seconds
per attempt and waiting 10 seconds between attempts. Success replaces the
same tab with the dashboard. A failed navigation that leaves the kiosk
outside the reconnecting screen or a Grafana dashboard for 90 seconds
triggers a restart. Firefox failures retry after 30 seconds.

After five starts in five minutes,
inspect `journalctl --user -u nest-overview`, correct the fault, then run
`systemctl --user reset-failed nest-overview` before restarting. If a loaded
dashboard shows stale panels, check the data source and refresh the page. Normal session
locking and output power policy still apply.
