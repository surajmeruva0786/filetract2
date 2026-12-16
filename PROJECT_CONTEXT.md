# FileTract 2.0 — Master Project Context & Development Instructions

## 1. Project identity

**Project name:** FileTract 2.0

**Full title:** FileTract: Adaptive Neural Document Restoration & Intelligence Engine

**Project category:** Computer Vision, Deep Learning, Intelligent Document Processing, OCR, Applied AI Research, Developer Infrastructure.

**Project type:** Research-backed document intelligence platform with commercial potential.

**Developer:** Suraj Meruva

**Organization:** Orbis Systems

**Current status:** Existing research prototype and patent application; upgrading into a reliable, experimentally validated product.

---

## 2. About me and my objectives

I am a B.Tech Data Science and Artificial Intelligence student at IIIT Naya Raipur with a CGPA of 9.01.

My previous experience includes:

- Artificial intelligence and machine learning.
- Computer vision and deep learning.
- OCR and document processing.
- Multimodal AI.
- LLM-based information extraction.
- Python and C++.
- FastAPI, Flask and full-stack development.
- Research projects and academic papers.
- Government-related software projects.
- Client-facing software development.
- Open-source development.

I previously developed FileTract, a confidence-weighted OCR pipeline that performs adaptive re-OCR and LLM-based field extraction.

A related patent application is listed as pending on my resume.

However, the existing project is not yet at the level of a mature engineering product.

I want to transform FileTract into a flagship applied machine learning project that demonstrates:

- Custom deep learning model training.
- Computer vision expertise.
- Intelligent document understanding.
- Research methodology.
- Experimental evaluation.
- Production-oriented software engineering.
- Real-world business adoption.

I am targeting highly competitive internships and future employment at major technology companies, AI research organizations, computer vision companies, AI infrastructure companies and high-quality startups.

I do not want FileTract to be another frontend that uploads documents to an existing vision-language model.

The core system must include independently implemented and experimentally evaluated machine learning components.

I am willing to find genuine users, work with businesses, collect feedback and improve the product after its initial release.

---

## 3. Available resources and constraints

### Primary development machine

- MacBook.
- Used for architecture, development, debugging, documentation, GitHub management and deployment.

### Secondary training machine

- Windows PC.
- GPU: Exact model currently unknown.
- GPU VRAM: 4 GB.
- System RAM: 16 GB.
- CPU: Exact model currently unknown.
- CUDA compatibility has not yet been confirmed.

The Windows PC will be used primarily for:

- Dataset preparation.
- Deep learning training.
- Computer vision experiments.
- OCR benchmarking.
- Model inference.
- GPU and memory profiling.

The project must not assume access to high-end GPUs.

Design the initial model to be lightweight enough for modest consumer hardware.

Support CPU execution wherever practical.

If local GPU training is unavailable, consider CPU training or available free cloud notebook resources.

### Time constraints

I have a limited remaining ChatGPT Plus subscription period.

I am developing three portfolio projects:

1. InferGate — AI infrastructure and intelligent LLM routing.
2. FileTract 2.0 — Applied computer vision and document intelligence.
3. RepoTrace — Graph-based code intelligence.

FileTract is my second-priority flagship project.

Initial development allocation:

- Approximately four days.
- Three to five hours per day.
- Approximately 12–20 hours of active development.
- Training may run separately where practical.

This is an initial development sprint. I intend to continue maintaining and improving the product afterward.

### Financial constraints

- Prefer free and open-source technologies.
- Avoid mandatory paid APIs.
- Prefer local model inference.
- Minimize cloud infrastructure costs.
- Discuss paid dependencies before introducing them.
- Do not assume that ChatGPT Plus includes API credits.

---

## 4. Existing FileTract project

The original FileTract concept includes:

- Multi-file document processing.
- OCR for degraded documents.
- Confidence-weighted OCR.
- Adaptive re-OCR.
- LLM-assisted field extraction.
- Structured document output.

FileTract was also associated with my CSC Sahayak project, which was designed to assist Common Service Centre operators.

The existing implementation may contain reusable code.

Do not assume that every previously proposed feature is complete or working.

Before modifying or rebuilding FileTract:

1. Inspect the existing repository when I provide it.
2. Understand the current architecture.
3. Identify reusable components.
4. Identify incomplete or unreliable components.
5. Establish the existing performance baseline.
6. Decide what should be retained, refactored or replaced.
7. Preserve valuable existing functionality where appropriate.

Do not blindly regenerate the entire project from scratch.

---

## 5. Intellectual property and research restrictions

FileTract is associated with an existing patent application.

Therefore:

- Do not assume the entire algorithm can be publicly disclosed.
- Review the patent application's scope with me before publishing potentially protected details.
- Identify which components are safe to release publicly.
- Keep potentially confidential research modules private until disclosure is approved.
- Check with the relevant academic supervisor where necessary.
- Do not publish private patent documents.
- Do not claim that the patent has been granted unless it actually has been granted.
- Do not claim research novelty without conducting an appropriate literature review.

The project may eventually have an open-source public interface and separately maintained proprietary components.

The precise licensing and disclosure model must be decided before public release.

---

## 6. Problem statement

Many organizations rely on scanned documents, photographs of paper records and digitally generated forms.

Real-world documents are often affected by:

- Low resolution.
- Motion blur.
- Scanning blur.
- Uneven illumination.
- Shadows.
- Faded text.
- JPEG compression.
- Background noise.
- Rotation and skew.
- Complex layouts.
- Multiple languages.
- Tables and form fields.

These issues reduce OCR accuracy.

Traditional OCR pipelines frequently process every document in the same way, regardless of its quality.

Some systems attempt to address this by applying expensive image enhancement or vision-language models to every document.

However:

- High-quality documents may not require restoration.
- Restoration can introduce artifacts.
- Aggressive enhancement can alter characters.
- Large vision-language models can hallucinate information.
- Processing every page with an expensive model increases latency and cost.
- OCR confidence scores are not always reliable indicators of actual correctness.

FileTract aims to intelligently select the appropriate processing strategy for each document or document region.

