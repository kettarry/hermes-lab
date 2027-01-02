# Python exited successfully without running a single test

<b>ASK HERMES</b> Show me the command, the number of tests that ran, and the name of the test that covers my case.
{: .say}

<div class="comparison"><div><b class="micro">Direct run</b><div class="silent">No output</div><small>Exit code 0. Python ran the file.</small></div><div><b class="micro">With unittest</b><code>test_errors<br>test_forward<br>test_invalid_submission_response</code><small>Ran 3 tests  ·  OK</small></div></div>

While putting this collection together, we ran one of Hermes Lab’s own test files. Python exited with code 0 and printed nothing. The file contains three tests. Running the file directly calls none of them.<sup><a href="sources.html#ref9">[9]</a></sup>

To repeat the test, you’ll need Bash, Python 3.11 or later, and <a href="https://github.com/kettarry/hermes-lab/tree/ffa6334f06fe1addc6039efebf24987bb9fe13fd">a copy of Hermes Lab at revision ffa6334f</a>. No GPU required. Open a terminal in the project root.

## Run the file directly

```
python -B examples/test_generate.py -v
```

The output is empty. You won’t even see `Ran 0 tests` because the test runner never started.

## Let unittest discover the tests

```
python -B -m unittest discover -s examples -p 'test_generate.py' -v
```

The output now lists `test_errors`, `test_forward`, and `test_invalid_submission_response`, followed by **Ran 3 tests** and **OK**. The last test checks that the client won’t treat an HTTP 200 response as confirmation of a job submission if the response contains an empty ID.<sup><a href="sources.html#ref8">[8]</a></sup><sup><a href="sources.html#ref9">[9]</a></sup>

## Deliberately mistype the filename

```
python -B -m unittest discover -s examples -p 'test_mistyped.py' -v
```

This time, `unittest` ran but found no tests. On Python 3.14.9, we got `Ran 0 tests`, `NO TESTS RAN`, and exit code 5. On other versions, check the test count and names first.

These tests use a stub in place of the real HTTP client. They don’t check whether your computer can generate images.
{: .intro}
