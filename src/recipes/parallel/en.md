# When two Hermes commands actually overlapped

We asked Hermes to run two independent commands in one batch. In the foreground, they ran one after the other. In the background, the processes overlapped only in the trial with an eight-second delay.

We didn’t measure how much time this would save on a real task.

<figure class="overlap"><b>Two background commands with an 8-second delay each</b><div class="times" aria-hidden="true"><span>First</span><i></i><span>Second</span><i></i></div><figcaption>The second command started 3.177 s after the first. They ran concurrently for 4.824 s. The bars show rounded runtimes.</figcaption></figure>

| Run mode | Delay per command | Gap between starts | Overlap |
| --- | --- | --- | --- |
| Foreground | 2 s | 4.225 s | 0 s |
| Background | 2 s | 2.403 s | 0 s |
| Foreground | 8 s | 11.607 s | 0 s |
| Background | 8 s | 3.177 s | 4.824 s |

Each row represents one run of the pair. All commands exited with code 0. We measured elapsed time inside each process on the same PC, including the delay. These figures tell us nothing about CPU speed, token usage, or build times.
{: .intro}

## How to repeat the test

You’ll need Bash and Python 3 with `time.time_ns()`. Hermes needs access to the `terminal` tool. Both commands must run on the same computer. Send the prompt and the command below in one message.

<b>PROMPT FOR HERMES</b> Submit two independent terminal calls in one batch without waiting for the first result. Use the command below for the first call. For the second, replace both C1 labels with C2. Run the pair in the foreground first. Once both commands finish, run the pair again with the tool parameter background=true. Save both session IDs returned by terminal, not the OS process IDs. Show the output of each command.
{: .say}

```
python -I -B -S -c 'import time; print("C1",time.time_ns(),flush=True);time.sleep(8);print("C1",time.time_ns())'
```

For each command, the first timestamp marks the start and the second marks the finish. Subtract the later start from the earlier finish. A positive result gives you the overlap in nanoseconds. Divide by a billion to get seconds. Zero or a negative result means the processes didn’t overlap. For a shorter trial, replace `sleep(8)` with `sleep(2)`.

If the commands already overlap in the foreground, you may not need to run them in the background. To measure the speedup on real builds, compare how long it takes to get both outputs. If the builds write to the same directory, give each a separate directory first.
{: .note}