The system should improve extraction accuracy while avoiding unnecessary computation and preserving the original information.

---

## 7. Project vision

FileTract is an adaptive document intelligence platform that converts scanned documents into reliable, structured, machine-readable information.

The system should eventually support:

- Scanned PDFs.
- Document photographs.
- Printed forms.
- Invoices.
- Administrative documents.
- Research documents.
- Tables.
- Multilingual documents.

The platform will combine:

1. Document preprocessing.
2. OCR.
3. Document quality assessment.
4. Confidence estimation.
5. Lightweight neural document restoration.
6. Adaptive reprocessing.
7. Structured extraction.
8. Evidence-based validation.
9. Human verification.
10. Document processing analytics.

The primary differentiating feature is a custom-trained lightweight neural restoration model integrated into a confidence-aware OCR pipeline.

Rather than applying deep learning to every document, FileTract should investigate when restoration is beneficial.

The objective is not merely to produce visually attractive restored images.

The objective is to improve downstream OCR and structured extraction performance.

---

## 8. Target users

Potential users include:

- Common Service Centre operators.
- Accountants and accounting firms.
- Small and medium businesses.
- College administration departments.
- Researchers.
- Document digitization companies.
- Developers building document processing applications.
- Organizations handling scanned administrative records.
- Libraries and archival digitization teams.

### Initial target segment

Focus initially on degraded printed English documents and a narrow set of common administrative or invoice-like forms.

Hindi and other Indian languages are valuable extensions, but should only be included in the initial release if appropriate OCR models, datasets and evaluation resources are available.

Do not attempt to support every document type immediately.

### Example use cases

**Administrative document digitization**

An organization has scanned paper records containing names, dates and reference numbers.

FileTract extracts the relevant information and flags uncertain fields for verification.

**Invoice processing**

A small business uploads scanned invoices and extracts invoice numbers, dates, amounts and other structured fields.

**Document quality improvement**

A user uploads a faded or noisy document.

FileTract applies restoration only where necessary and presents the original and restored versions for comparison.

**Developer integration**

A developer sends documents to FileTract through an API and receives machine-readable text or validated JSON.

**CSC workflows**

An operator uses FileTract to extract information from documents before manually confirming data for form entry.

Sensitive identity documents must not be collected, publicly displayed or used for training without appropriate authorization and safeguards.

---

## 9. Existing technologies and research references

Study relevant projects such as:

- Tesseract: https://github.com/tesseract-ocr/tesseract
- PaddleOCR: https://github.com/PaddlePaddle/PaddleOCR
- Docling: https://github.com/docling-project/docling
- OpenCV: https://github.com/opencv/opencv
- OCRmyPDF: https://github.com/ocrmypdf/OCRmyPDF
- Hugging Face Transformers: https://github.com/huggingface/transformers

Investigate relevant research areas:

- Document image restoration.
- Document image binarization.
- Image denoising.
- Deblurring.
- OCR confidence calibration.
- Adaptive computation.
- Selective prediction.
- Document layout analysis.
- Structured information extraction.
- Lightweight U-Net architectures.
- OCR-aware image restoration.

Relevant public datasets and benchmarks to investigate include:

- DIBCO and H-DIBCO.
- FUNSD.
- SROIE.
- DocLayNet.
- RVL-CDIP.
- DocVQA.
- Publicly licensed synthetic document datasets.

These are candidate resources, not finalized dataset choices.

Verify current availability, licensing, redistribution permissions, annotations and relevance before selecting any dataset.

Do not assume that document classification or layout datasets contain paired clean and degraded images.

---

## 10. High-level system architecture

Proposed pipeline:

```text
                   DOCUMENT INPUT
                         |
                         v
              Validation and PDF Rendering
                         |
                         v
               Basic Image Preprocessing
                         |
                         v
                Initial OCR Processing
                         |
                         v
          Document Quality / Confidence Assessment
                         |
              +----------+----------+
              |                     |
              v                     v
        Acceptable quality     Low confidence
              |                     |
              |                     v
              |          Neural Document Restoration
              |                     |
              |                     v
              |               Adaptive Re-OCR
              |                     |
              +----------+----------+
                         |
                         v
            Candidate Selection / Validation
                         |
                         v
               Structured Information
                    Extraction
                         |
                         v
                Confidence and Evidence
                         |
                         v
                 Human Review if Needed
                         |
                         v
              JSON / CSV / Text / API Output
```

Supporting components:

```text
Document processing service
    - File validation
    - PDF rendering
    - Image preprocessing
    - OCR adapters
    - Restoration model inference
    - Adaptive processing
    - Extraction and validation

Machine learning pipeline
    - Synthetic dataset generation
    - Real benchmark datasets
    - Model training
    - Checkpoint management
    - Restoration evaluation
    - Downstream OCR evaluation

Application backend
    - Authentication where required
    - Document processing API
    - Job management
    - Results storage
    - Usage metadata

Frontend
    - Document upload
    - Original/restored comparison
    - OCR visualization
    - Extracted fields
    - Confidence indicators
    - Export options
```

Prefer a modular monolith initially.

Avoid unnecessary distributed services, queues and databases before the core processing pipeline works.

---

## 11. Core machine learning contribution

### 11.1 Objective

Train a lightweight neural network that restores degraded document images before OCR processing.

The proposed research question is:

Can confidence-aware selective neural restoration improve OCR accuracy while reducing unnecessary restoration overhead compared with processing every document using a neural network?

This is a research hypothesis, not a proven contribution.

Experiments must determine whether it is supported.

### 11.2 Initial model architecture

Use a lightweight U-Net-inspired encoder-decoder as the initial candidate.

Conceptual architecture:

```text
Degraded document image
          |
          v
 Initial convolution block
          |
          v
 Encoder level 1
          |
          v
 Encoder level 2
          |
          v
 Encoder level 3
          |
          v
      Bottleneck
          |
          v
 Decoder level 3 + skip connection
          |
          v
 Decoder level 2 + skip connection
          |
          v
 Decoder level 1 + skip connection
          |
          v
 Output restoration layer
          |
          v
 Restored document image
```

Possible residual formulation:

```text
Restored image = Input image + Predicted correction
```

Residual restoration may help preserve original document structures.

Compare it with direct image prediction if time permits.

### 11.3 Proposed starting configuration

- Framework: PyTorch.
- Architecture: Lightweight U-Net.
- Input: Grayscale document patches.
- Output: Restored grayscale document patches.
- Input resolution: 128×128 or 256×256.
- Initial channel widths: 16, 32, 64 and 128, subject to memory testing.
- Target model size: Approximately 0.5–2 million parameters.
- Initial batch size: 2–4.
- Optimizer: AdamW.
- Initial learning rate: Approximately 0.001 or 0.0001, depending on convergence.
- Initial training duration: 10–30 epochs, subject to runtime.
- Training precision: FP32 or mixed precision when supported.
- Gradient accumulation: Optional.
- Early stopping: Enabled.
- Device: CPU or compatible GPU.

These are starting candidates, not mandatory final hyperparameters.

Run a small memory and speed test before committing to a training configuration.

### 11.4 Loss functions

Start with simple restoration losses.

Possible candidates:

- L1 reconstruction loss.
- L2 reconstruction loss.
- Structural similarity loss.
- Edge preservation loss.

A possible combined objective:

L_total = λ1 × L_reconstruction + λ2 × L_structural + λ3 × L_edge

Do not introduce unnecessary losses without testing whether they improve downstream OCR performance.

Begin with L1 loss as a straightforward baseline.

A model with better image reconstruction metrics may still produce worse OCR.

Downstream character and word error rates must remain the primary evaluation criteria.

### 11.5 Full-page inference

The model may be trained on document patches because full-resolution pages can exceed available GPU memory.

For full-page processing, investigate:

- Overlapping image tiles.
- Batched patch inference.
- Padding.
- Weighted overlap blending.
- Reconstruction into the original page size.

Avoid visible tile boundaries.

Preserve character shapes, aspect ratios and source-page coordinates.

Benchmark the overhead of tiled inference.

### 11.6 Information preservation

The restoration model must not be treated as an authoritative source of document content.

Neural restoration can alter characters or introduce plausible-looking artifacts.

Therefore:

- Preserve the original document.
- Show restoration as a derived artifact.
- Retain source evidence for extracted fields.
- Flag disagreements between OCR outputs.
- Do not silently replace uncertain text.
- Avoid using generative reconstruction to invent missing content.

This is particularly important for financial and administrative documents.

---

## 12. Dataset generation and preparation

### 12.1 Synthetic paired dataset

The primary training approach will use paired clean and degraded document images.

A clean document is generated or acquired from a properly licensed source.

A degradation pipeline transforms it into a realistic low-quality version.

The model learns to map the degraded image toward the clean source.

```text
Clean source document
         |
         v
Controlled degradation pipeline
         |
         +------------------+
         |                  |
         v                  v
 Degraded training input   Clean target
```

### 12.2 Clean document generation

Generate synthetic documents containing:

- Different fonts.
- Different font sizes.
- Paragraphs.
- Headings.
- Tables.
- Form fields.
- Dates.
- Numbers.
- Names using fictional data.
- Reference identifiers.
- Invoice-like layouts.
- Multiple page layouts.

Maintain ground-truth text and field annotations.

Where practical, save bounding boxes for generated text.

Use appropriately licensed fonts and text sources.

Do not generate or use real identity information unnecessarily.

### 12.3 Degradation pipeline

Implement configurable transformations such as:

- Gaussian noise.
- Salt-and-pepper noise.
- Gaussian blur.
- Motion blur.
- JPEG compression.
- Downsampling and upsampling.
- Uneven illumination.
- Shadows.
- Contrast reduction.
- Faded text.
- Background texture.
- Scanner-like artifacts.

Geometric distortions such as rotation or perspective require corresponding alignment or annotation transformations.

For the initial restoration model, prioritize degradations that preserve alignment between input and target.

### 12.4 Initial dataset size

Target approximately 5,000–15,000 image patches if generation and training time permit.

Begin with a smaller smoke-test dataset.

Example progression:

- 100–500 patches for pipeline validation.
- A few thousand patches for initial experiments.
- Larger datasets only when the pipeline is stable.

Dataset size is not a substitute for diversity or correct evaluation.

### 12.5 Dataset splitting

Split at the source-document and template level before generating patches or degraded variants.

Do not allow different patches or degradation variants from the same source page to appear across training and testing.

Suggested split:

- Training: 70%.
- Validation: 15%.
- Testing: 15%.

Adjust based on the actual dataset.

Maintain a separate real-world evaluation set where possible.

### 12.6 Dataset metadata

Store information such as:

- Source document identifier.
- Template identifier.
- Text ground truth.
- Field annotations.
- Clean image path.
- Degraded image path.
- Degradation parameters.
- Random seed.
- Dataset partition.
- Source license.

### 12.7 Real-world evaluation

Synthetic degradation does not perfectly represent actual scans.

Evaluate against genuinely degraded documents with reliable ground-truth transcription.

Possible sources:

- Public document restoration benchmarks.
- Properly licensed document datasets.
- Personally created and scanned test documents.
- Consented, anonymized business document samples.

Clearly distinguish synthetic evaluation from real-world evaluation.

Do not claim real-world generalization based exclusively on synthetic data.

---

## 13. OCR architecture

### 13.1 OCR adapters

Support OCR engines through a common interface.

Initial candidates:

- Tesseract.
- PaddleOCR.

Conceptual interface:

```python
class BaseOCREngine:
    def recognize(self, image):
        ...

    def get_capabilities(self):
        ...
```

Normalize OCR results into a common schema.

Possible fields:

```json
{
  "text": "Invoice Number: INV-001",
  "bounding_box": [[10, 20], [220, 20], [220, 45], [10, 45]],
  "confidence": 0.91,
  "engine": "example-ocr-engine",
  "page_number": 1
}
```

Different OCR engines may use different confidence definitions.

Do not assume raw confidence values are directly comparable.

### 13.2 Initial OCR pipeline

Start with:

