# Qwen4 512K on RunPod Serverless

[![Gorombo](https://img.shields.io/badge/Gorombo-Website-146C5E)](https://gorombo.com/)
[![Hugging Face · Qwen4 weights](https://img.shields.io/badge/Hugging%20Face-Qwen4%20weights-FFD21E?logo=huggingface&logoColor=black)](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/tree/3260a77d6f04ad2a5b227b1915b6a1d148140fad)
[![RunPod Serverless](https://img.shields.io/badge/RunPod-Serverless-6C46D7)](https://docs.runpod.io/serverless/overview)

[About the author](author.md)

We run Qwen4-35B-A3B with the full **524,288-token context** and **vision** at Gorombo. The large context gives a conversation room for a long history, documents, and screenshots. RunPod lets us serve that model on an A40 when we need it and scale the workers to zero when we're done.

This repo shares the profile and launchers you can use with your own RunPod account. The profile pins the model files and llama.cpp image, loads the matching vision projector, and enables Q8 KV cache and MTP speculative decoding.

[GPU scaling](#elastic-horizontal-gpu-scaling) · [Data and privacy](#who-controls-the-data) · [Deployment](#prepare-your-volume) · [Settings](#adjust-the-settings) · [Verification](#verify-your-deployment)

## What is RunPod Serverless?

RunPod Serverless gives your app an HTTPS URL, called an **endpoint**, for sending requests to the model. RunPod handles those requests with **workers**, each running a copy of the model in a container on a GPU. This profile starts A40 workers on demand and can run up to four at once. [RunPod Serverless overview](https://docs.runpod.io/serverless/overview)

Each worker shuts down after 180 seconds without work, so the endpoint can scale to zero. When a request arrives with zero workers, RunPod has to allocate a GPU and start a container that loads the model. That's a **cold start**. The persistent network volume keeps the verified weights and vision projector available between starts. A worker copies them to its local disk during startup. A warm worker already has the model loaded and can reuse the beginning of a previous prompt.

RunPod bills GPU time by the second while workers run, including model loading and the idle timeout. The network volume is billed separately, even when the endpoint has zero workers. [RunPod Serverless pricing](https://docs.runpod.io/serverless/pricing)

## Elastic horizontal GPU scaling

Horizontal scaling adds workers as demand grows. Each worker loads its own copy of Qwen4 on a single A40 and has one conversation slot with the full 524,288-token context and vision. When a second conversation overlaps the first, the endpoint can bring up a second A40 to handle it. The same endpoint URL serves both conversations.

The shared profile sets `REQUEST_COUNT` to one request per worker, with a minimum of zero and a maximum of four workers.

| Demand | What the endpoint can do |
| --- | --- |
| One active conversation | Serve it on one A40. |
| Two overlapping conversations | Run them concurrently on two A40 workers when capacity is available. |
| A burst of requests | Scale out to as many as four workers. |
| No new work for 180 seconds | Scale each idle worker down. GPU charges stop once all workers have scaled down. |

This gives you more capacity for simultaneous conversations while keeping the same context and vision settings on every worker. It also lets the GPU bill follow demand. Each additional worker can have a cold start, and capacity depends on which GPUs are available. A single turn still runs on its assigned GPU, so measure that turn's latency and the endpoint's ability to serve overlapping turns. [RunPod worker scaling](https://docs.runpod.io/serverless/endpoints/endpoint-configurations#worker-scaling) · [Verify overlapping conversations](#verify-your-deployment)

## Who controls the data

We use RunPod to rent the GPU and run the model server ourselves. You deploy the container, endpoint, and volume in your account. You choose what your application sends to the model, which systems can call it, and what the application keeps or sends elsewhere. RunPod operates the physical infrastructure, networking, and its platform services.

### What happens after the first request

Suppose two people contact your support team about the same address. A later search could surface both conversations and associate them. An application could then save that connection, use it in future conversations, or send a summary to a CRM. Each of those actions changes who can learn something from the original conversations.

- **Search.** Choose which records get indexed, where embeddings are computed, and whose records each user or service can search.
- **Memory.** Decide whether to save a transcript, summary, or preference for use in future conversations. Choose who can read it and how long it lasts.
- **Links across people.** Decide whether the application can compare different people's histories and store the relationships it finds. Apply access rules to the linked results as well as the original records.
- **Derived data and onward sharing.** Decide where embeddings, summaries, relationship links, and tool outputs go. An integration that sends one of them to another service creates a copy there.
- **Deletion.** Account for the source, search entries, memories, relationships, exports, and backups. Deleting a conversation removes that copy. A previously shared summary or index entry can still affect what the system finds or does until it is removed too.

### Where the responsibility sits

With a **managed model API**, your application chooses what to send and what it stores itself. The provider operates the model server and sets the service-side rules for access, retention, and processing under the product and terms you choose. [OpenAI API data controls](https://developers.openai.com/api/docs/guides/your-data) · [Anthropic commercial data retention](https://privacy.claude.com/en/articles/7996866-how-long-do-you-store-my-organization-s-data)

With **your model on rented GPUs**, you administer the inference software along with the application that searches, remembers, and shares information. This profile uses the network volume for model files and keeps the working KV cache in the worker. RunPod also collects endpoint logs from workers and documents a 32-day retention period for those logs. Check what your deployment writes there with synthetic requests before sending sensitive data. [RunPod endpoint logs](https://docs.runpod.io/serverless/development/logs)

With **hardware you operate**, you also control the machine, storage, and local network. Every search, memory, or tool service you connect adds its own data path.

### Endpoint access

Use a key with deployment permissions to create the endpoint. Have your application call it over HTTPS with a separate key scoped to that endpoint. Keep the keys in a secret store or server environment. An application with multiple users should enforce its own user and record permissions before it sends data to the model. [RunPod credentials and key permissions](https://docs.runpod.io/get-started/credentials)

If you want help deciding which data your AI systems can use and building those controls into the application, [talk to Gorombo about AI integration](https://gorombo.com/ai-integration).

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

Append `/v1` to the returned `requestUrls.base` for an OpenAI-compatible client. Select model `qwen4-35b-a3b-512k` and set the client context limit to `524288`. The context budget includes input text, image tokens, and room for the generated response.

## Adjust the settings

Edit the shared JSON profile to change defaults for both launchers. For a separate configuration file, pass `-ProfilePath ./my-profile.json` on Windows or `--profile ./my-profile.json` on Linux.

| Setting in the profile | Current value | How to adjust it |
| --- | --- | --- |
| `name` | `qwen4-35b-a3b-512k` | Give each deployment a descriptive name. Override with `-Name` on Windows or `--name` on Linux. |
| `dataCenterIds` | `CA-MTL-1` | Match your volume's data center. Override with `-Region` or `--region`. Check GPU availability in that location. |
| `gpu` | One 48 GB A40 from `AMPERE_48` with RTX A6000 excluded | Select another GPU pool only after confirming the full context, weights, projector, and KV cache fit. |
| `disk` | `60` GB of worker disk | Leave room for the model files copied from your volume and for the container to start. |
| `workers.min` | `0` | Keep at zero so flex workers scale down. |
| `workers.max` | `4` | Raise or lower the cap to match simultaneous conversations and your budget. |
| `workers.idleTimeout` | `180` seconds | Increase to retain warm workers and their prompt caches longer. Decrease to reduce idle time. |
| `scaling` | `REQUEST_COUNT`, count `1` | Scale out for overlapping requests to the single-slot workers. Test overlap when you change this setting. |
| `cmd` with `--ctx-size` and `--parallel` | `524288` and `1` | Keep one slot per worker for the full context. Use the worker cap to scale concurrent conversations. |
| `cmd` with `--cache-type-k` and `--cache-type-v` | `q8_0` for each | Changing KV types affects memory use and may affect output. Recheck long prompts and cache reuse. |
| `cmd` with `--spec-type` and `--spec-draft-n-max` | `draft-mtp` and `2` | The model predicts up to two draft tokens and the main model verifies them. Benchmark alternative draft depths on the same workload. The pinned model includes the MTP weights. |
| `cmd` with `--mmproj` | The pinned BF16 vision projector | When changing weights, use the matching projector, update the file names and byte checks in the startup command, and regenerate the manifest and checksums. |

The startup command in `cmd[0]` copies the pinned model files from the volume to the worker's local disk and starts llama.cpp. Preserve the volume mount at `/runpod-volume`, the health check path, and the port together when editing the startup settings.

## Verify your deployment

Use a synthetic prompt and image so you can inspect the results and logs. Send the request to your endpoint's `/v1/chat/completions` route with `Authorization: Bearer <your-inference-key>` and `Content-Type: application/json`. Replace `YOUR_BASE64_PNG` with the base64 contents of your test image.

```json
{
  "model": "qwen4-35b-a3b-512k",
  "messages": [
    {
      "role": "user",
      "content": [
        {"type": "text", "text": "What shape and color are shown in this image?"},
        {"type": "image_url", "image_url": {"url": "data:image/png;base64,YOUR_BASE64_PNG"}}
      ]
    }
  ],
  "cache_prompt": true,
  "stream": true,
  "stream_options": {"include_usage": true}
}
```

1. **Cold start and vision.** Wait for the endpoint to scale to zero. Send a short image-and-text prompt that asks about something visible in the image. Check that the answer uses the image and record the time from sending the request to the first generated text.
2. **Warm prefix reuse.** Record the `X-Runpod-Worker-Id` response header. Before the idle timeout, send a follow-up with the same model, original messages and image in the same order, and the new message appended. Use `X-Runpod-Worker-Id: strict <worker-id>` to keep this test on the same worker and verify the returned ID. Request usage in the stream with `stream_options.include_usage` and compare `usage.prompt_tokens_details.cached_tokens` with the first request. The cached count should rise on the follow-up. Treat the working cache as disposable after the worker scales down. [RunPod worker affinity](https://docs.runpod.io/serverless/load-balancing/worker-affinity)
3. **Overlapping conversations.** Remove the affinity header for independent conversations. Start a response that will stream long enough for a second worker to start, then send a second conversation while the first is still generating. Confirm that the second produces text before the first finishes and that the response headers show different worker IDs. Use the endpoint's worker timeline to investigate failures to overlap. A worker cap of four gives the endpoint room to scale as GPUs become available.

Record the request size, whether the worker was warm, the time to first text, and the worker ID for each run. Test the longest prompt and images that your own workload needs within the 512K context. A newly seen long prefix takes time to process before generation starts.

In one volume-backed cold test, a short vision request produced its first text in about **58 seconds**. In separate staging checks, a warm image follow-up reused **411,335 cached tokens**, and two independent conversations produced text concurrently on distinct workers with the minimum set to zero. These observations give you examples of what to measure on your own account.

[RunPod Serverless endpoint settings](https://docs.runpod.io/serverless/endpoints/endpoint-configurations) · [RunPod network volumes](https://docs.runpod.io/storage/network-volumes) · [Pinned model files](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/tree/3260a77d6f04ad2a5b227b1915b6a1d148140fad)
