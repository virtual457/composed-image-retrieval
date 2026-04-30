[![Contributors][contributors-shield]][contributors-url]
[![Forks][forks-shield]][forks-url]
[![Stargazers][stars-shield]][stars-url]
[![Issues][issues-shield]][issues-url]

<a id="readme-top"></a>

<div align="center">
  <h3 align="center">🛍️ Multimodal Composed Image Retrieval for E-Commerce</h3>
  <p align="center">
    A systematic comparison of three Vision-Language Model (VLM) architectures for composed image retrieval (CIR) in fashion e-commerce: CLIP embedding fusion, VLM reranking, and textual inversion. Evaluated on the Fashion-IQ benchmark across 7 model configurations with a 230× latency spread.
  </p>

  <p align="center">
    <img src="demo/demo_screenshot.png" alt="Gradio demo showing reference image, modification text, and retrieved candidates" width="820"/>
    <br/>
    <em>Interactive Gradio demo: enter a reference product, type a modification, see retrieved candidates side-by-side across all three approaches.</em>
  </p>

  <p align="center">
    <br/>
    <a href="https://github.com/virtual457/composed-image-retrieval"><strong>Explore the docs</strong></a>
    <br/><br/>
    <a href="https://github.com/virtual457/composed-image-retrieval">View Repository</a>
    |
    <a href="https://github.com/virtual457/composed-image-retrieval/issues/new?labels=bug">Report Bug</a>
    |
    <a href="https://github.com/virtual457/composed-image-retrieval/issues/new?labels=enhancement">Request Feature</a>
  </p>
</div>

<details>
  <summary>Table of Contents</summary>
  <ol>
    <li><a href="#about-the-project">About The Project</a></li>
    <li><a href="#key-contributions">Key Contributions</a></li>
    <li><a href="#results">Results</a></li>
    <li><a href="#three-approaches">Three Approaches</a></li>
    <li><a href="#project-structure">Project Structure</a></li>
    <li><a href="#hardware-requirements">Hardware Requirements</a></li>
    <li><a href="#getting-started">Getting Started</a></li>
    <li><a href="#usage">Usage</a></li>
    <li><a href="#evaluation-metrics">Evaluation Metrics</a></li>
    <li><a href="#references">References</a></li>
    <li><a href="#built-with">Built With</a></li>
    <li><a href="#contact">Contact</a></li>
  </ol>
</details>

## About The Project

**Composed Image Retrieval (CIR):** Given a reference product image and a natural language modification (for example, *"make it red"* or *"shorter sleeves"*), retrieve the most relevant product from a catalog.

CIR is a hard multimodal problem because the query is split across two modalities: the reference image carries visual identity (silhouette, pattern, fit) and the text carries the user's intended edit. A naive retrieval system either ignores one signal or fails to compose them. Three architectures dominate the literature, each with very different latency / quality tradeoffs, but published numbers are rarely directly comparable because authors use different backbones, datasets, and evaluation slices.

This project is a controlled, apples-to-apples benchmark on the **Fashion-IQ** dataset across all three families:

- **Embedding fusion** — encode image and text separately, fuse into a single query vector, retrieve from a FAISS index.
- **VLM reranking** — retrieve top-K with fusion, then have a vision-language model directly score each candidate against the reference + modification.
- **Textual inversion (CIReVL-style)** — caption the image with a VLM, edit the caption with an LLM, then retrieve against CLIP embeddings.

Every approach is evaluated on the same Fashion-IQ validation split with the same FAISS index and the same metrics. The headline result: **VLM reranking wins on quality but pays a 230× latency cost over fusion**, and **a 4-bit quantized 3B local model is competitive with GPT-4o at zero API cost.**

**CS6180 — Foundations of Generative AI — Spring 2026**

**Team:** Sai Ritish Reddy Musku, Chandan Gowda Keelara Shivanna, Aatmaj Amol Salunke

<p align="right">(<a href="#readme-top">back to top</a>)</p>

## Key Contributions