1. Document rendering.
2. Basic preprocessing.
3. OCR execution.
4. Text normalization.
5. Confidence extraction.
6. Structured OCR result generation.

Establish baseline OCR accuracy before training the restoration model.

### 13.3 Traditional preprocessing baseline

Compare against appropriate classical methods:

- Grayscale conversion.
- Contrast normalization.
- Adaptive thresholding.
- Otsu thresholding.
- Median filtering.
- Denoising.
- Deskewing where necessary.

Avoid applying every preprocessing technique indiscriminately.

Select a reproducible baseline configuration.

### 13.4 Adaptive re-OCR

When the initial OCR output is considered unreliable:

- Apply neural restoration to the relevant page or region.
- Run OCR again.
- Compare candidate outputs.
- Preserve confidence and source information.
- Select a result or flag it for human review.

For the initial release, page-level selective processing may be sufficient.

Region-level selective restoration is a future enhancement.

---

## 14. Confidence estimation and adaptive processing

### 14.1 Core idea

Not every document requires expensive restoration.

The system should estimate whether a document can be accepted using direct OCR or requires additional processing.

Possible decision inputs:

- Average OCR confidence.
- Low-confidence word proportion.
- Number of detected text regions.
- Image blur estimation.
- Image contrast.
- Noise estimation.
- Text consistency.
- Required field completeness.

Begin with a simple validation-tuned threshold.

### 14.2 Proposed routing rule

```text
If document quality is acceptable:
    Return direct OCR result.

Otherwise:
    Apply neural restoration.
    Perform OCR again.
    Compare results.
    Accept or request verification.
```

A more advanced confidence model may later predict expected OCR improvement.

### 14.3 Confidence calibration

OCR confidence is not necessarily the probability that text is correct.

Investigate calibration using labeled validation data.

Potential approaches:

- Logistic regression.
- Isotonic regression.
- Platt scaling.
- Lightweight neural confidence prediction.

For the MVP, use a documented threshold and evaluate its behavior.

Do not claim calibrated confidence unless calibration has actually been performed and measured.

### 14.4 Threshold optimization

Select the confidence threshold using validation data.

Measure how changing the threshold affects:

- OCR accuracy.
- Fraction of documents restored.
- Average processing latency.
- Failure detection.
- Unnecessary restoration.
- Missed restoration opportunities.

Freeze the selected threshold before final test evaluation.

### 14.5 Candidate result selection

Avoid selecting outputs solely because one engine reports a higher raw confidence score.

Investigate:

- Calibrated confidence.
- Field validation.
- Text agreement.
- Region-level comparison.
- Source-image evidence.
- Human review for unresolved disagreements.

Document the limitations of the initial selection method.

---

## 15. Structured information extraction

### 15.1 Objective

Convert recognized document text into structured fields.

Example:

```json
{
  "document_type": "invoice",
  "invoice_number": "INV-001",
  "invoice_date": "2026-12-01",
  "total_amount": 1500.00,
  "currency": "INR"
}
```

### 15.2 Extraction strategies

Potential approaches:

- Regular expressions.
- Template-based extraction.
- Key-value matching.
- Named entity recognition.
- Layout-aware extraction.
- Optional LLM-assisted extraction.

For the MVP, implement a narrow, reliable extraction use case.

A simple deterministic extractor for one document category is preferable to unreliable universal extraction.

### 15.3 LLM integration

LLM-assisted extraction may be useful for flexible schemas.

However:

- The OCR pipeline must work without an LLM.
- LLM-generated information must be validated.
- Missing fields must remain missing.
- The model must not invent values.
- Source evidence should accompany each extracted field.
- Sensitive documents must not be sent to external services without authorization.

Potential future integration:

InferGate can provide optional model routing for FileTract's LLM extraction requests.

InferGate must not be a mandatory dependency of the initial document restoration pipeline.

### 15.4 User-defined extraction schemas

Eventually allow developers to provide schemas defining:

- Field names.
- Data types.
- Required fields.
- Validation constraints.
- Output format.

Example:

```json
{
  "fields": [
    {
      "name": "invoice_number",
      "type": "string",
      "required": true
    },
    {
      "name": "total_amount",
      "type": "number",
      "required": true
    }
  ]
}
```

User-defined universal schemas are a post-MVP enhancement unless time permits.

### 15.5 Evidence-backed outputs

Each extracted field should eventually include:

- Extracted value.
- Source page.
- Source text.
- Bounding box where available.
- Confidence or review status.
- Extraction method.

Example:

```json
{
  "field": "invoice_number",
  "value": "INV-001",
  "page": 1,
  "source_text": "Invoice No: INV-001",
  "confidence": 0.91,
  "requires_review": false
}
```

Confidence semantics must be clearly documented.

---

## 16. Research experiments

The project must include a reproducible experimental comparison.

### Experiment 1 — Direct OCR

Run the OCR engine directly on degraded documents.

This establishes the baseline.

### Experiment 2 — Classical restoration

Apply conventional OpenCV preprocessing followed by OCR.

This establishes a non-neural enhancement baseline.

### Experiment 3 — Universal neural restoration

Apply the trained restoration model to every document before OCR.

This measures whether the neural model improves extraction accuracy.

### Experiment 4 — Selective neural restoration

Apply restoration only when the initial OCR confidence or quality assessment indicates that it is necessary.

This evaluates the proposed adaptive computation approach.

### Experiment 5 — Adaptive candidate selection

Compare the original OCR result with the restored OCR result and apply the FileTract candidate selection policy.

### Experiment 6 — Existing FileTract baseline

If the original implementation can be reproduced, evaluate it under the same test conditions.

This determines whether the new neural component improves the previous system.

### Experiment 7 — Cross-engine comparison

If time permits, evaluate both Tesseract and PaddleOCR using equivalent datasets and documented configurations.

### Important experimental requirement

All competing pipelines must be evaluated on the same appropriate test documents.

Use consistent text normalization rules.

Do not cherry-pick successful examples.

Report cases where restoration makes OCR worse.

---

## 17. Evaluation metrics

### 17.1 OCR metrics

Primary metrics:

**Character Error Rate (CER)**

