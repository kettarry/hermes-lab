# Why does a completed Kanban task have a blocked run in its history?

You received a blocked notification, but the task is already marked done. Match the run ID in the notification to the card history before creating another task.

You can try this with our example even if you don’t have a board. The original guide describes a review that stopped the release.<sup><a href="sources.html#ref2">[2]</a></sup> Here’s what we saw in the card’s history. The final status was `done`. Which run was blocked?

| Run ID | Worker connected | Result |
| --- | --- | --- |
| 11 | yes | blocked |
| 14 | yes | completed |

To check your own task, use a board that has a run history. Find its short name with `hermes kanban boards list`. Replace `BOARD` in `hermes kanban --board BOARD list` with that name. Pick a card and use its ID in place of `TASK`.

Run `hermes kanban --board BOARD show TASK --json` for the full history. If you have `jq` in Bash, you can narrow the output down to the status, runs and worker connections:

```
hermes kanban --board BOARD show TASK --json | jq '{
  status: .task.status,
  runs: [.runs[] | {id,outcome}],
  bound: [.events[] | select(.kind=="worker_bound") | .run_id]
}'
```

Look for the run ID from the notification in `runs`. If you can’t find an ID, match the timestamp and event against the full history. The `bound` list shows runs that a worker connected to. A connection doesn’t mean the worker finished the task.

If a new run is already underway, don’t create another card because of an old notification. If the latest run is blocked, read the comment locally with `hermes kanban --board BOARD show TASK`. Keep the task details private. In our case, the next review passed after the fix. To confirm the site was live, we opened it.