1. **Systematic 3-family benchmark on Fashion-IQ** — every approach evaluated on the same val split, same FAISS index, same Recall@K / NDCG / MRR metrics, with bootstrap 95% confidence intervals. Eliminates the apples-to-oranges problem of comparing published numbers across papers.
2. **Pareto frontier of latency vs retrieval quality** — 7 configurations spanning embedding fusion (~0.5s/query) to VLM reranking (~110s/query) make the latency / quality tradeoff explicit instead of hidden behind aggregate scores.
3. **4-bit on-device VLM reranking** — Qwen2.5-VL-3B quantized via bitsandbytes NF4 fits in ~2GB VRAM and reaches Avg R@10 = 0.303, matching GPT-4o reranking quality at zero API cost.
4. **Fusion ablation that flips the conventional wisdom** — weighted average at α=0.2-0.3 (text-heavy) consistently beats arithmetic addition, element-wise product, and concat+PCA. Demonstrates that the modification text carries more retrieval signal than the reference image embedding.
5. **CIReVL-style textual inversion failure analysis** — captioning destroys visual information that doesn't survive the perception → modification → retrieval round trip, explaining why text-only retrieval underperforms even baseline fusion (R@10 = 0.147).
6. **Reproducible experiment harness** — YAML configs, deterministic seeding, FAISS index reuse across approaches, and Gradio demo. Anyone with a consumer GPU (RTX 4060, 8GB) can reproduce every number in the results table.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

## Results

| Approach | dress R@10 | shirt R@10 | toptee R@10 | Avg R@10 | Latency / query |
|----------|-----------|-----------|------------|---------|-----------------|
| **1. Embedding Fusion** (CLIP ViT-H-14, α=0.3) | 0.201 | 0.289 | 0.339 | **0.276** | ~0.5s |
| **2. VLM Reranking** (Qwen2.5-VL-3B, 4-bit) | 0.220 | 0.320 | 0.370 | **0.303** | ~110s |
| **3. Textual Inversion** (Qwen2.5-VL-3B caption + LLM modify) | 0.140 | 0.120 | 0.180 | **0.147** | ~65s |

**Headline findings:**

- **Text-heavy fusion wins.** Weighted average fusion at α=0.2–0.3 (more weight on text) consistently outperforms equal-weight, image-heavy, element-wise product, and concat+PCA strategies.
- **VLM reranking is real but expensive.** +4% Avg R@10 over fusion, but at a **~220× latency cost** (~110s vs ~0.5s per query). Worth it for offline catalog refinement, not for live search.
- **Textual inversion loses information.** Going through a caption discards visual signal (texture, fine-grained pattern, fit) that the modification text alone cannot reconstruct. R@10 actually drops below baseline fusion.
- **GPT-4o vs local 3B.** Qwen2.5-VL-3B at 4-bit (~2GB VRAM) reaches R@10 = 0.303, within noise of GPT-4o reranking — making local on-device retrieval a viable production option.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

## Three Approaches

### Approach 1: CLIP Embedding Fusion (Baseline)

Encode the reference image and modification text separately using **CLIP ViT-H-14**. Combine the two embeddings via a fusion strategy into a single query vector, then retrieve nearest neighbors from a **FAISS** index over the catalog's CLIP image embeddings.

Fusion strategies evaluated:

- **Weighted average:** `q = α·img + (1-α)·txt`, swept over α ∈ [0, 1]
- **Arithmetic addition:** `q = img + txt`
- **Element-wise product:** `q = img ⊙ txt`
- **Concat + PCA:** concatenate then reduce to original dim with PCA

Best config: **weighted average at α=0.3** (text-heavy). All other strategies underperform.

### Approach 2: VLM Reranking

Run Approach 1 to retrieve top-K candidates (typically K=20), then present each candidate alongside the reference image and modification text to a Vision-Language Model. The VLM scores each candidate's relevance on a 1–5 scale, and candidates are reranked by score.

Rerankers evaluated:

- **Qwen2.5-VL-3B** (4-bit NF4, ~2GB VRAM, on-device)
- **Gemini 2.5 Flash** (API)
- **GPT-4o** (API)

The local 4-bit Qwen reranker achieves quality competitive with GPT-4o while costing nothing per query.

### Approach 3: Textual Inversion (CIReVL-style)

Decompose the problem into three stages:

1. **Perception:** Use a VLM to generate a detailed textual description of the reference image.
2. **Modification:** Use an LLM to apply the user's modification to that description, producing a target description.
3. **Retrieval:** Encode the target description with CLIP and retrieve nearest neighbors from the catalog.