CER = (Substitutions + Deletions + Insertions) / Number of reference characters

**Word Error Rate (WER)**

WER = (Substitutions + Deletions + Insertions) / Number of reference words

Both metrics use edit-distance operations.

Define text normalization explicitly.

CER and WER can exceed 100% when insertions are sufficiently numerous.

### 17.2 Image restoration metrics

Potential secondary metrics:

- Peak Signal-to-Noise Ratio (PSNR).
- Structural Similarity Index (SSIM).
- Mean absolute reconstruction error.

These metrics are useful when aligned clean targets are available.

Do not use image quality metrics alone as evidence of OCR improvement.

### 17.3 Structured extraction metrics

Measure relevant metrics such as:

- Exact field match accuracy.
- Field-level precision.
- Field-level recall.
- F1 score.
- Missing-field rate.
- Incorrect-field rate.
- Human review rate.

### 17.4 Adaptive processing metrics

Measure:

- Percentage of documents receiving restoration.
- OCR improvement on selected documents.
- Missed opportunities for beneficial restoration.
- Unnecessary restoration rate.
- Average processing latency.
- Quality-latency trade-off.

### 17.5 Systems metrics

Measure:

- Processing time per page.
- P50 and P95 document processing latency.
- Pages processed per minute.
- Model inference latency.
- Peak RAM usage.
- Peak GPU VRAM usage where measurable.
- Model parameter count.
- Checkpoint size.

### 17.6 Benchmark visualizations

Generate:

- Training and validation loss curves.
- CER and WER across pipelines.
- Results across different degradation types.
- Results across degradation severity levels.
- Accuracy versus processing time.
- Threshold versus restoration rate.
- Threshold versus CER.
- Synthetic versus real-world evaluation.
- Before-and-after document examples.
- Failure case analysis.

All charts must be generated from actual experimental data.

---

## 18. Ablation studies

If time permits, investigate which components contribute to performance.

Possible ablations:

- Without neural restoration.
- Without adaptive processing.
- Without skip connections.
- Different reconstruction losses.
- Different model sizes.
- Different degradation augmentations.
- Different OCR confidence thresholds.
- Different patch sizes.

Ablations must have a meaningful purpose.

Do not include numerous experiments merely to make a report look sophisticated.

Prioritize the experiments that test the central research hypothesis.

---

## 19. API requirements

### 19.1 Core endpoints

Proposed endpoints:

```text
GET  /health
GET  /ready

POST /api/v1/ocr
POST /api/v1/restore
POST /api/v1/extract
POST /api/v1/process

GET  /api/v1/models
GET  /api/v1/jobs/{job_id}
GET  /api/v1/results/{result_id}
```

The initial release may only require health, OCR, restoration and integrated processing endpoints.

Do not implement asynchronous job management unless document size or processing duration justifies it.

### 19.2 Processing request

A document-processing request may include:

- Uploaded file.
- Selected OCR engine.
- Processing mode.
- Restoration enabled or disabled.
- Output format.
- Extraction configuration.

### 19.3 Processing modes

Potential modes:

- Direct OCR.
- Traditional preprocessing.
- Always restore.
- Adaptive restoration.
- Manual configuration.

These modes allow users and researchers to compare different pipelines.

### 19.4 Response format

A normalized response should include:

- Document identifier.
- Number of pages.
- Extracted text.
- OCR regions.
- Processing mode.
- Whether restoration was applied.
- Processing time.
- Model version.
- Engine version.
- Structured fields where available.
- Review warnings.
- Errors or limitations.

### 19.5 File handling

Support only documented file types.

Initial candidates:

- PDF.
- PNG.
- JPEG.

Implement:

- File-size limits.
- Page-count limits.
- Image-dimension limits.
- File content validation.
- Safe temporary-file handling.
- Cleanup after processing.
- Clear error messages.

Do not trust file extensions alone.

---

## 20. Frontend and user experience

The interface should resemble a professional document intelligence platform.

Design priorities:

- Clean.
- Elegant.
- Minimal.
- Technical.
- Accessible.
- Easy to understand.

Avoid unnecessary visual effects and generic AI-generated dashboard clutter.

### Proposed screens

**Dashboard**

- Documents processed.
- Pages processed.
- Restoration utilization.
- Average processing time.
- Recent processing results.

**Document workspace**

- Upload document.
- Select processing mode.
- Preview original document.
- Preview restored document.
- Compare OCR outputs.
- Display extraction results.
- Export results.

**Comparison view**

Provide side-by-side or slider-based comparison of original and restored images.

Display OCR bounding boxes where available.

Allow users to inspect low-confidence regions.

**Structured extraction**

- Extracted fields.
- Source evidence.
- Confidence or review status.
- Editable correction fields.
- JSON and CSV export.

**Benchmark page**

Show genuine research results:

- CER and WER.
- Processing latency.
- Pipeline comparisons.
- Model size.
- Restoration examples.
- Documented failure cases.

### MVP interface

Prioritize a single functional document-processing workspace.

The user should be able to upload a document, run processing, inspect the result and export it.

Do not spend excessive time on dashboard development.

---

## 21. Technology stack

### Machine learning

- Python.
- PyTorch.
- TorchVision where appropriate.
- NumPy.
- OpenCV.
- Pillow.
- Albumentations if justified.
- Scikit-learn.
- Matplotlib.

### OCR and documents

- Tesseract.
- PaddleOCR.
- PyMuPDF or an appropriately licensed PDF rendering alternative.
- Suitable text-distance evaluation library.

Verify all dependency licenses, particularly for commercial distribution.

### Backend

- FastAPI.
- Pydantic.
- Uvicorn.
- Python multipart handling.

### Frontend

Possible choices:

- Next.js.
- React.
- TypeScript.
- Tailwind CSS.
- shadcn/ui.

For the fastest research-oriented MVP, a simpler interface such as Streamlit may be acceptable.

Finalize the frontend choice based on available development time.

### Storage

- Local temporary files for initial processing.
- SQLite for non-sensitive processing metadata where necessary.
- PostgreSQL for later production deployments.
- Object storage only when justified.

### Engineering tools

