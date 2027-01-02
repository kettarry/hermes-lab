# How to check whether a skill is available in the right profile

Your editor skips a rule from a skill you’re sure you installed. Check which profile you installed it in. Each Hermes profile has its own settings and list of available skills.

The first command lists profile names. In the remaining commands, replace our two profile names with yours. We use `default` as our main profile and `writer` for the editor. If you use just one profile, check its list. There’s no need to create another.

```
hermes profile list
hermes -p default config path
hermes -p writer config path
hermes -p default skills list --enabled-only
hermes -p writer skills list --enabled-only
```

Don’t publish the full output. It may include personal file paths and project names. In our case, `config path` showed different configuration files. Here are two skills from the lists returned by the final commands:

| Skill | default | writer |
| --- | --- | --- |
| russian-editor | yes | yes |
| delivery-workflow | yes | no |

Our editor needs `russian-editor`. It’s on both lists. Only the agent in charge of the task needs `delivery-workflow`, so nothing breaks if the editor doesn’t have it.

Missing from the enabled list? Check the full list with `hermes -p writer skills list`, substituting your profile name. The skill may simply be disabled.

The list tells you the skill is available. Did the assistant read it? Give it a routine task in a new chat without naming the skill. If you can see the tool call history, check that `SKILL.md` for the right skill was read successfully via `skill_view`. Then check the reply itself to see if the assistant followed the rule.
{: .tip}