This is a training-free approach inspired by CIReVL (Karthik et al., ICLR 2024). It loses visual information at the captioning step that the LLM cannot recover.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

## Project Structure

```text
composed-image-retrieval/
│
├── configs/                       # YAML experiment configs (one per approach)
│
├── src/
│   ├── data/                      # Fashion-IQ dataset loader & transforms
│   ├── models/                    # CLIP encoder, VLM reranker, captioner, LLM modifier
│   ├── retrieval/                 # FAISS index, fusion strategies, reranking & textual-inversion pipelines
│   ├── evaluation/                # Recall@K, NDCG, MRR + bootstrap CI evaluation
│   └── utils/                     # Seed, device, config, timing utilities
│
├── scripts/
│   ├── download_images.py         # Download Fashion-IQ images from Amazon URLs
│   ├── build_index.py             # Build FAISS index from catalog images
│   ├── run_approach1.py           # Embedding fusion experiments
│   ├── run_approach2.py           # VLM reranking experiments
│   ├── run_approach3.py           # Textual inversion experiments
│   └── evaluate.py                # Comparative evaluation + plot generation
│
├── notebooks/                     # 6 analysis notebooks (data exploration, per-approach, comparative)
├── demo/
│   └── app.py                     # Gradio interactive demo
│
└── requirements.txt
```

<p align="right">(<a href="#readme-top">back to top</a>)</p>

## Hardware Requirements

All local VLM/LLM models use **4-bit quantization (bitsandbytes NF4)**, enabling them to run on consumer GPUs.

| Component | VRAM | Notes |
|-----------|------|-------|
| CLIP ViT-H-14 | ~2GB | Embedding encoder |
| Qwen2.5-VL-3B (4-bit) | ~2GB | VLM for reranking and captioning |
| Qwen2.5-3B (4-bit) | ~2GB | LLM for text modification |

**Tested on:** NVIDIA RTX 4060 (8GB VRAM), 16GB RAM, Windows 11.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

## Getting Started

### Prerequisites

- Python 3.10+
- CUDA 12.1+ for GPU acceleration
- ~8GB VRAM for VLM/LLM approaches (Approach 1 alone runs on CPU)
- ~50GB disk for Fashion-IQ images + FAISS index

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/virtual457/composed-image-retrieval.git
cd composed-image-retrieval

# 2. Create a local environment
python -m venv venv
venv\Scripts\activate     # Windows
source venv/bin/activate  # Linux/Mac

# 3. Install PyTorch with CUDA support
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu121

# 4. Install remaining dependencies
pip install -r requirements.txt
```

### Dataset setup

**Annotations:**

```bash
mkdir -p data/fashion_iq/annotations
cd data/fashion_iq/annotations
git clone https://github.com/XiaoxiaoGuo/fashion-iq.git temp_fiq
cp temp_fiq/captions/cap.*.json .
cp temp_fiq/image_splits/split.*.json .
rm -rf temp_fiq
cd ../../..
```

**Images** (two methods):

```bash
# Method 1: Download from Amazon URLs (~42K images)
python scripts/download_images.py --output_dir data/fashion_iq/images --workers 16

# Method 2: Supplement with HuggingFace val split (ensures 100% val coverage)
python -c "
from datasets import load_dataset
from pathlib import Path
from tqdm import tqdm
ds = load_dataset('royokong/fashioniq_val_imgs', split='val')
save_dir = Path('data/fashion_iq/images')
save_dir.mkdir(parents=True, exist_ok=True)
for row in tqdm(ds, desc='Saving'):
    path = save_dir / f'{row[\"id\"]}.jpg'
    if not path.exists():
        row['img'].save(path, 'JPEG')
"
```

### Optional: API keys

For GPT-4o experiments:

```bash
export OPENAI_API_KEY=sk-your-key-here   # Linux/Mac
set OPENAI_API_KEY=sk-your-key-here      # Windows
```

<p align="right">(<a href="#readme-top">back to top</a>)</p>

## Usage

```bash
# Step 1: Build FAISS index (~25 min on GPU)
python scripts/build_index.py --config configs/approach1_fusion.yaml \
    --data_dir data/fashion_iq --output_dir results/index