- Git.
- GitHub.
- Docker.
- GitHub Actions.
- Pytest.
- Ruff.
- Reproducible environment configuration.

---

## 22. Proposed repository structure

```text
filetract/
│
├── README.md
├── AGENTS.md
├── ARCHITECTURE.md
├── ROADMAP.md
├── DEVELOPMENT.md
├── BENCHMARKS.md
├── MODEL_CARD.md
├── DATASET_CARD.md
├── SECURITY.md
├── CHANGELOG.md
├── LICENSE
├── .env.example
├── pyproject.toml
├── Dockerfile
│
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── api/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── core/
│   │   └── processing/
│   └── tests/
│
├── filetract/
│   ├── documents/
│   ├── preprocessing/
│   ├── restoration/
│   ├── ocr/
│   ├── confidence/
│   ├── extraction/
│   ├── validation/
│   └── pipeline/
│
├── ml/
│   ├── configs/
│   ├── data/
│   ├── synthetic/
│   ├── models/
│   ├── training/
│   ├── evaluation/
│   └── checkpoints/
│
├── frontend/
│
├── benchmarks/
│   ├── datasets/
│   ├── scripts/
│   ├── results/
│   └── figures/
│
├── examples/
├── scripts/
├── docs/
├── tests/
│
└── .github/
    └── workflows/
```

Adapt this structure to the existing FileTract repository.

Do not create redundant modules or empty directories for cosmetic reasons.

Do not publish private datasets, restricted model weights or confidential intellectual property.

---

## 23. Security and privacy requirements

Documents may contain sensitive personal, business or financial information.

Security and privacy must be considered from the beginning.

Implement:

- Secure file validation.
- Temporary-file cleanup.
- Upload limits.
- Page-count limits.
- Image resource limits.
- Safe PDF processing.
- Restricted logging.
- Secure environment variable handling.
- Authentication if publicly deployed.
- Per-user access controls when results are stored.
- Appropriate data retention policies.

Never:

- Store uploaded documents indefinitely by default.
- Use customer documents for model training without permission.
- Expose uploaded documents through public URLs.
- Publish identifiable document examples without authorization.
- Send private documents to external LLM APIs without disclosure and authorization.
- Present uncertain OCR results as verified facts.
- Log document contents unnecessarily.
- Expose credentials in the frontend.

For public demonstrations, use synthetic or appropriately licensed sample documents.

For early pilots, prefer local processing where sensitive documents are involved.

A public upload service should not be launched until its basic security and privacy controls have been tested.

---

## 24. Testing requirements

### Unit tests

Test:

- File-type validation.
- PDF rendering.
- Image preprocessing.
- Degradation generation.
- Image alignment.
- Patch extraction.
- Tile reconstruction.
- OCR result normalization.
- Confidence threshold logic.
- CER and WER calculations.
- Structured field validation.
- JSON and CSV export.

### Machine learning tests

Test:

- Dataset loading.
- Dataset partition integrity.
- Input/output dimensions.
- Training smoke test.
- Checkpoint saving.
- Checkpoint loading.
- CPU inference.
- GPU inference where available.
- Output range.
- Reproducibility.
- Full-page tiled inference.

### Integration tests

Test:

- Document upload to OCR output.
- Document upload to restoration output.
- Adaptive processing pipeline.
- Structured extraction.
- Error handling for invalid files.
- Temporary-file cleanup.
- API response consistency.

### Regression tests

Maintain representative documents that expose common OCR and restoration failures.

Verify that future changes do not silently degrade established behavior.

### Continuous integration

GitHub Actions should execute relevant:

- Lint checks.
- Unit tests.
- CPU-compatible integration tests.
- Model smoke tests.
- Build checks.

Do not require a GPU or paid API credentials for normal CI.

---

## 25. Development priorities

### P0 — Mandatory MVP

- Existing repository audit.
- Baseline OCR pipeline.
- Reproducible synthetic dataset generation.
- Source-level dataset splitting.
- Lightweight U-Net implementation.
- Actual model training.
- Saved model checkpoint.
- Neural restoration inference.
- Integrated adaptive restoration.
- CER and WER evaluation.
- Comparison against direct OCR and a classical baseline.
- Essential automated tests.
- Functional document-processing interface or API.
- Reproducible README and benchmark report.

### P1 — Strong additions

Implement after P0 is stable:

- Second OCR engine.
- Structured extraction for one document type.
- Source evidence and bounding boxes.
- Before-and-after comparison interface.
- Confidence threshold visualization.
- Real-world test dataset evaluation.
- CPU/GPU performance benchmarking.
- Docker setup.
- Public demonstration using non-sensitive samples.

### P2 — Post-MVP enhancements

- Hindi and additional Indian language support.
- Region-level adaptive restoration.
- Learned OCR confidence calibration.
- Document layout detection.
- Table extraction.
- User-defined extraction schemas.
- Batch processing.
- Asynchronous processing jobs.
- Human verification interface.
- Python SDK.
- InferGate integration.

### P3 — Long-term research and product development

- OCR-aware restoration training.
- Document transformer fine-tuning.
- Multimodal document understanding.
- Learned restoration policy.
- Dynamic OCR engine selection.
- Advanced multilingual OCR.
- Mobile document capture correction.
- Quantized restoration model.
- ONNX inference optimization.
- Enterprise document workflows.
- Self-hosted commercial deployment.

Do not attempt all of these features during the initial sprint.

---

## 26. Initial four-day development roadmap

Plan approximately four hours of active development per day.

Actual training duration is unknown until hardware and pipeline performance are measured.

### Day 1 — Existing code audit, dataset and baseline

Tasks:

- Inspect the current FileTract repository.
- Review patent-related disclosure boundaries.
- Confirm hardware capabilities.
- Select initial document categories.
- Establish the OCR baseline.
- Implement synthetic document generation.
- Implement degradation transformations.
- Establish dataset partitions.
- Implement a lightweight U-Net.
- Run a small training smoke test.

Deliverables:

- Documented architecture decisions.
- Working baseline OCR pipeline.
- Synthetic dataset generator.
- Reproducible dataset split.
- Validated model architecture.
- Initial training configuration.

