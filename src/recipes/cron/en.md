# How to check whether a scheduled Hermes job ran

No notification this morning? Check whether the job ran before trying to run it again. A repeat can send a second message.

You’ll need an existing scheduled job in Hermes. Run the first two commands in the profile where you created it. Find the job ID in the list and use it in place of `JOB_ID` in the third command. None of these commands reruns the job.

```
hermes cron status
hermes cron list --all
hermes cron runs JOB_ID --limit 2
```

The last two runs of one of our maintenance jobs both showed `completed` and `delivery=nothing sent`. The job ran, but no message went out. Those two fields don’t tell you why. Check the notification rule and the recipient. If there’s no recent run at all, check the schedule first.

## When you can skip the model

The help text for `hermes cron create --help` in version 1.1.3 lists two mutually exclusive modes:

- `--script` with `--no-agent`. The script decides when to send a notification. Its output goes straight to the recipient without involving a model. If there’s no event to report, leave standard output empty.
- `--monitor-script`. Use this if you want an explanation of what changed. Hermes compares the script’s output with the previous output and calls the model if even one byte differs.

We checked the CLI help and two runs of an existing job. We didn’t create a schedule or test message delivery.
{: .intro}