# Step 2: Approach 1 — Embedding Fusion (~5 min)
python scripts/run_approach1.py --config configs/approach1_fusion.yaml \
    --data_dir data/fashion_iq --index_path results/index/fashion_iq_clip \
    --output_dir results/approach1

# Step 3: Approach 2 — VLM Reranking (~7 hours for 100 queries)
python scripts/run_approach2.py --config configs/approach2_rerank.yaml \
    --data_dir data/fashion_iq --index_path results/index/fashion_iq_clip \
    --output_dir results/approach2 --reranker qwen \
    --best_config results/approach1/best_config.json \
    --max_queries 100 --rerank_top_k 20

# Step 4: Approach 3 — Textual Inversion (~3 hours for 50 queries)
python scripts/run_approach3.py --config configs/approach3_textinv.yaml \
    --data_dir data/fashion_iq --index_path results/index/fashion_iq_clip \
    --output_dir results/approach3 --captioner qwen --modifier qwen \
    --max_queries 50

# Step 5: Generate evaluation charts and tables
python scripts/evaluate.py --results_dir results --output_dir results

# Step 6: Launch the interactive demo
python demo/app.py --light   # Approach 1 only (fast, low VRAM)
python demo/app.py           # All approaches
```

<p align="right">(<a href="#readme-top">back to top</a>)</p>

## Evaluation Metrics

- **Recall@K** (K=10, 50): is the target product in the top-K results?
- **NDCG@50:** Normalized Discounted Cumulative Gain over top 50.
- **MRR:** Mean Reciprocal Rank.
- **Per-category breakdown:** dress, shirt, toptee.
- **Latency:** wall-clock time per query.
- **Bootstrap 95% confidence intervals** on every metric.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

## References

- Wu et al., **"Fashion IQ: A New Dataset Towards Retrieving Images by Relative Natural Language Feedback."** *CVPR*, 2021.
- Karthik et al., **"Vision-by-Language for Training-Free Compositional Image Retrieval"** (CIReVL), *ICLR*, 2024.
- Liu et al., **"DeepFashion: Powering Robust Clothes Recognition and Retrieval with Rich Annotations."** *CVPR*, 2016.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

## Built With

- [PyTorch](https://pytorch.org/) — deep learning framework
- [open_clip](https://github.com/mlfoundations/open_clip) — CLIP ViT-H-14 encoder
- [FAISS](https://github.com/facebookresearch/faiss) — approximate nearest-neighbor search
- [Hugging Face Transformers](https://huggingface.co/docs/transformers) — Qwen2.5-VL-3B, Qwen2.5-3B
- [bitsandbytes](https://github.com/TimDettmers/bitsandbytes) — 4-bit NF4 quantization
- [Gradio](https://www.gradio.app/) — interactive demo UI
- [WandB](https://wandb.ai/) — experiment tracking
- [Gemini API](https://ai.google.dev/) and [OpenAI API](https://platform.openai.com/) — VLM reranking baselines

<p align="right">(<a href="#readme-top">back to top</a>)</p>

## Contact

**Chandan Gowda K S**
- Email: chandan.keelara@gmail.com
- LinkedIn: [Chandan Gowda K S](https://www.linkedin.com/in/chandan-gowda-k-s-765194186/)
- Portfolio: [virtual457.github.io](https://virtual457.github.io/)

**Project Link:** [https://github.com/virtual457/composed-image-retrieval](https://github.com/virtual457/composed-image-retrieval)

<p align="right">(<a href="#readme-top">back to top</a>)</p>

<!-- MARKDOWN LINKS & IMAGES -->
[contributors-shield]: https://img.shields.io/github/contributors/virtual457/composed-image-retrieval.svg?style=for-the-badge
[forks-shield]: https://img.shields.io/github/forks/virtual457/composed-image-retrieval.svg?style=for-the-badge
[stars-shield]: https://img.shields.io/github/stars/virtual457/composed-image-retrieval.svg?style=for-the-badge
[issues-shield]: https://img.shields.io/github/issues/virtual457/composed-image-retrieval.svg?style=for-the-badge
[contributors-url]: https://github.com/virtual457/composed-image-retrieval/graphs/contributors
[forks-url]: https://github.com/virtual457/composed-image-retrieval/network/members
[stars-url]: https://github.com/virtual457/composed-image-retrieval/stargazers
[issues-url]: https://github.com/virtual457/composed-image-retrieval/issues