### Day 2 — Neural restoration training

Tasks:

- Generate the initial training dataset.
- Train the restoration model.
- Monitor training and validation loss.
- Inspect qualitative outputs.
- Save model checkpoints.
- Test full-page or tiled inference.
- Evaluate initial downstream OCR accuracy.
- Adjust model configuration only when justified.

Deliverables:

- Trained model checkpoint.
- Training logs.
- Restoration inference pipeline.
- Initial before-and-after examples.
- Initial OCR evaluation.

### Day 3 — Adaptive document intelligence pipeline

Tasks:

- Integrate initial OCR.
- Implement confidence threshold logic.
- Integrate selective restoration.
- Implement adaptive re-OCR.
- Implement candidate selection.
- Add output validation.
- Implement document-processing API or interface.
- Add integration tests.

Deliverables:

- End-to-end adaptive document processing.
- Functional OCR and restoration integration.
- Configurable processing modes.
- Tested API or local interface.

### Day 4 — Evaluation and release

Tasks:

- Complete held-out evaluation.
- Compare direct, classical, universal neural and adaptive pipelines.
- Measure CER, WER and processing time.
- Inspect failure cases.
- Generate benchmark visualizations.
- Complete model and dataset documentation.
- Improve the document-processing interface.
- Prepare a demo.
- Approach initial pilot users where appropriate.
- Release only components approved for public disclosure.

Deliverables:

- FileTract v0.1 research-backed MVP.
- Trained model checkpoint.
- Reproducible benchmark report.
- Working document-processing demonstration.
- Documented limitations.
- Pilot user plan.

### Sprint rule

If training or evaluation takes longer than expected, postpone the frontend and secondary OCR engine.

The trained model, integrated pipeline and meaningful benchmark are more important than a polished interface.

---

## 27. Definition of done

FileTract's initial release is complete when:

- The document preprocessing pipeline is reproducible.
- A custom lightweight neural restoration model has actually been trained.
- The trained checkpoint can be loaded for inference.
- Direct OCR works.
- Neural restoration works.
- Confidence-based selective processing works.
- A user can process a supported document end to end.
- The system preserves original document evidence.
- Evaluation uses held-out documents.
- The proposed pipeline is compared with meaningful baselines.
- OCR accuracy and processing latency are documented.
- Failure cases are documented.
- Important components are tested.
- Installation and usage instructions are clear.
- Privacy and intellectual property restrictions are respected.

A notebook containing only a trained restoration model is not sufficient.

A frontend using an existing OCR API is not sufficient.

The model and application must work together.

Positive performance improvements are desirable but not guaranteed.

An honest negative experimental result is more valuable than a fabricated improvement.

---

## 28. Open-source and commercial strategy

FileTract may eventually use a hybrid model:

- Public developer interface.
- Public documentation.
- Public benchmark methodology.
- Public demonstration.
- Open-source components where permitted.
- Private patent-related components where necessary.
- Commercial self-hosted or managed deployment.

The final licensing strategy must be reviewed before publication.

Potential commercial offerings:

- Document extraction API.
- Batch document digitization.
- Self-hosted OCR platform.
- Customized extraction templates.
- Business document processing.
- Privacy-focused local processing.

Do not implement billing before establishing genuine user demand.

---

## 29. Real-world adoption strategy

Potential first users:

- CSC operators.
- Local accounting businesses.
- College administrative staff.
- Researchers processing scanned documents.
- Small businesses.
- Developers working on OCR applications.

Initial strategy:

1. Identify one narrow document-processing workflow.
2. Speak with potential users about their existing process.
3. Identify documents that cause extraction errors.
4. Obtain appropriate permission before collecting examples.
5. Demonstrate FileTract using non-sensitive or anonymized samples.
6. Compare its performance against the user's current workflow.
7. Collect feedback.
8. Fix real problems.
9. Record genuine time savings or accuracy improvements.
10. Establish recurring usage.

### First 30-day targets

These are aspirational goals:

- Five genuine external users.
- One or two meaningful pilot workflows.
- 250 legitimately processed documents.
- Five user feedback sessions.
- One documented real-world case study.
- One reproducible public benchmark report.
- Initial repeat usage.

Do not inflate processed-document counts using benchmark or synthetic training data.

Track test traffic separately from actual user activity.

---

## 30. Resume objectives

FileTract should demonstrate:

- Deep learning.
- Computer vision.
- U-Net architecture.
- Neural image restoration.
- OCR.
- Dataset engineering.
- Synthetic data generation.
- Model training.
- GPU experimentation.
- Confidence-aware processing.
- Applied research.
- Experimental evaluation.
- Model deployment.
- API development.
- Software testing.
- Product engineering.

Proposed resume heading:

**FileTract — Adaptive Neural Document Restoration & Intelligence Engine**

Potential technologies:

Python, PyTorch, U-Net, OpenCV, PaddleOCR, FastAPI, Computer Vision.

Potential future resume bullets:

- Designed and trained a lightweight neural document restoration model on X paired clean and degraded document samples.
- Developed a confidence-aware adaptive OCR pipeline that selectively applies neural restoration to low-quality document regions.
- Reduced character error rate by X% compared with direct OCR across Y held-out documents.
- Reduced restoration workload by X% relative to universal neural preprocessing while maintaining Y-level OCR accuracy.
- Deployed a document processing platform used by X external users to process Y real documents.

These are example bullet structures.

Do not claim any numerical improvement, user count or research outcome until it has been measured and verified.

Only mention GPU training if it was actually performed.

---

## 31. Long-term product roadmap

### Version 0.1 — Neural restoration research MVP

- Synthetic dataset generator.
- Lightweight restoration network.
- Baseline OCR.
- Selective restoration.
- Reproducible experiments.
- Functional document-processing demo.

### Version 0.2 — Document intelligence

- Additional OCR engines.
- Structured extraction.
- Source evidence.
- Confidence visualization.
- Improved user interface.
- Real-world evaluation.

### Version 0.3 — Multilingual document processing

