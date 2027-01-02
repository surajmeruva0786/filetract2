"use strict";

const byId = (id) => document.getElementById(id);
const input = byId("invoice");
const preview = byId("preview");
const processButton = byId("process");
const sampleButton = byId("sample");
const candidateSelect = byId("candidate");
const mode = byId("mode");
const status = byId("status");
const error = byId("error");
const dropZone = byId("drop-zone");
const maxBytes = 5 * 1024 * 1024;
const labels = { direct: "Direct OCR", restored: "Restored OCR", classical: "Classical OCR" };
const fieldLabels = { invoice_number: "Invoice number", invoice_date: "Invoice date", total: "Total" };
const fieldReasons = {
  missing: "Missing from the selected OCR candidate.",
  ambiguous_date: "The date is ambiguous or invalid.",
  multiple_values: "Multiple values or currencies were found.",
  candidate_disagreement: "OCR candidates differ on this field.",
  candidate_missing: "Only one OCR candidate found this field.",
  low_confidence: "A source word had low OCR confidence.",
  rescued_empty_direct: "Recovered from an empty direct OCR result.",
};
const reviewReasons = {
  ocr_disagreement: "Direct and restored OCR disagree. Check the original before using the text.",
  rescued_empty_direct: "Direct OCR returned no text. Verify the recovered text against the original.",
  empty_restored_ocr: "Restored OCR returned no text. The direct result was kept.",
  empty_ocr: "No text was detected. Check the image or try another scan.",
};

let file = null;
let previewUrl = null;
let result = null;
let busy = false;
let activeEvidence = null;

function fail(message) {
  error.textContent = message;
  error.hidden = false;
}

function setBusy(value) {
  busy = value;
  input.disabled = value;
  sampleButton.disabled = value;
  mode.disabled = value;
  processButton.disabled = value || !file;
}

function resetResult() {
  result = null;
  activeEvidence = null;
  byId("result").hidden = true;
  byId("result-empty").hidden = false;
  byId("download").hidden = true;
  byId("box-control").hidden = true;
  byId("result-meta").textContent = "Text and review details";
  byId("boxes").replaceChildren();
  byId("invoice-fields").replaceChildren();
}

function chooseFile(chosen) {
  error.hidden = true;
  status.textContent = "";
  resetResult();
  if (previewUrl) URL.revokeObjectURL(previewUrl);
  preview.removeAttribute("src");
  byId("image-frame").hidden = true;
  byId("source-empty").hidden = false;
  byId("file-name").textContent = "PNG or JPEG · up to 5 MiB";
  file = null;
  if (chosen && (chosen.size === 0 || chosen.size > maxBytes)) {
    fail(chosen.size === 0 ? "The selected file is empty." : "The file exceeds 5 MiB.");
  } else if (chosen) {
    file = chosen;
    previewUrl = URL.createObjectURL(file);
    preview.src = previewUrl;
    byId("file-name").textContent = file.name;
    byId("source-empty").hidden = true;
    byId("image-frame").hidden = false;
  }
  setBusy(false);
}

function chooseExternalFile(chosen) {
  const transfer = new DataTransfer();
  transfer.items.add(chosen);
  input.files = transfer.files;
  chooseFile(chosen);
}

function addBox(fragment, coordinates, candidate, highlight = false) {
  const [left, top, right, bottom] = coordinates;
  const box = document.createElement("span");
  box.className = highlight ? "word-box field-box" : "word-box";
  box.style.left = String(left / candidate.width * 100) + "%";
  box.style.top = String(top / candidate.height * 100) + "%";
  box.style.width = String((right - left) / candidate.width * 100) + "%";
  box.style.height = String((bottom - top) / candidate.height * 100) + "%";
  fragment.append(box);
}

function showCandidate() {
  const candidate = result.candidates[candidateSelect.value];
  byId("transcript").textContent = candidate.text || "No text detected.";
  byId("copy").disabled = !candidate.text;
  const overlay = byId("boxes");
  overlay.replaceChildren();
  const visible = candidate.words.length > 0;
  byId("box-control").hidden = !visible;
  const fragment = document.createDocumentFragment();
  if (byId("show-boxes").checked) {
    for (const word of candidate.words) addBox(fragment, word.box, candidate);
  }
  if (activeEvidence) {
    addBox(fragment, activeEvidence.item.box, candidate, true);
  }
  overlay.append(fragment);
}

function clearEvidence() {
  if (!activeEvidence) return;
  activeEvidence.button.setAttribute("aria-pressed", "false");
  activeEvidence = null;
}

