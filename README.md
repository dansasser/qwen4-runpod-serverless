# Qwen4 512K on RunPod Serverless

![Gorombo’s Qwen4 512K on RunPod Serverless, with the Qwen mascot and GPU workers scaling from zero to four and back to zero](https://repository-images.githubusercontent.com/1492120547/4745767f-d2b9-4ccb-97d2-a946dd6070d6)

[![Gorombo](https://img.shields.io/badge/Gorombo-Website-146C5E)](https://gorombo.com/)
[![Hugging Face · Qwen4 weights](https://img.shields.io/badge/Hugging%20Face-Qwen4%20weights-FFD21E?logo=huggingface&logoColor=black)](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/tree/3260a77d6f04ad2a5b227b1915b6a1d148140fad)
[![RunPod Serverless](https://img.shields.io/badge/RunPod-Serverless-6C46D7)](https://docs.runpod.io/serverless/overview)

[About the author](author.md)

At [Gorombo](https://gorombo.com/), we run Qwen4-35B-A3B with a **524,288-token context window** and **vision**. We can work with long conversations, documents and screenshots, handle overlapping requests and let the GPUs scale to zero when we're done.

This guide shares our [working profile](runpod-endpoint.json) and launchers for Windows and Linux. **You can choose a different GPU.** We'll show you how we weighed model size, local availability, response time and cost, and which settings to change for your workload.

[Choose a GPU](#choosing-a-gpu) · [GPU scaling](#elastic-horizontal-gpu-scaling) · [Data and privacy](#who-controls-the-data) · [Customize](#adjust-the-settings) · [Deploy](#prepare-your-volume) · [Verify](#verify-your-deployment)

## What is RunPod Serverless?

Your app sends requests to one HTTPS URL, called an **endpoint**. RunPod allocates **workers** to handle them. Each worker in this setup runs a copy of Qwen4 in a container on one GPU. Our endpoint uses flex workers, so it can stay configured with zero GPUs running between sessions. [RunPod Serverless overview](https://docs.runpod.io/serverless/overview)

A request that arrives at zero workers has to wait for GPU allocation, container startup and model loading. That's a **cold start**. We keep the weights and vision projector on a persistent network volume so a new worker can copy them locally instead of downloading them from Hugging Face each time. A **warm worker** already has the model loaded and may also have the beginning of your conversation cached.

RunPod bills worker time by the second, including startup and the idle timeout. The network volume is billed separately, even at zero workers. [Serverless billing](https://docs.runpod.io/serverless/pricing)

## Choosing a GPU

We start with the work the model needs to do. A GPU that handles one short chat quickly might leave you waiting on a long document or a second conversation.

1. **Define a useful result.** Pick a typical request, your longest realistic request with images and two conversations that overlap. Decide how long you can wait for the first text and how fast the answer needs to stream.
2. **Check memory with the actual weights.** Our two quantized weight files total about 36.24 GB on disk. The vision projector adds 0.90 GB. The amount of GPU memory (VRAM) you need also depends on how much of the model you keep on the CPU, the context length, the attention cache and working buffers. Measure peak VRAM while running your longest request.
3. **Check supply before choosing storage.** Capacity varies by region, data center and time of day. These launchers attach one network volume, which limits workers to that volume's data center. Check whether you can get a second GPU there during busy hours. A card available elsewhere in the same region won't help that endpoint. [Network volume placement](https://docs.runpod.io/storage/network-volumes#attach-multiple-volumes)
4. **Compare cost per completed job.** Run the same workload on each candidate. Add up billed seconds across all workers at their respective rates, then divide the cost by completed jobs. Track failed starts and waits alongside cost. A higher rate can pay off if it saves enough billed time.

### Why we chose the A40

The **48 GB A40** handled our model and 512K vision workload with the memory settings below. We chose it because we could get workers in Montréal (`CA-MTL-1`) when we needed them and the generation speed justified the price for our workload. In a data center where that card is scarce, we'd make the comparison again.

In December 2026, [RunPod's Serverless pricing](https://www.runpod.io/pricing) listed the A40 tier at about **$1.22 per worker-hour**. Ten billed minutes on one worker cost about $0.20 in GPU time. Two workers running for those same ten minutes cost about $0.41. Check current rates and budget separately for storage.

Here are individual results from our earlier A40 tests with 512K context configured. The short and long prompts ran on the same worker. The cached follow-up came from a separate run.

| Request | Input tokens | Cached input tokens | Time to first token | Output tokens | Generation speed |
| --- | ---: | ---: | ---: | ---: | ---: |
| Short code generation | 59 | 0 | 0.41 s | 192 | 150.1 tokens/s |
| Follow-up with a cached prefix | 14,232 | 14,228 | 0.64 s | 120 | 110.5 tokens/s |
| Long text prompt | 470,832 | 13 | 249.8 s | 192 | 39.5 tokens/s |

**Generation speed** in tokens per second (TPS) tells you how quickly the answer streams once it starts. **Time to first token** includes any startup wait and the time to process the input, called *prefill*. In the last run, prefill alone took about 249 seconds. The worker was already warm, so faster startup wouldn't have solved that delay. These measurements predate the volume-backed startup described below.

### Other GPUs and fallback options

These are examples of [RunPod GPU pools](https://docs.runpod.io/sdk/configuration/gpu-types#gpu-pools). We measured the A40 above. Treat the other cards as candidates to test with your workload.

| GPU | Pool in `gpu.pools` | When to consider it |
| --- | --- | --- |
| A40 or RTX A6000 (48 GB) | `AMPERE_48` | Allow either card if both meet your needs and local supply varies. Our profile explicitly excludes the RTX A6000. |
| L40S (48 GB) | `ADA_48_PRO` | Compare response time at the same memory size. This pool also includes the L40 and RTX 6000 Ada. |
| A100 (80 GB) | `AMPERE_80` | Test whether the extra VRAM lets you keep more tensors on the GPU and shorten long-prompt waits. |
| H100 variants | `ADA_80_PRO` | Measure whether faster processing on your workload justifies the rate. Check which variant you receive. |

You can allow multiple compatible pools to give RunPod more placement options. The console also lets you [prioritize GPU choices](https://docs.runpod.io/serverless/endpoints/endpoint-configurations#gpu-priority-and-worker-distribution). Every eligible card needs to run the same container, context and vision settings. Check the cost of each fallback and test it separately before relying on it.

## Elastic horizontal GPU scaling

When two people send requests at the same time, a second worker can handle the second request while the first worker keeps generating. Both use the same endpoint URL. Each worker gets its own model copy, full 524,288-token conversation slot, vision projector and working cache.

Our profile uses `REQUEST_COUNT` with one request per worker and a range of zero to four workers.

| Demand | How our endpoint responds |
| --- | --- |
| One active request | One worker can serve it. |
| Two overlapping requests | RunPod can start a second worker when capacity is available. |
| A burst of requests | The endpoint can scale out to four workers. Additional requests may have to wait. |
| A worker sits idle for 180 seconds | It can scale down independently. GPU charges stop once all workers have stopped. |

This increases the number of conversations we can serve at once. A single turn still runs on its assigned GPU. The cap doesn't reserve capacity, and each extra worker may have a cold start. [RunPod worker scaling](https://docs.runpod.io/serverless/endpoints/endpoint-configurations#worker-scaling) · [Verify overlapping conversations](#verify-your-deployment)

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

## Adjust the settings

Keep [runpod-endpoint.json](runpod-endpoint.json) as a reference. If you want different settings, copy it to `my-profile.json` and edit the copy. Both launchers can use that same file. Change one thing at a time and [repeat the checks](#verify-your-deployment) so you can tell what helped.

### Choose hardware and location

For example, to try an A100, change `gpu.pools` to `["AMPERE_80"]` and `gpu.excludedTypes` to `[]` in your copy. Here's how that part of the file should look. Keep the other top-level fields intact.

```json
{
  "gpu": {
    "pools": ["AMPERE_80"],
    "excludedTypes": [],
    "count": 1,
    "minCudaVersion": "12.8",
    "allowedCudaVersions": []
  }
}
```

- **GPU choices.** Our file uses `["AMPERE_48"]` and excludes `"NVIDIA RTX A6000"` to select the A40. Clear `gpu.excludedTypes` to `[]` to allow both cards in that pool. If you test both Ampere pools successfully, use `["AMPERE_48", "AMPERE_80"]` and review the exclusions again. Check CUDA compatibility with the pinned image.
- **Location.** Set `dataCenterIds` to the data center of your prepared volume. You can override it with `-Region` or `--region`. A region override leaves GPU selection and stored files alone. If you move, prepare a volume in the new location and supply its ID.
- **Name.** Set `name` or pass `-Name` or `--name` to distinguish deployments. This changes the endpoint name. The model alias used by your client stays `qwen4-35b-a3b-512k`.

The startup script prints a fixed “A40” label. Check the worker details in RunPod to see which GPU was actually assigned.

### Why we configured Qwen4 this way

These choices work together to keep a full 512K conversation and vision on one worker. The model flags live in the `cmd` array as separate arguments. See the [llama.cpp server reference](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md) and check flag support in the pinned image before changing versions.

| Our setting | Why we chose it and what to try |
| --- | --- |
| `UD-Q4_K_XL` weights and BF16 `--mmproj` | Quantized weights leave more room for context. The matching projector handles images. If you try another quantization, compare answer quality and memory use. Update the filenames, size checks, manifest and hashes together. |
| `--ctx-size 524288` and `--parallel 1` | One slot gets the entire context budget. We add workers for concurrency. If you add slots, verify the context available to each slot under load. |
| `--gpu-layers 999` and `--override-tensor per_layer_token_embd=CPU` | Request GPU placement for as many layers as possible while keeping these embedding tensors in host memory to free VRAM. On a larger GPU, try removing the override and its value together. Compare peak memory and prefill time. |
| `--flash-attn on` | Flash Attention reduces memory traffic during attention. Check the startup logs for support on your GPU and compare long-prompt timing. |
| `--cache-type-k q8_0` and `--cache-type-v q8_0` | The key/value (KV) cache holds attention data for earlier tokens. Eight-bit storage reduces its memory footprint. If you try higher precision, check both memory use and answer quality on long inputs. |
| `cache_prompt: true` in the **client request** | Reuse a matching prefix on a warm worker to skip repeated prefill. Keep shared instructions and earlier messages in the same order. Check the cached token count on a follow-up. |
| `--spec-type draft-mtp` and `--spec-draft-n-max 2` | Speculative decoding uses the model's own multi-token prediction (MTP) weights to propose up to two tokens ahead. No separate draft model is needed. Compare draft depths on your prompts. Accepted drafts can speed generation, while rejected guesses cost time. |
| `--jinja` and `--sse-ping-interval 5` | Use the model's chat template and send stream keepalives every five seconds. Test tool calls and streamed responses with your client. Keepalives carry no prefill progress. |

### Startup, concurrency and cost

| Our setting | Why we chose it and what to try |
| --- | --- |
| Network volume, `disk: 60` GB and parallel copies in `cmd[0]` | Keep verified files between starts. The worker copies the two weight shards and projector to local disk concurrently when needed. Leave room for the container and files. Compare the copy time in the logs with total cold-start time. |
| `flashboot: FLASHBOOT` | Let RunPod restore worker state when possible to shorten startup. Still test a fresh start and treat cache reuse after scale-down as uncertain. |
| `workers.min: 0` and `workers.max: 4` | Scale to zero between sessions and cap concurrent GPU usage. Set the maximum to the number of simultaneous workers your workload and budget justify. The launchers require a minimum of zero. |
| `scaling.type: REQUEST_COUNT` and `scaling.requestCount: 1` | Match one active request to each single-slot worker. Raising the count can leave a second conversation waiting. Repeat the overlap test after a change. |
| `workers.idleTimeout: 180` seconds | Give follow-ups three minutes to reach a warm worker. Shorten the interval to reduce idle charges or lengthen it if pauses regularly trigger another cold start. |

Keep the volume mounted at `/runpod-volume`. The startup script, health check at `/ping` and HTTP port `80` must agree with the endpoint configuration. [RunPod endpoint settings](https://docs.runpod.io/serverless/endpoints/endpoint-configurations)

## Prepare your volume

Our example uses a 50 GB High Performance network volume in `CA-MTL-1`. Create your volume where your chosen GPUs are available. Allow space for all three files (about 37.14 GB total) and set `dataCenterIds` to match the volume's location.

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

Run the volume preparation commands in a Linux shell. On Windows, WSL can download and verify the files before you upload them through RunPod's S3-compatible storage interface.

## Preview and deploy

From the repository root, replace `your-volume-id` with the ID of your prepared volume. These commands only print a local preview. Choose the line for the supplied profile or your edited copy.

### Windows

```powershell
# Supplied profile
pwsh -File ./Deploy-RunPod.ps1 -VolumeId your-volume-id

# Your copy
pwsh -File ./Deploy-RunPod.ps1 -VolumeId your-volume-id -ProfilePath ./my-profile.json
```

### Linux or WSL

```bash
# Supplied profile
python3 ./deploy-runpod.py --volume-id your-volume-id

# Your copy
python3 ./deploy-runpod.py --volume-id your-volume-id --profile ./my-profile.json
```

Check the GPU pools, exclusions, data center, volume ID, worker limits and model flags in the preview. The preview can't check live capacity or memory fit. **To create a new endpoint**, append `-Apply` on Windows or `--apply` on Linux to the same command you reviewed. Each apply creates a new endpoint. To change an existing endpoint, edit it in RunPod.

Append `/v1` to the returned `requestUrls.base` for an OpenAI-compatible client. Select model `qwen4-35b-a3b-512k` and set the client context limit to `524288`. The context budget includes input text, image tokens and room for the generated response.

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
4. **Long input and cost.** Use the longest representative input and images you need within 512K. Repeat with a warm worker and with a new prefix. Record the GPU, data center, worker ID, input and cached tokens, time to first text, generation TPS and total billed worker time. Repeat the overlap test during peak hours to see how often a second worker actually starts.

In one volume-backed cold test, a short vision request produced its first text in about **58 seconds**. In separate staging checks, a warm image follow-up reused **411,335 cached tokens**, and two independent conversations produced text concurrently on distinct workers with the minimum set to zero. These observations give you examples of what to measure on your own account.

[RunPod Serverless endpoint settings](https://docs.runpod.io/serverless/endpoints/endpoint-configurations) · [RunPod network volumes](https://docs.runpod.io/storage/network-volumes) · [Pinned model files](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/tree/3260a77d6f04ad2a5b227b1915b6a1d148140fad)