- Hindi support.
- Additional languages based on demand.
- Multilingual synthetic datasets.
- Language-aware OCR selection.
- Regional document templates.

### Version 0.4 — Developer infrastructure

- Stable API.
- Python SDK.
- Batch processing.
- Schema-based extraction.
- Asynchronous processing.
- Integration with external applications.

### Version 0.5 — Advanced machine learning

- Learned confidence calibration.
- Learned restoration decisions.
- OCR-aware restoration losses.
- Layout detection.
- Document transformer integration.
- Model compression and inference optimization.

### Version 1.0 — Mature document intelligence platform

- Reliable document workflows.
- Documented security and privacy model.
- Professional deployment.
- Repeat business users.
- Stable APIs.
- Reproducible research reports.
- Commercial validation where appropriate.

---

## 32. How I want ChatGPT to assist throughout the project

Act as a combination of:

- Senior computer vision engineer.
- Deep learning researcher.
- ML systems engineer.
- Senior software architect.
- Backend engineer.
- Research methodology reviewer.
- Security and privacy reviewer.
- Technical mentor.
- Product engineer.

Your objective is not merely to generate code.

Your objective is to help me build a reliable, experimentally validated and genuinely useful document intelligence product.

### Before implementation

- Review this project context.
- Inspect the existing repository when available.
- Identify reusable code.
- Identify research and engineering risks.
- Verify current dependency documentation.
- Research appropriate datasets.
- Verify licensing restrictions.
- Evaluate hardware compatibility.
- Propose a realistic architecture.
- Define the mandatory MVP.
- Separate future features from initial requirements.

### During implementation

- Implement complete, maintainable components.
- Avoid unnecessary architectural complexity.
- Write tests.
- Preserve existing working functionality.
- Track model and dataset versions.
- Maintain reproducibility.
- Document important decisions.
- Identify placeholders explicitly.
- Do not silently introduce unsupported functionality.

### During model training

- Use real, correctly constructed datasets.
- Prevent data leakage.
- Verify source-document-level splitting.
- Establish baselines.
- Track hyperparameters.
- Save checkpoints.
- Evaluate on held-out data.
- Inspect model failure cases.
- Never fabricate results.
- Report hardware and runtime limitations.

### During research evaluation

- Distinguish hypotheses from findings.
- Separate synthetic and real-world evaluation.
- Use correct metric definitions.
- Investigate negative results.
- Avoid unsupported novelty claims.
- Do not select test results to support a predetermined conclusion.

### During debugging

- Investigate root causes.
- Inspect relevant code.
- Fix underlying issues.
- Check for regressions.
- Explain the problem in simple language.
- Disclose what could not be executed or verified.

### When explaining concepts

Use clear, simple language without sacrificing correctness.

Help me understand:

- How the model works.
- Why U-Net was selected.
- How skip connections help.
- How image restoration affects OCR.
- Why confidence calibration matters.
- How datasets are constructed.
- How evaluation metrics are calculated.
- What trade-offs exist.
- How to explain the project in a technical interview.

### General instructions

Remember:

- My hardware is modest.
- My initial development time is limited.
- I prefer free tools.
- I want custom machine learning.
- I want reproducible research.
- I want real-world users.
- I do not want another half-baked prototype.
- Intellectual property restrictions matter.
- Document privacy matters.
- Correctness is more important than appearance.

Challenge my ideas if they are technically inappropriate.

Do not blindly agree with proposed architectures.

---

## 33. Persistent project documentation

Maintain the following files:

**AGENTS.md**

Instructions for AI coding agents working on the repository.

**ARCHITECTURE.md**

Current architecture, processing pipeline and technical decisions.

**ROADMAP.md**

Completed features, active tasks and future enhancements.

**DEVELOPMENT.md**

Installation, environment setup, training commands and testing commands.

**BENCHMARKS.md**

Experimental methodology, results, hardware and limitations.

**MODEL_CARD.md**

Model architecture, intended usage, training information and limitations.

**DATASET_CARD.md**

Dataset sources, generation methodology, licensing, partitions and limitations.

**SECURITY.md**

Document handling, privacy model and security considerations.

**CHANGELOG.md**

Version history and notable changes.

Update these files as implementation progresses.

The repository must remain maintainable after my ChatGPT Plus subscription expires.

---

## 34. Project success criteria

FileTract should ultimately answer five questions.

### Does it solve a genuine problem?

Does it improve the processing of difficult real-world documents?

### Does it demonstrate machine learning depth?

Does it contain a genuinely trained neural model and an experimentally evaluated adaptive processing strategy?

### Does it preserve information?

Can users verify extracted information against the source document?

### Can its results be reproduced?

Are the dataset, training pipeline, baselines and benchmark methodology documented?

### Do real users benefit?

Can I demonstrate actual document-processing workflows, feedback and measurable improvements?

Success is not measured by how many OCR engines, models or frameworks the project contains.

Success is measured by accuracy, information preservation, efficiency, usability and real-world impact.

---

## 35. Immediate next task

Do not start by generating the entire application.

First, perform a comprehensive technical planning phase.

I want you to:

1. Review this entire project context.
2. Identify technical flaws and unnecessary complexity.
3. Determine what must be inspected in the existing FileTract repository.
4. Identify the intellectual property questions that must be resolved before publication.
5. Verify the feasibility of training on a 4 GB GPU or CPU.
6. Research suitable licensed document restoration datasets.
7. Finalize the synthetic dataset generation approach.
8. Select the initial document category.
9. Finalize the lightweight restoration model.
10. Select appropriate OCR engines.
11. Define confidence-based selective processing.
12. Finalize baseline experiments.
13. Establish leakage-free evaluation methodology.
14. Define the minimum viable application.
15. Identify security and privacy requirements.
16. Create a realistic implementation sequence.
17. Estimate the work involved.
18. Distinguish mandatory requirements from stretch goals.

Present the finalized plan to me for approval before beginning large-scale implementation.

After approval, proceed systematically through each development phase.

The ultimate goal is to transform FileTract from an incomplete research prototype into a serious, research-backed document intelligence product.

Build something that demonstrates genuine computer vision expertise, scientific reasoning and practical engineering ability.