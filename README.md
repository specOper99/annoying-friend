# annoying-friend

## Saved progress

`scripts/progress.gd` keeps best results, pranks found and the day in progress.
In a browser it is stored by `web/shell.html` in localStorage and, on claude.ai,
in the player's private document as well. Elsewhere it is `user://progress.json`.
Changing a level file or the simulation's variables drops a day in progress, but
never the records.