function showFields(fields) {
  const container = byId("invoice-fields");
  container.replaceChildren();
  for (const [name, label] of Object.entries(fieldLabels)) {
    const field = fields[name];
    const card = document.createElement("article");
    card.className = "invoice-field";
    const heading = document.createElement("span");
    heading.className = "field-label";
    heading.textContent = label;
    const value = document.createElement("strong");
    value.className = "field-value";
    value.textContent = field.value === null
      ? "Needs review"
      : [field.currency, field.value].filter(Boolean).join(" ");
    card.append(heading, value);
    if (field.review_required) {
      const review = document.createElement("p");
      review.className = "field-review";
      review.textContent = field.review_flags.map((flag) => fieldReasons[flag] || flag).join(" ");
      card.append(review);
    }
    const sources = document.createElement("div");
    sources.className = "field-sources";
    for (const item of field.evidence) {
      const button = document.createElement("button");
      button.className = "secondary field-source";
      button.type = "button";
      button.textContent = labels[item.candidate] + " · " + item.text;
      button.setAttribute("aria-label", "Highlight " + label + " evidence from " + button.textContent);
      button.setAttribute("aria-pressed", "false");
      button.addEventListener("click", () => {
        const wasActive = activeEvidence?.button === button;
        clearEvidence();
        if (!wasActive) {
          activeEvidence = { button, item };
          button.setAttribute("aria-pressed", "true");
          candidateSelect.value = item.candidate;
        }
        showCandidate();
        if (!wasActive) preview.scrollIntoView({ block: "nearest" });
      });
      sources.append(button);
    }
    if (field.evidence.length) card.append(sources);
    container.append(card);
  }
}

function showResult(data) {
  result = data;
  candidateSelect.replaceChildren();
  for (const key of Object.keys(data.candidates)) {
    const chosen = key === data.selected_candidate;
    candidateSelect.add(new Option(labels[key] + (chosen ? " (selected)" : ""), key, chosen, chosen));
  }
  const review = byId("review");
  review.hidden = !data.review_required;
  review.textContent = data.review_flags.map((flag) => reviewReasons[flag] || flag).join(" ");
  const route = { bypass: "Restoration bypassed", "re-ocr": "Adaptive re-OCR", "always-restore": "Restoration applied" };
  byId("result-meta").textContent = `${route[data.route] || labels[data.route]} · ${Math.round(data.elapsed_ms)} ms`;
  byId("result-empty").hidden = true;
  byId("result").hidden = false;
  byId("download").hidden = false;
  showFields(data.invoice_fields);
  showCandidate();
}

input.addEventListener("change", () => chooseFile(input.files[0]));
mode.addEventListener("change", () => { resetResult(); status.textContent = ""; error.hidden = true; });
preview.addEventListener("error", () => {
  if (file) fail("No browser preview is available for this file. OCR can check whether the upload is valid.");
});
dropZone.addEventListener("dragover", (event) => {
  event.preventDefault();
  if (!busy) dropZone.classList.add("dragging");
});
dropZone.addEventListener("dragleave", () => dropZone.classList.remove("dragging"));
dropZone.addEventListener("drop", (event) => {
  event.preventDefault();
  dropZone.classList.remove("dragging");
  if (!busy && event.dataTransfer.files.length) {
    chooseExternalFile(event.dataTransfer.files[0]);
  }
});
sampleButton.addEventListener("click", async () => {
  error.hidden = true;
  setBusy(true);
  status.textContent = "Loading sample…";
  try {
    const response = await fetch("/workspace/sample");
    if (!response.ok) throw new Error("The sample is unavailable. You can still upload an invoice.");
    chooseExternalFile(new File([await response.blob()], "sample-invoice.png", { type: "image/png" }));
  } catch (problem) {
    fail(problem.message);
  } finally {
    status.textContent = "";
    setBusy(false);
  }
});
byId("ocr-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  if (!file || busy) return;
  resetResult();
  error.hidden = true;
  setBusy(true);
  status.textContent = "Running OCR…";
  const form = new FormData();
  form.append("file", file);
  form.append("mode", mode.value);
  try {
    const response = await fetch("/api/v1/process", { method: "POST", body: form });
    const data = await response.json().catch(() => null);
    if (!response.ok) {
      throw new Error(data?.detail?.message || (response.status === 413
        ? "The image exceeds the server upload limits." : "OCR could not process this image."));
    }
    showResult(data);
    status.textContent = data.review_required ? "OCR complete. Review required." : "OCR complete.";
  } catch (problem) {
    fail(problem.message);
    status.textContent = "";
  } finally {
    setBusy(false);
  }
});
candidateSelect.addEventListener("change", () => {
  clearEvidence();
  showCandidate();
});
byId("show-boxes").addEventListener("change", showCandidate);
byId("copy").addEventListener("click", async () => {
  try {
    await navigator.clipboard.writeText(result.candidates[candidateSelect.value].text);
    status.textContent = "Text copied.";
  } catch {
    fail("Clipboard access is unavailable. Select and copy the transcript manually.");
  }
});
byId("download").addEventListener("click", () => {
  const blob = new Blob([JSON.stringify(result, null, 2)], { type: "application/json" });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = "filetract-ocr.json";
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
});
