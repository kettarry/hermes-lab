# How to find files Git ignores before deleting a directory

By default, `git status` doesn’t show ignored files. One of them could be the only copy of your work.

Open a terminal in the copy of the project you plan to remove. Keep the output private. Even filenames can contain personal data.

```
git --no-optional-locks status --short --untracked-files=normal
git --no-optional-locks status --short --ignored --untracked-files=normal
git worktree list --porcelain
```

Our first command produced no output. The second, with `--ignored`, showed **10 lines marked `!!`**. That doesn’t necessarily mean ten files. A single line can represent an entire directory. The third command lists Git worktrees. Check the path so you don’t confuse the main worktree with a temporary checkout of a branch. If a directory is marked `!!`, inspect its contents separately.

<b>WHAT TO ASK INSTEAD OF “CLEAN UP”</b> Inspect only. Show me what belongs to the current task, what I can rebuild and where the result is saved. Leave builds, local settings and files of unknown origin alone. Don’t delete or move anything.
{: .say}

Even if the first two commands produce no output, check whether any process is using the directory and whether you have another copy of your work. Don’t delete the directory if a process is using it, if it holds your only copy or if you’re unsure.
