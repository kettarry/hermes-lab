# Did an existing chat pick up your SOUL.md change?

`SOUL.md` holds the agent’s instructions. If you edit them, `refresh-prompts` asks Hermes to reread them on the next message in the chat. Running the command again queues another refresh request. It won’t tell you whether the first one took effect.<sup><a href="sources.html#ref1">[1]</a></sup>

Use a test chat you opened before the change. Suppose the new rule says the first line should explain why a task failed. In that chat, try the prompt below **before** requesting a refresh and keep the reply. Don’t tell the agent the rule.

<b>FIRST PROMPT</b> Export failed: the folder is read-only. Write a short message to the user.
{: .say}

Run `hermes sessions list` in a terminal and find that same chat. Replace `ID` with the chat’s ID and run this command once:

```
hermes sessions refresh-prompts --session ID --json
```

Send the first prompt again in the same chat. Compare the first lines. If both already gave a reason, you haven’t shown that the behavior changed. Now try this success case.

<b>SECOND PROMPT</b> The export is ready. The file report.csv is in the reports folder. Let the user know.
{: .say}

The second prompt describes a successful export. The reply shouldn’t invent an error.

The replies let you assess behavior, but they can’t tell you exactly which version of the instructions Hermes cached. The help text for version 1.1.3 lists no `--status` flag. We proposed adding one separately.<sup><a href="sources.html#ref1">[1]</a></sup>
