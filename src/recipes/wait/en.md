# A background wait timed out. Is the command still running?

Suppose a build takes ten minutes and you’ve asked Hermes to wait one second. If the process is still running when that second is up, the tool returns `timeout`. Before starting another build, check the first one using the session ID returned by `terminal`, not the OS process ID.

You’ll need Bash and Python 3 with `time.time_ns()`. Hermes needs access to background processes. Send the agent the prompt together with the command.

<b>PROMPT FOR HERMES</b> Run the command below once in the background via terminal and save the session ID returned by terminal, not the OS process ID. Immediately call process_manage with action=wait and timeout=1. If the process is still running, wait for it to finish using the same ID. Show the response to each request, the exit code, and the begin and end lines. Don’t run the command again.
{: .say}

```
python -c 'import time; print("begin",time.time_ns(),flush=True);time.sleep(14);print("end",time.time_ns())'
```

If the process had already finished by the first request, you missed the timeout. That run tells you nothing about what happens during the wait.

Our first check returned `timeout` and `process_running: true`. The second check with the same ID showed `exited` and exit code 0. Python’s own timestamps were about 14 seconds apart. We waited one second, but the command kept running.

For a real build, check whether new lines are appearing in the log. A process can be alive without making progress. Once it finishes, check the exit code and open the file it built.
{: .note}
