# Git Bash can open a directory, but Python can’t find it at the same path

In the Hermes terminal on Windows, we could use `cd` to enter a directory. When we passed the same path to a Python program, it couldn’t find the directory. Here’s how to check which path format Python recognizes.

Run this test in the same **Git Bash** environment where the command failed. Use a directory on a local Windows drive. You’ll need a Windows installation of Python that you can run with `python`. This test won’t work in PowerShell.

```
pwd
pwd -W
python -I -B -S -c 'from pathlib import Path; import sys; print([Path(p).is_dir() for p in sys.argv[1:]])' "$PWD" "$(pwd -W)"
```

The first command shows the path in Bash format (`/c/…`), the second in Windows format (`C:/…`). The third passes both paths to Python in that order and checks whether each directory exists. We got `[False, True]`: Python recognized only the second path.

If you get the same result, pass `"$(pwd -W)"` to the program or use a relative path after checking your working directory. You need the quotes if the path contains spaces.

Got `[True, True]`? You haven’t reproduced this issue. Check the working directory for the command that failed and verify the filename. Don’t change Git Bash settings at random.
{: .tip}
