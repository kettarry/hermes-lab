# How to check whether the agent used the right file

Create `sample.txt` with two lines, one product and its price per line. Choose two different prices the agent can’t guess. Leave a typo in the second product name. Attach the file to the chat without pasting its contents.

<b>TASK FOR THE RECIPIENT</b> Use only the sample.txt file you received. Show the second line before and after fixing the typo. Keep the price unchanged. If you can’t access the file, say so. Don’t edit the original.
{: .say}

Compare the “before” line with the file. In the “after” line, check the spelling and the price. This tells you whether the editor worked with the file’s contents, but not how it got access. The messaging channel our agents use has no file access by default. Don’t grant extra permissions for this exercise.

## Optional: compare copies on two computers

An agent on Windows uploaded a file to storage on a Mac and downloaded it again. All three checksums matched: the original, the stored copy and the file downloaded to Windows. The transfer worked. The editor on the Mac might never have opened the file.<sup><a href="sources.html#ref5">[5]</a></sup><sup><a href="sources.html#ref6">[6]</a></sup>

On each computer, open a terminal in the directory containing `sample.txt` and run only the command for that operating system. You’ll get a SHA-256 checksum, a string you can use to compare file contents.

**Windows · PowerShell**

```
(Get-FileHash -Algorithm SHA256 -LiteralPath 'sample.txt').Hash
```

**macOS · Terminal**

```
shasum -a 256 sample.txt
```

Compare the two checksum strings in full, ignoring the filenames. Letter case doesn’t matter. If the checksums differ, check whether the line endings changed, for example. Renaming the file won’t help.

This time we compared the results from PowerShell and `shasum` on the same file in Windows. We tested the transfer between Windows and Mac earlier.
{: .intro}
