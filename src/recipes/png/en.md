# How to inspect a ComfyUI job without starting a render

You can check the prompt, seed and image dimensions before using a GPU. You’ll need the example files and Python 3.11 or later. You don’t need a ComfyUI server or a second computer.

Download <a href="https://github.com/kettarry/hermes-lab/tree/ffa6334f06fe1addc6039efebf24987bb9fe13fd">Hermes Lab at revision ffa6334f</a>. Run this command from the project root:

```
python -B examples/generate.py.example "A blue cup" --seed 42
```

Our output included `A blue cup`, a random seed of 42 and dimensions of 1024 × 1024. There was no `prompt_id` field. That’s expected: without `--submit`, the client only prints the job description as JSON. Add `--port 0` and the client will report an error before sending anything.<sup><a href="sources.html#ref8">[8]</a></sup>

Return to the original command without `--port 0` and replace `--seed 42` with `--seed 43`. Look for `noise_seed` in the `RandomNoise` node. It should now be 43, while `CLIPTextEncode` still contains `A blue cup`. A JSON document is not a render receipt. This test doesn’t tell you if the model files exist on a server.
