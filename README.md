# Qwen4 512K on RunPod Serverless

Deploy the verified Qwen4-35B-A3B setup on an A40 using RunPod Serverless flex workers. The shared profile pins the llama.cpp image and configures a 524,288-token context, a vision projector, Q8 KV cache, and MTP speculative decoding.

## What is RunPod Serverless?

RunPod Serverless gives your app an HTTPS URL, called an **endpoint**, for sending requests to the model. RunPod handles those requests with **workers**, each running a copy of the model in a container on a GPU. This profile starts A40 workers on demand and can run up to four at once. [RunPod Serverless overview](https://docs.runpod.io/serverless/overview)

Each worker shuts down after 180 seconds without work, so the endpoint can scale to zero. When a request arrives with no workers running, it waits for one to start and load the model. That wait is a **cold start**. Warm workers can handle new requests with the model already loaded. The network volume keeps the model files available across restarts.

RunPod bills GPU time by the second while workers run, including model loading and the idle timeout. The network volume is billed separately, even when the endpoint has zero workers. [RunPod Serverless pricing](https://docs.runpod.io/serverless/pricing)

## What the launchers do

| Platform | Launcher | Requirement |
| --- | --- | --- |
| Windows | `Deploy-RunPod.ps1` | PowerShell 7 |
| Linux or WSL | `deploy-runpod.py` | Python 3.10 or later |

Both launchers read [runpod-endpoint.json](runpod-endpoint.json), insert your network volume ID, and print the resulting JSON by default. With `-Apply` or `--apply`, they send one authenticated create request to RunPod and print the new endpoint's ID and URLs. Use a secure prompt for the key or set `RUNPOD_API_KEY` in your environment for automation. If RunPod fails to confirm a create request, check your account for the endpoint before retrying.

## Prepare your volume

Create a 50 GB High Performance network volume in `CA-MTL-1`. If you choose a different data center with A40 capacity, set `dataCenterIds` to match your volume.

Put the three pinned model files in `qwen4-35b-a3b/3260a77d6f04ad2a5b227b1915b6a1d148140fad/` on the volume. On Linux, run the following from the repository root. Set `volume_root` to your volume mount. If you use RunPod's S3-compatible access, use a local folder as `volume_root` and upload its `qwen4-35b-a3b/` folder to your volume with the same layout.

```sh
set -eu
bundle_dir="$PWD"
volume_root="/runpod-volume"
model_dir="$volume_root/qwen4-35b-a3b/3260a77d6f04ad2a5b227b1915b6a1d148140fad"
mkdir -p "$model_dir"
cd "$model_dir"
curl --fail --location --retry 3 --continue-at - --output 'Qwen4-35B-A3B-UD-Q4_K_XL-00001-of-00002.gguf' \
  'https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/resolve/3260a77d6f04ad2a5b227b1915b6a1d148140fad/UD-Q4_K_XL/Qwen4-35B-A3B-UD-Q4_K_XL-00001-of-00002.gguf'
curl --fail --location --retry 3 --continue-at - --output 'Qwen4-35B-A3B-UD-Q4_K_XL-00002-of-00002.gguf' \
  'https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/resolve/3260a77d6f04ad2a5b227b1915b6a1d148140fad/UD-Q4_K_XL/Qwen4-35B-A3B-UD-Q4_K_XL-00002-of-00002.gguf'
curl --fail --location --retry 3 --continue-at - --output 'mmproj-BF16.gguf' \
  'https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/resolve/3260a77d6f04ad2a5b227b1915b6a1d148140fad/mmproj-BF16.gguf'
sha256sum --check "$bundle_dir/weights.sha256"
cp "$bundle_dir/verified-manifest.json" "$model_dir/verified-manifest.json"
```

Place `verified-manifest.json` alongside the model files after verifying the hashes. The worker copies the files to local disk before starting llama.cpp.

Run the volume preparation commands in a Linux shell. On Windows, WSL can download and verify the files before you upload them through RunPod's S3-compatible storage interface.

## Preview and deploy

Run the commands from the repository root. Replace `your-volume-id` with the ID of the prepared volume. Inspect the preview before creating your endpoint.

### Windows

```powershell
pwsh -File ./Deploy-RunPod.ps1 -VolumeId your-volume-id
pwsh -File ./Deploy-RunPod.ps1 -VolumeId your-volume-id -Apply
```

### Linux or WSL

```bash
python3 ./deploy-runpod.py --volume-id your-volume-id
python3 ./deploy-runpod.py --volume-id your-volume-id --apply
```

Append `/v1` to the returned `requestUrls.base` for your OpenAI-compatible client. Select model `qwen4-35b-a3b-512k` and set the client context limit to `524288`.

## Adjust the settings

Edit the shared JSON profile to change defaults for both launchers. For a separate configuration file, pass `-ProfilePath ./my-profile.json` on Windows or `--profile ./my-profile.json` on Linux.

| Setting in the profile | Current value | How to adjust it |
| --- | --- | --- |
| `name` | `qwen4-35b-a3b-512k` | Give each deployment a descriptive name. Override with `-Name` on Windows or `--name` on Linux. |
| `dataCenterIds` | `CA-MTL-1` | Match your volume's data center. Override with `-Region` or `--region`. Check GPU availability in that location. |
| `gpu` | One A40 from `AMPERE_48` with RTX A6000 excluded | Select another GPU pool only after confirming the full context, weights, projector, and KV cache fit. |
| `workers.min` | `0` | Keep at zero so flex workers scale down. |
| `workers.max` | `4` | Raise or lower the cap to match simultaneous conversations and your budget. |
| `workers.idleTimeout` | `180` seconds | Increase to retain warm workers and their prompt caches longer. Decrease to reduce idle time. |
| `scaling` | `REQUEST_COUNT`, count `1` | Keep one request per worker for the verified setup. Test overlap after changing scaling. |
| `cmd` with `--ctx-size` and `--parallel` | `524288` and `1` | Keep one slot per worker for the full context. Use the worker cap to scale concurrent conversations. |
| `cmd` with `--cache-type-k` and `--cache-type-v` | `q8_0` for each | Changing KV types affects memory use and may affect output. Recheck long prompts and cache reuse. |
| `cmd` with `--spec-type` and `--spec-draft-n-max` | `draft-mtp` and `2` | Benchmark alternative draft depths on the same workload. The pinned model includes the MTP weights. |
| `cmd` with `--mmproj` | The pinned BF16 vision projector | When changing weights, use the matching projector, update the file names and byte checks in the startup command, and regenerate the manifest and checksums. |

The startup command in `cmd[0]` copies the pinned model files from the volume to the worker's local disk and starts llama.cpp. Preserve the volume mount at `/runpod-volume`, the health check path, and the port together when editing the startup settings.

## Verify before promoting

With zero workers active, send a short image-and-text request and measure time to the first token. Then send two overlapping conversations and confirm that distinct workers generate concurrently in the RunPod logs. Send a follow-up through the same worker and confirm reuse of the prompt prefix. The in-memory cache clears when the worker scales down.

[RunPod Serverless endpoint settings](https://docs.runpod.io/serverless/endpoints/endpoint-configurations) · [RunPod network volumes](https://docs.runpod.io/storage/network-volumes) · [Pinned model files](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/tree/3260a77d6f04ad2a5b227b1915b6a1d148140fad)
