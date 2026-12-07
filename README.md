# RD-DV-Fusion

Code for the paper **"RD-DV-Fusion: Reduced-Dimensional Dual-View Fusion"**.

RD-DV-Fusion classifies medical images with four **frozen** foundation models (ResNet50, DINOv2 ViT-B/14, BiomedCLIP ViT-B/16, CLIP ViT-B/16) without any fine-tuning:

1. The four embeddings are concatenated and standardized (3,840 features).
2. Two reduced views are built from the same vector:
   - **ANOVA view:** the 1,536 features with the highest ANOVA F-score.
   - **Hybrid view:** 192 principal components + 192 original features selected by the quantum-inspired **BGWO–QIEA** algorithm (frequency ensemble over 30 runs).
3. Each view is classified by a small MLP and the two predictions are fused at the decision level with class-wise weights.

The final model uses 1,920 inputs (RD-DV-Fusion) or 960 inputs (RD-DV-Fusion-Lite) and about 1 M trainable parameters.

## Repository contents

| Path | Description |
|---|---|
| `RD_DV_Fusion.ipynb` | Single notebook that reproduces every table and figure of the paper |
| `requirements.txt` | Python packages |

> Code comments and printed messages in the notebook are in Turkish. Section titles state which table or figure each cell produces.

## Requirements

- A CUDA GPU (the notebook assumes `cuda`). All experiments in the paper were run on Google Colab with a single NVIDIA A100 (40 GB).
- Python packages listed in `requirements.txt`. On Colab only `medmnist` and `open_clip_torch` need to be installed; the first cell of the notebook does this.
- `aria2` is used for downloads when available (the first cell installs it on Colab).

## Data

Nothing has to be downloaded manually.

- **MedMNIST+ (224 × 224), 11 two-dimensional datasets** are downloaded from the official Zenodo record by Section 2.1. ChestMNIST is excluded because it is multi-label.
- **Kvasir v2** is downloaded from the Simula server by Section 2.1 and split 70 / 10 / 20 (stratified, seed 0).

## How to run

Open `RD_DV_Fusion.ipynb` in Google Colab with a GPU runtime. All paths derive from the `BASE` variable in Section 1 (default: `/content/drive/MyDrive/fs_benchmark`); change it if needed.

**Sections 1–3 must be run in every session** (setup, data, helper functions). Then run the remaining cells in order.

Every experiment cell writes its results to `BASE/final/*.jsonl` and **resumes where it stopped** if the session is interrupted. Feature extraction and the searches of Section 4 are the longest steps; each final-model experiment of Section 5 takes roughly 15–30 minutes on an A100.

## Which section produces which result

| Result in the paper | Notebook section |
|---|---|
| Table 3 (datasets) | 2.3 |
| Table 4, Table 20 (foundation models, inference cost) | 6 |
| Table 6 (average results) | 5.1, 5.5 |
| Table 7, Table 9 (per-dataset results, comparison with MedFuse and BioFuse) | 5.3 |
| Table 10 (dimension reduction), Figure 2 | 5.1, 7.1 |
| Table 11 (source of the gain) | 5.6 |
| Table 12 (fusion weighting) | 5.7 |
| Table 13 (final results with five selectors) | 5.2 |
| Table 14 (search accuracy, standalone accuracy, selection stability) | 4.5, 4.6, 4.7 |
| Table 15 (BGWO–QIEA vs. QIEA), Figure 3 | 4.6, 4.7, 4.8, 4.10, 7.2 |
| Table 16 (BGWO–QIEA vs. BGWO, convergence efficiency) | 4.9 |
| Table 17 (comparison with classical feature selection) | 4.4 |
| Table 18 (classical-filter control) | 5.8 |
| Table 19 (view classifier) | 5.4 |
| External dataset (Kvasir v2) | 5.9 |

Tables 1, 2 and 5 and Figure 1 (workflow diagram) are not produced by the code.

> Some internal labels and output file names in the code still contain the earlier working name "DVQ". This does not affect the results.

## Experimental protocol in brief

- Official MedMNIST+ splits. Feature selection, classifier training and fusion weights use only the training and validation sets. The view sizes and the view classifier were chosen by comparing test results, as stated in the paper.
- Search space: the 768 features with the highest ANOVA score. Fitness: 5-fold cross-validated ridge accuracy on a stratified training subset of at most 5,000 samples.
- Every metaheuristic uses 20 individuals × 200 iterations and 30 independent runs per dataset and budget (1 %, 2 %, 5 %, 10 % of 3,840 features).
- MLP settings are fixed for all datasets (one hidden layer of 512 units, ReLU, dropout 0.3, AdamW, early stopping on the validation loss). Results are averages over five seeds.
- Statistical tests: Friedman and two-sided Wilcoxon signed-rank tests over the 11 datasets, with Holm correction.
