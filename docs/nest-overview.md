# Eagle Sway display

Sway starts `nest-overview.service` for Joy on Eagle. It needs the separately
provisioned Firefox profile in `~/.local/share/nest-overview/firefox` with
its reader certificate. Keep this profile private and dedicated to the kiosk:
it automatically selects its client certificate. Do not copy it into Git.

Close Firefox normally or run `systemctl --user stop nest-overview` to leave
it off until the next session. Use `systemctl --user restart nest-overview`
to reopen it. The service waits for the certificate gateway at startup;
Firefox failures retry after 30 seconds. After five starts in five minutes,
inspect `journalctl --user -u nest-overview`, correct the fault, then run
`systemctl --user reset-failed nest-overview` before restarting. If the page
itself fails after launch, reload it or restart the service. Normal session
locking and output power policy still apply.
