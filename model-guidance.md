# Public model guidance

<!-- artificial-analysis:begin -->
## Public model evidence

Catalog checked 2027-01-01. Source: [Artificial Analysis](https://artificialanalysis.ai/models) and its [public leaderboard](https://artificialanalysis.ai/leaderboards/models). This sanitized public snapshot covers 322 public leaderboard records, including 260 current records from OpenAI, Anthropic, Google or open-weight creators. Models absent from that catalog are outside this snapshot.

Only public benchmark evidence is included here. Personal hardware profiles, provider accounts, subscriptions, and quota preferences remain private and outside Git. The Intelligence Index measures broad benchmark performance; it does not establish coding-agent reliability, client support or account access. AA-Omniscience (-100 to 100, higher is better) and Hallucination rate (lower is better; wrong guesses on knowledge gaps instead of abstaining) measure factual reliability—weigh them alongside Intelligence Index when a task relies on recall, research, spec verification, or prose accuracy rather than compiler or test checks. Evaluated settings in model names are benchmark variants, not verified launch identifiers or supported effort settings.

### Hosted provider candidates

Each provider lists its five most recent dated releases, plus its strongest evaluated release when older. Each release uses its highest-scoring evaluated variant; missing scores remain unknown. Dates are release dates from Artificial Analysis, so a newer release can have a lower score. Estimated scores are marked with an asterisk.

| Provider | Evaluated model | Released | Intelligence Index | AA-Omniscience | Hallucination rate | Benchmark USD/task | Input / output USD per M tokens |
|---|---|---|---:|---:|---:|---:|---:|
| OpenAI | [GPT-6.3 Astra (Max)](https://artificialanalysis.ai/models/gpt-6-3-astra) | 2026-12-11 | 61.5 | 43.2 | 64.0% | 9.327 | 8.00 / 40.00 |
| OpenAI | [GPT-6.2 Sol (Max)](https://artificialanalysis.ai/models/gpt-6-2-sol) | 2026-11-17 | 53.8 | 40.4 | 55.4% | 1.142 | 2.00 / 10.00 |
| OpenAI | [Astra for Law 6.2 (Max)](https://artificialanalysis.ai/models/astra-for-law-6-2) | 2026-11-17 | — | — | — | — | 8.00 / 40.00 |
| OpenAI | [GPT-6.1 Terra (Max)](https://artificialanalysis.ai/models/gpt-6-1-terra) | 2026-10-26 | 47.1 | 29.6 | 34.5% | 1.077 | 1.00 / 5.00 |
| OpenAI | [GPT-6 Sol (Daybreak Blue, max)](https://artificialanalysis.ai/models/gpt-6-sol-daybreak-blue) | 2026-09-22 | — | — | — | — | 2.00 / 10.00 |
| Anthropic | [Claude Sonnet 5.6 (Max, Default Fallback)](https://artificialanalysis.ai/models/claude-sonnet-5-6) | 2026-12-21 | 59.3 | 61.8 | 34.6% | 7.962 | 2.00 / 10.00 |
| Anthropic | [Claude Opus 5.6 (Max, Default Fallback)](https://artificialanalysis.ai/models/claude-opus-5-6) | 2026-12-21 | 65.2 | 68.8 | 31.0% | 11.536 | 4.00 / 20.00 |
| Anthropic | [Claude Fable 5.2 (Max, Default Fallback)](https://artificialanalysis.ai/models/claude-fable-5-2) | 2026-11-09 | 61.9 | 66.8 | 59.3% | 32.671 | 8.00 / 40.00 |
| Anthropic | [Claude Haiku 5.5 (Max)](https://artificialanalysis.ai/models/claude-haiku-5-5) | 2026-10-07 | 34.2 | 12.3 | 34.2% | 2.275 | 0.10 / 0.50 |
| Google | [Gemini Helium (Xhigh)](https://artificialanalysis.ai/models/gemini-helium) | 2026-12-18 | 55.3 | 48.0 | 18.1% | 3.777 | 1.50 / 7.50 |
| Google | [Gemini 4 Neon (Xhigh)](https://artificialanalysis.ai/models/gemini-4-neon) | 2026-11-18 | 59.4 | 54.8 | 14.4% | 10.791 | 3.00 / 15.00 |
| Google | [Gemini 4 Hydrogen (Xhigh)](https://artificialanalysis.ai/models/gemini-4-hydrogen) | 2026-11-12 | 50.9 | 46.3 | 8.5% | 3.720 | 1.50 / 7.50 |
| Google | [Gemini 4 Carbon (High)](https://artificialanalysis.ai/models/gemini-4-carbon) | 2026-10-28 | 55.3 | 53.5 | 11.4% | 8.736 | 4.00 / 20.00 |
| Google | [Gemini 4 Argon (Medium)](https://artificialanalysis.ai/models/gemini-4-argon-medium) | 2026-09-30 | — | 41.1 | 15.4% | — | 4.00 / 20.00 |

API benchmark prices are comparison evidence. They do not estimate subscription usage or authorize paid inference. Compare the same benchmark setting when assessing a price/quality tradeoff; similarly named effort levels across providers are not equivalent.

### Open-weight model candidates

155 current open-weight release(s), one highest-scoring evaluated variant per release, ordered by Intelligence Index; unscored models follow scored models. No hardware profile is applied in this public snapshot; combine with a private profile locally to estimate weight memory.

| Evaluated model | Creator | Total B params | Active B params | Intelligence Index | AA-Omniscience | Hallucination rate | License |
|---|---|---:|---:|---:|---:|---:|---|
| [Kimi K3.1 Pro (Max)](https://artificialanalysis.ai/models/kimi-k3-1-pro) | Kimi | 2,800.0 | 104.0 | 43.2 | 29.9 | 37.3% | Kimi K3.1-Pro Licence |
| [Ling 3.3 Flash](https://artificialanalysis.ai/models/ling-3-3-flash) | InclusionAI | 560.0 | 25.0 | 41.1 | 20.3 | 20.8% | MIT |
| [DeepSeek V4.1 Flash 1214 (Max)](https://artificialanalysis.ai/models/deepseek-v4-1-flash) | DeepSeek | 552.0 | 16.0 | 39.6 | -0.5 | 64.2% | MIT |
| [GLM-5.4 (Max)](https://artificialanalysis.ai/models/glm-5-4) | Z.ai | 754.0 | 40.0 | 37.2 | 17.2 | 11.9% | GLM-5.4 License |
| [Mistral 5 Flash (Max)](https://artificialanalysis.ai/models/mistral-5-0-flash) | Mistral | 422.0 | 24.0 | 36.7 | 8.2 | 45.1% | Mistral 5 Ecosystem Open Weight License |
| [Amazon Ergo](https://artificialanalysis.ai/models/amazon-ergo) | Amazon | 1,100.0 | 55.0 | 35.1 | 19.1 | 22.6% | Amazon Ergo Open Weight License |
| [Mistral 5 Nano (Max)](https://artificialanalysis.ai/models/mistral-5-0-nano) | Mistral | 95.0 | 7.0 | 33.5 | 5.5 | 17.6% | Mistral 5 Ecosystem Open Weight License |
| [Xing4.1-Flash](https://artificialanalysis.ai/models/xing4-1-flash) | China Telecom AI | 285.0 | 17.0 | 32.6 | 14.2 | 45.3% | Apache 2.0 |
| [Tencent Hy4](https://artificialanalysis.ai/models/tencent-hy4) | Tencent | 774.0 | 50.2 | 32.2 | 5.4 | 89.1% | Tencent Hy License |
| [Muse Glimmer 1.5 (Xhigh)](https://artificialanalysis.ai/models/muse-glimmer-1-5) | Meta | 30.0 | — | 31.0 | -5.9 | 33.9% | Apache 2.0 |
| [ERNIE 5.5 Flash Preview](https://artificialanalysis.ai/models/ernie-5-5-flash) | Baidu | 280.0 | 14.0 | 28.9 | 5.8 | 42.8% | Apache 2.0 |
| [Inkling 2 Small](https://artificialanalysis.ai/models/inkling-2-small) | Thinking Machines | 594.0 | 17.0 | 27.9 | 16.1 | 26.7% | Apache 2.0 |
| [MiMo-V2.6-Pro](https://artificialanalysis.ai/models/mimo-v2-6-pro) | Xiaomi | 1,020.0 | 42.0 | 27.5 | -4.5 | 60.2% | MIT |
| [GLM-5.3-Flash (Max)](https://artificialanalysis.ai/models/glm-5-3-flash) | Z.ai | 320.0 | 18.0 | 25.9 | 0.7 | 38.3% | MIT |
| [Mistral Large 4 (High)](https://artificialanalysis.ai/models/mistral-large-4) | Mistral | 1,050.0 | 52.0 | 24.4 | 5.1 | 28.2% | Mistral Ecosystem Open-Weight License |
| [Qwen4 35B A3B (Xhigh)](https://artificialanalysis.ai/models/qwen4-35b-a3b) | Alibaba | 35.0 | 3.0 | 24.0 | 2.4 | 20.4% | Apache 2.0 |
| [Tencent Hy4 Flash](https://artificialanalysis.ai/models/tencent-hy4-flash) | Tencent | 220.0 | 12.0 | 22.3 | -24.7 | 92.4% | Tencent Hy License |
| [Inkling 2 Mini](https://artificialanalysis.ai/models/inkling-2-mini) | Thinking Machines | 26.0 | 5.4 | 19.0 | -8.6 | 36.6% | Apache 2.0 |
| [Beam 1.0](https://artificialanalysis.ai/models/reflection-beam) | Reflection | 501.0 | 23.0 | 15.4 | 2.3 | 41.0% | Apache 2.0 |
| [Nemotron 3.5 Super VL](https://artificialanalysis.ai/models/nemotron-3-5-super-vl) | NVIDIA | 120.0 | 12.0 | 12.5 | -2.9 | 30.5% | OpenMDW-1.1 |
| [Command A+](https://artificialanalysis.ai/models/command-a-plus) | Cohere | 218.0 | 25.0 | 5.9 | -2.7 | 13.9% | Apache 2.0 |
| [North Mini Code](https://artificialanalysis.ai/models/north-mini-code) | Cohere | 30.0 | 3.0 | 3.3 | -49.8 | 83.5% | Apache 2.0 |
| [Nanbeige4.3-3B](https://artificialanalysis.ai/models/nanbeige4-3-3b) | Nanbeige | 4.2 | — | — | -2.8 | 27.1% | Apache 2.0 |
| [MiniCPM5-15B-A2.5B](https://artificialanalysis.ai/models/minicpm5-15b-a2-5b) | OpenBMB | 15.0 | 2.8 | — | -2.3 | 32.6% | Apache 2.0 |
| [Ling-3.2-air](https://artificialanalysis.ai/models/ling-3-2-air) | InclusionAI | 124.0 | 5.5 | — | -13.4 | 49.3% | MIT |
| [LingSante-3.1-flash](https://artificialanalysis.ai/models/lingsante-3-1-flash) | InclusionAI | 560.0 | 25.0 | — | — | — | MIT |
| [LFM3-VL-2B](https://artificialanalysis.ai/models/lfm3-vl-2b) | Liquid AI | 1.9 | — | — | -75.9 | 92.7% | lfm 1.0 |
| [LFM3-1.7B](https://artificialanalysis.ai/models/lfm3-1-7b) | Liquid AI | 1.7 | — | — | -1.2 | 8.4% | lfm 1.0 |
| [Nanbeige4.3-33B](https://artificialanalysis.ai/models/nanbeige4-3-33b) | Nanbeige | 33.0 | — | — | -4.4 | 18.2% | Apache 2.0 |
| [Nemotron 3.5 Bolt E4B (Q4_K_M) (64K Context)](https://artificialanalysis.ai/models/nemotron-3-5-bolt-e4b-q4km-64k) | NVIDIA | 8.0 | 4.0 | — | — | — | OpenMDW-1.1 |
| [Nemotron 3.5 Bolt E4B 4GB (Reasoning)](https://artificialanalysis.ai/models/nemotron-3-5-bolt-e4b-4gb) | NVIDIA | 8.0 | 4.0 | — | — | — | OpenMDW-1.1 |
| [MiniMax-M3.1-Flash](https://artificialanalysis.ai/models/minimax-m3-1-flash) | MiniMax | 428.0 | 23.0 | — | -6.4 | 93.7% | MINIMAX COMMUNITY LICENSE |
| [Nemotron 3.5 Bolt 74B-A9B](https://artificialanalysis.ai/models/nemotron-3-5-bolt-74b-a9b) | NVIDIA | 74.0 | 9.0 | — | — | — | OpenMDW-1.1 |
| [Muse Spark Open (Xhigh)](https://artificialanalysis.ai/models/muse-spark-open) | Meta | 816.0 | 42.0 | — | 25.8 | 28.0% | Muse Model License |
| [MiMo-V2.6-Flash](https://artificialanalysis.ai/models/mimo-v2-6-flash) | Xiaomi | 309.0 | 15.0 | — | -10.8 | 52.2% | MIT |
| [Ling-3.0-flash-Fin](https://artificialanalysis.ai/models/ling-3-0-flash-fin) | InclusionAI | 124.0 | 5.1 | — | — | — | MIT |
| [Ling-3.0-flash-VL](https://artificialanalysis.ai/models/ling-3-0-flash-vl) | InclusionAI | 124.0 | 5.5 | — | — | — | MIT |
| [MiniCPM5-2B](https://artificialanalysis.ai/models/minicpm5-2b) | OpenBMB | 2.6 | — | — | — | — | Apache 2.0 |
| [K2 Horizon MoVA 36B A4B](https://artificialanalysis.ai/models/k2-horizon-mova-36b-a4b) | Institute of Foundation Models | 36.0 | 4.0 | — | -11.2 | 31.4% | Apache 2.0 |
| [K2 Horizon 7B](https://artificialanalysis.ai/models/k2-horizon-7b) | Institute of Foundation Models | 7.0 | — | — | -18.5 | 35.4% | Apache 2.0 |
| [K2 Horizon 375B A23B](https://artificialanalysis.ai/models/k2-horizon-375b-a23b) | Institute of Foundation Models | 375.0 | 23.0 | — | -5.0 | 29.0% | Apache 2.0 |
| [K2 Horizon 32B](https://artificialanalysis.ai/models/k2-horizon-32b) | Institute of Foundation Models | 32.0 | — | — | -11.5 | 33.5% | Apache 2.0 |
| [K2 Horizon 3.7B](https://artificialanalysis.ai/models/k2-horizon-3-7b) | Institute of Foundation Models | 3.7 | — | — | -22.8 | 39.5% | Apache 2.0 |
| [K2 Horizon 0.9B](https://artificialanalysis.ai/models/k2-horizon-0-9b) | Institute of Foundation Models | 0.9 | — | — | -60.6 | 72.8% | Apache 2.0 |
| [Qwen3.8-Flash-Next](https://artificialanalysis.ai/models/qwen3-8-flash-next) | Alibaba | 176.0 | 6.0 | — | -12.2 | 46.8% | Qwen Community License 1.0 |
| [Granite 4.2 8B](https://artificialanalysis.ai/models/granite-4-2-8b) | IBM | 8.0 | — | — | -16.7 | 32.2% | Apache 2.0 |
| [Granite 4.2 3B](https://artificialanalysis.ai/models/granite-4-2-3b) | IBM | 3.0 | — | — | -18.3 | 30.3% | Apache 2.0 |
| [Granite 4.2 30B](https://artificialanalysis.ai/models/granite-4-2-30b) | IBM | 30.0 | — | — | -12.4 | 26.7% | Apache 2.0 |
| [G9v3-39A5B](https://artificialanalysis.ai/models/g9v3-39a5b) | AI9Stars | 39.0 | 5.0 | — | — | — | Apache 2.0 |
| [DeepSeek V4 Pro 0813 (Non-reasoning)](https://artificialanalysis.ai/models/deepseek-v4-pro-non-reasoning) | DeepSeek | 1,600.0 | 49.0 | — | -19.1 | 93.9% | MIT |
| [Solar Open2 250B](https://artificialanalysis.ai/models/solar-open2-250b) | Upstage | 250.0 | 15.0 | — | — | — | Upstage Solar License |
| [Qwen3.8 2.4T A95B](https://artificialanalysis.ai/models/qwen3-8-2-4t-a95b) | Alibaba | 2,400.0 | 95.0 | — | 7.8 | 34.5% | Qwen3.8-Max License |
| [Motif 3](https://artificialanalysis.ai/models/motif-3) | Motif Technologies | 314.0 | 13.2 | — | — | — | MIT |
| [K-EXAONE 2.0](https://artificialanalysis.ai/models/k-exaone-2-0) | LG AI Research | 750.0 | 37.0 | — | -11.5 | 30.4% | Apache 2.0 |
| [A.X-K2](https://artificialanalysis.ai/models/a-x-k2) | SK Telecom | 692.0 | 33.0 | — | -8.0 | 30.9% | Apache 2.0 |
| [Nemotron 3.5 Lightning](https://artificialanalysis.ai/models/nemotron-3-5-lightning) | NVIDIA | 31.6 | 3.6 | — | -15.7 | 35.7% | OpenMDW-1.1 |
| [Ling 3.0 Tiny](https://artificialanalysis.ai/models/ling-3-0-tiny) | InclusionAI | 7.9 | 1.3 | — | -15.9 | 86.7% | MIT |
| [LFM2.5-2.6B](https://artificialanalysis.ai/models/lfm2-5-2-6b) | Liquid AI | 2.7 | — | — | — | — | lfm 1.0 |
| [G9v3-3B](https://artificialanalysis.ai/models/g9v3-3b) | AI9Stars | 3.0 | — | — | — | — | Apache 2.0 |
| [Inkling (High)](https://artificialanalysis.ai/models/inkling-high) | Thinking Machines | 975.0 | 41.0 | — | -5.2 | 70.3% | Apache 2.0 |
| [LongCat 2.0](https://artificialanalysis.ai/models/longcat-2-0) | LongCat | 1,600.0 | 48.0 | — | — | — | MIT |
| [Kimi K2.7 Code](https://artificialanalysis.ai/models/kimi-k2-7-code) | Kimi | 1,000.0 | 32.0 | — | — | — | Modified MIT License |
| [DiffusionGemma 26B A4B](https://artificialanalysis.ai/models/diffusiongemma-26b-a4b) | Google | 25.2 | 3.8 | — | — | — | Apache 2.0 |
| [Nemotron 3 Ultra 550B A55B (Reasoning)](https://artificialanalysis.ai/models/nvidia-nemotron-3-ultra-550b-a55b) | NVIDIA | 550.0 | 55.0 | — | 3.4 | 22.6% | OpenMDW |
| [Gemma 4 12B (Non-reasoning)](https://artificialanalysis.ai/models/gemma-4-12b-non-reasoning) | Google | 12.0 | — | — | — | — | Apache 2.0 |
| [Nex-N2-Pro (Based on Qwen3.5-397B-A17B)](https://artificialanalysis.ai/models/nex-n2-pro) | Shanghai Innovation Institute | 397.0 | 17.0 | — | — | — | Apache 2.0 |
| [LFM2.5-8B-A1B](https://artificialanalysis.ai/models/lfm2-5-8b-a1b) | Liquid AI | 8.3 | 1.5 | — | — | — | lfm 1.0 |
| [HyperNova 60B 2605 (High, Based on gpt-oss-120b)](https://artificialanalysis.ai/models/hypernova-60b) | Multiverse Computing | 58.7 | 4.8 | — | — | — | Apache 2.0 |
| [MiniCPM5-1B (Non-reasoning)](https://artificialanalysis.ai/models/minicpm5-1b-non-reasoning) | OpenBMB | 1.0 | — | — | — | — | Apache 2.0 |
| [MiniCPM-V 4.6 1.3B](https://artificialanalysis.ai/models/minicpm-v4-6-1-3b) | OpenBMB | 1.3 | — | — | — | — | Apache 2.0 |
| [Ring-2.6-1T](https://artificialanalysis.ai/models/ring-2-6-1t) | InclusionAI | 1,000.0 | 63.0 | — | -36.0 | 84.6% | MIT |
| [Nemotron 3 Nano Omni 30B A3B Reasoning](https://artificialanalysis.ai/models/nemotron-3-nano-omni-30b-a3b) | NVIDIA | 30.0 | 3.0 | — | — | — | NVIDIA Open Model License Agreement |
| [Mistral Medium 3.5](https://artificialanalysis.ai/models/mistral-medium-3-5) | Mistral | 128.0 | — | — | -38.7 | 80.2% | Modified MIT License |
| [EXAONE 4.5 33B (Non-reasoning)](https://artificialanalysis.ai/models/exaone-4-5-33b-non-reasoning) | LG AI Research | 34.4 | — | — | — | — | EXAONE AI Model License Agreement 1.2 - NC |
| [Gemma 4 E4B (Non-reasoning)](https://artificialanalysis.ai/models/gemma-4-e4b-non-reasoning) | Google | 8.0 | 4.5 | — | — | — | Apache 2.0 |
| [Gemma 4 E2B (Non-reasoning)](https://artificialanalysis.ai/models/gemma-4-e2b-non-reasoning) | Google | 5.1 | 2.3 | — | — | — | Apache 2.0 |
| [Gemma 4 31B (Non-reasoning)](https://artificialanalysis.ai/models/gemma-4-31b-non-reasoning) | Google | 30.7 | — | — | — | — | Apache 2.0 |
| [Gemma 4 26B A4B (Non-reasoning)](https://artificialanalysis.ai/models/gemma-4-26b-a4b-non-reasoning) | Google | 25.2 | 3.8 | — | — | — | Apache 2.0 |
| [Trinity Large Thinking](https://artificialanalysis.ai/models/trinity-large-thinking) | Arcee AI | 399.0 | 13.0 | — | — | — | Apache 2.0 |
| [Nemotron Cascade 2 30B A3B](https://artificialanalysis.ai/models/nemotron-cascade-2-30b-a3b) | NVIDIA | 31.6 | 3.0 | — | — | — | Nvidia Open Model License |
| [NVIDIA Nemotron 3 Nano 4B](https://artificialanalysis.ai/models/nvidia-nemotron-3-nano-4b) | NVIDIA | 4.0 | — | — | -71.2 | 89.1% | Nvidia Nemotron Open Model License |
| [Mistral Small 4 (Non-reasoning)](https://artificialanalysis.ai/models/mistral-small-4-non-reasoning) | Mistral | 119.0 | 6.5 | — | — | — | Apache 2.0 |
| [Sarvam 30B (High)](https://artificialanalysis.ai/models/sarvam-30b) | Sarvam | 32.2 | 2.4 | — | — | — | Apache 2.0 |
| [Sarvam 105B (High)](https://artificialanalysis.ai/models/sarvam-105b) | Sarvam | 106.0 | 10.3 | — | — | — | Apache 2.0 |
| [Qwen3.5 9B (Non-reasoning)](https://artificialanalysis.ai/models/qwen3-5-9b-non-reasoning) | Alibaba | 9.7 | — | — | — | — | Apache 2.0 |
| [Qwen3.5 4B (Non-reasoning)](https://artificialanalysis.ai/models/qwen3-5-4b-non-reasoning) | Alibaba | 4.7 | — | — | — | — | Apache 2.0 |
| [Qwen3.5 2B (Non-reasoning)](https://artificialanalysis.ai/models/qwen3-5-2b-non-reasoning) | Alibaba | 2.3 | — | — | — | — | Apache 2.0 |
| [Qwen3.5 0.8B (Non-reasoning)](https://artificialanalysis.ai/models/qwen3-5-0-8b-non-reasoning) | Alibaba | 0.9 | — | — | — | — | Apache 2.0 |
| [LFM2 24B A2B](https://artificialanalysis.ai/models/lfm2-24b-a2b) | Liquid AI | 23.8 | 2.3 | — | — | — | lfm 1.0 |
| [Qwen3.5 122B A10B (Non-reasoning)](https://artificialanalysis.ai/models/qwen3-5-122b-a10b-non-reasoning) | Alibaba | 125.0 | 10.0 | — | — | — | Apache 2.0 |
| [Tiny Aya Global](https://artificialanalysis.ai/models/tiny-aya-global) | Cohere | 3.4 | — | — | — | — | Cc By Nc 4.0 |
| [Qwen3.5 397B A17B (Non-reasoning)](https://artificialanalysis.ai/models/qwen3-5-397b-a17b-non-reasoning) | Alibaba | 397.0 | 17.0 | — | — | — | Apache 2.0 |
| [Tri-21B-Think](https://artificialanalysis.ai/models/tri-21b-think-v0-5) | Trillion Labs | 21.0 | — | — | — | — | Apache 2.0 |
| [Qwen3 Coder Next](https://artificialanalysis.ai/models/qwen3-coder-next) | Alibaba | 79.7 | 3.0 | — | — | — | Apache 2.0 |
| [LongCat Flash Lite](https://artificialanalysis.ai/models/longcat-flash-lite) | LongCat | 68.5 | 3.0 | — | — | — | MIT |
| [Step3 VL 10B](https://artificialanalysis.ai/models/step-3-vl-10b) | StepFun | 10.2 | — | — | — | — | Apache 2.0 |
| [LFM2.5-1.2B-Thinking](https://artificialanalysis.ai/models/lfm2-5-1-2b-thinking) | Liquid AI | 1.2 | — | — | — | — | lfm 1.0 |
| [Olmo 3.1 32B Instruct](https://artificialanalysis.ai/models/olmo-3-1-32b-instruct) | Allen Institute for AI | 32.2 | — | — | — | — | Apache 2.0 |
| [LFM2.5-VL-1.6B](https://artificialanalysis.ai/models/lfm2-5-vl-1-6b) | Liquid AI | 1.6 | — | — | — | — | lfm 1.0 |
| [LFM2.5-1.2B-Instruct](https://artificialanalysis.ai/models/lfm2-5-1-2b-instruct) | Liquid AI | 1.2 | — | — | — | — | lfm 1.0 |
| [Falcon-H1R-7B](https://artificialanalysis.ai/models/falcon-h1r-7b) | TII UAE | 7.0 | — | — | — | — | Falcon Mamba 7B TII License Version 1.0 |
| [HyperCLOVA X SEED Think (32B)](https://artificialanalysis.ai/models/hyperclova-x-seed-think-32b) | Naver | 32.0 | — | — | — | — | HyperCLOVA X SEED 32B Think Model License Agreement |
| [Solar Open 100B (Reasoning)](https://artificialanalysis.ai/models/solar-open-100b-reasoning) | Upstage | 102.0 | 12.0 | — | — | — | Upstage Solar License |
| [NVIDIA Nemotron 3 Nano 30B A3B (Reasoning)](https://artificialanalysis.ai/models/nvidia-nemotron-3-nano-30b-a3b-reasoning) | NVIDIA | 31.6 | 3.6 | — | — | — | Nvidia Nemotron Open Model License |
| [Olmo 3.1 32B Think](https://artificialanalysis.ai/models/olmo-3-1-32b-think) | Allen Institute for AI | 32.2 | — | — | — | — | Apache 2.0 |
| [Molmo2-8B](https://artificialanalysis.ai/models/molmo2-8b) | Allen Institute for AI | 8.7 | — | — | — | — | Apache 2.0 |
| [Ministral 3 8B](https://artificialanalysis.ai/models/ministral-3-8b) | Mistral | 8.0 | — | — | — | — | Apache 2.0 |
| [Ministral 3 3B](https://artificialanalysis.ai/models/ministral-3-3b) | Mistral | 3.0 | — | — | — | — | Apache 2.0 |
| [Ministral 3 14B](https://artificialanalysis.ai/models/ministral-3-14b) | Mistral | 14.0 | — | — | — | — | Apache 2.0 |
| [INTELLECT-3 (Based on GLM-4.5-Air)](https://artificialanalysis.ai/models/intellect-3) | Prime Intellect | 107.0 | 12.0 | — | — | — | MIT |
| [Apriel-v1.6-15B-Thinker](https://artificialanalysis.ai/models/apriel-v1-6-15b-thinker) | ServiceNow | 15.0 | — | — | — | — | MIT |
| [Olmo 3 7B Think](https://artificialanalysis.ai/models/olmo-3-7b-think) | Allen Institute for AI | 7.0 | — | — | — | — | Apache 2.0 |
| [Olmo 3 7B Instruct](https://artificialanalysis.ai/models/olmo-3-7b-instruct) | Allen Institute for AI | 7.0 | — | — | — | — | Apache 2.0 |
| [Cogito v2.1 (Reasoning)](https://artificialanalysis.ai/models/cogito-v2-1-reasoning) | Deep Cogito | 671.0 | 37.0 | — | — | — | MIT |
| [Kimi Linear 48B A3B Instruct](https://artificialanalysis.ai/models/kimi-linear-48b-a3b-instruct) | Kimi | 49.1 | 3.0 | — | — | — | MIT |
| [NVIDIA Nemotron Nano 12B v2 VL (Reasoning)](https://artificialanalysis.ai/models/nvidia-nemotron-nano-12b-v2-vl-reasoning) | NVIDIA | 13.2 | — | — | — | — | Nvidia Open Model License |
| [Granite 4.0 H 1B](https://artificialanalysis.ai/models/granite-4-0-h-nano-1b) | IBM | 1.5 | — | — | — | — | Apache 2.0 |
| [Granite 4.0 H 350M](https://artificialanalysis.ai/models/granite-4-0-h-350m) | IBM | 0.3 | — | — | — | — | Apache 2.0 |
| [Granite 4.0 350M](https://artificialanalysis.ai/models/granite-4-0-350m) | IBM | 0.3 | — | — | — | — | Apache 2.0 |
| [Jamba Reasoning 3B](https://artificialanalysis.ai/models/jamba-reasoning-3b) | AI21 Labs | 3.0 | — | — | — | — | Apache 2.0 |
| [Qwen3 Omni 30B A3B (Reasoning)](https://artificialanalysis.ai/models/qwen3-omni-30b-a3b-reasoning) | Alibaba | 35.3 | 3.0 | — | — | — | Apache 2.0 |
| [Qwen3 Omni 30B A3B Instruct](https://artificialanalysis.ai/models/qwen3-omni-30b-a3b-instruct) | Alibaba | 35.3 | 3.0 | — | — | — | Apache 2.0 |
| [Granite 4.0 Micro](https://artificialanalysis.ai/models/granite-4-0-micro) | IBM | 3.0 | — | — | — | — | Apache 2.0 |
| [Granite 4.0 H Small](https://artificialanalysis.ai/models/granite-4-0-h-small) | IBM | 32.0 | 9.0 | — | — | — | Apache 2.0 |
| [Ring-flash-2.0](https://artificialanalysis.ai/models/ring-flash-2-0) | InclusionAI | 103.0 | 6.1 | — | — | — | MIT |
| [Magistral Small 1.2](https://artificialanalysis.ai/models/magistral-small-2509) | Mistral | 24.0 | — | — | — | — | Apache 2.0 |
| [Qwen3 Next 80B A3B (Reasoning)](https://artificialanalysis.ai/models/qwen3-next-80b-a3b-reasoning) | Alibaba | 80.0 | 3.0 | — | — | — | Apache 2.0 |
| [Qwen3 Next 80B A3B Instruct](https://artificialanalysis.ai/models/qwen3-next-80b-a3b-instruct) | Alibaba | 80.0 | 3.0 | — | — | — | Apache 2.0 |
| [Apertus 8B Instruct](https://artificialanalysis.ai/models/apertus-8b-instruct) | Swiss AI Initiative | 8.0 | — | — | — | — | Apache 2.0 |
| [Apertus 70B Instruct](https://artificialanalysis.ai/models/apertus-70b-instruct) | Swiss AI Initiative | 70.0 | — | — | — | — | Apache 2.0 |
| [Hermes 4 - Llama-3.1 70B (Reasoning)](https://artificialanalysis.ai/models/hermes-4-llama-3-1-70b-reasoning) | Nous Research | 70.6 | — | — | — | — | META LLAMA 3 COMMUNITY LICENSE AGREEMENT |
| [Hermes 4 - Llama-3.1 405B (Reasoning)](https://artificialanalysis.ai/models/hermes-4-llama-3-1-405b-reasoning) | Nous Research | 406.0 | — | — | — | — | META LLAMA 3 COMMUNITY LICENSE AGREEMENT |
| [NVIDIA Nemotron Nano 9B V2 (Reasoning)](https://artificialanalysis.ai/models/nvidia-nemotron-nano-9b-v2-reasoning) | NVIDIA | 9.0 | — | — | — | — | NVIDIA Open Model License Agreement |
| [Gemma 3 270M](https://artificialanalysis.ai/models/gemma-3-270m) | Google | 0.3 | — | — | — | — | Gemma license |
| [gpt-oss-20b (Low)](https://artificialanalysis.ai/models/gpt-oss-20b-low) | OpenAI | 21.0 | 3.6 | — | — | — | Apache 2.0 |
| [gpt-oss-120b (Low)](https://artificialanalysis.ai/models/gpt-oss-120b-low) | OpenAI | 117.0 | 5.1 | — | — | — | Apache 2.0 |
| [Exaone 4.0 1.2B (Reasoning)](https://artificialanalysis.ai/models/exaone-4-0-1-2b-reasoning) | LG AI Research | 1.3 | — | — | — | — | EXAONE AI Model License Agreement 1.2 - NC |
| [Jamba 1.7 Mini](https://artificialanalysis.ai/models/jamba-1-7-mini) | AI21 Labs | 52.0 | 12.0 | — | — | — | Jamba Open Model License Agreement |
| [Jamba 1.7 Large](https://artificialanalysis.ai/models/jamba-1-7-large) | AI21 Labs | 398.0 | 94.0 | — | — | — | Jamba Open Model License Agreement |
| [ERNIE 4.5 300B A47B](https://artificialanalysis.ai/models/ernie-4-5-300b-a47b) | Baidu | 300.0 | 47.0 | — | — | — | Apache 2.0 |
| [Llama 3.1 Nemotron Ultra 253B v1 (Reasoning)](https://artificialanalysis.ai/models/llama-3-1-nemotron-ultra-253b-v1-reasoning) | NVIDIA | 253.0 | — | — | — | — | NVIDIA Open Model License Agreement |
| [Llama 4 Scout](https://artificialanalysis.ai/models/llama-4-scout) | Meta | 109.0 | 17.0 | — | — | — | LLAMA 4 COMMUNITY LICENSE AGREEMENT |
| [Llama 4 Maverick](https://artificialanalysis.ai/models/llama-4-maverick) | Meta | 402.0 | 17.0 | — | — | — | LLAMA 4 COMMUNITY LICENSE AGREEMENT |
| [DeepHermes 3 - Mistral 24B Preview (Non-reasoning)](https://artificialanalysis.ai/models/deephermes-3-mistral-24b-preview) | Nous Research | 24.0 | — | — | — | — | Apache 2.0 |
| [Reka Flash 3](https://artificialanalysis.ai/models/reka-flash-3) | Reka AI | 21.0 | — | — | — | — | Apache 2.0 |
| [Phi-4 Multimodal Instruct](https://artificialanalysis.ai/models/phi-4-multimodal) | Microsoft | 5.6 | — | — | — | — | MIT |
| [Phi-4 Mini Instruct](https://artificialanalysis.ai/models/phi-4-mini) | Microsoft | 3.8 | — | — | — | — | MIT |
| [R1 1776](https://artificialanalysis.ai/models/r1-1776) | Perplexity | 671.0 | 37.0 | — | — | — | MIT |
| [DeepHermes 3 - Llama-3.1 8B Preview (Non-reasoning)](https://artificialanalysis.ai/models/deephermes-3-llama-3-1-8b-preview) | Nous Research | 8.0 | — | — | — | — | LLAMA 3.1 COMMUNITY LICENSE AGREEMENT |
| [Phi-4](https://artificialanalysis.ai/models/phi-4) | Microsoft | 14.0 | — | — | — | — | MIT |
| [Llama 3.3 Instruct 70B](https://artificialanalysis.ai/models/llama-3-3-instruct-70b) | Meta | 70.0 | — | — | — | — | LLAMA 3.3 COMMUNITY LICENSE AGREEMENT |
| [Molmo 7B-D](https://artificialanalysis.ai/models/molmo-7b-d) | Allen Institute for AI | 8.0 | — | — | — | — | Apache 2.0 |
| [Llama 3.2 Instruct 90B (Vision)](https://artificialanalysis.ai/models/llama-3-2-instruct-90b-vision) | Meta | 90.0 | — | — | — | — | LLAMA 3.2 COMMUNITY LICENSE AGREEMENT |
| [Llama 3.2 Instruct 11B (Vision)](https://artificialanalysis.ai/models/llama-3-2-instruct-11b-vision) | Meta | 11.0 | — | — | — | — | LLAMA 3.2 COMMUNITY LICENSE AGREEMENT |
| [Llama 3.1 Instruct 405B](https://artificialanalysis.ai/models/llama-3-1-instruct-405b) | Meta | 405.0 | — | — | — | — | LLAMA 3.1 COMMUNITY LICENSE AGREEMENT |

See `docs/model-guidance.md` on `main` for how to combine this public snapshot with a private local profile. Benchmark evidence never changes client defaults automatically.
<!-- artificial-analysis:end -->
