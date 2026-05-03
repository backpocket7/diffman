const state = {
  hasFreshDiff: document.body.dataset.hasDiff === "1",
};

const elements = {
  leftText: document.querySelector("#leftText"),
  rightText: document.querySelector("#rightText"),
  leftPath: document.querySelector("#leftPath"),
  rightPath: document.querySelector("#rightPath"),
  leftStatus: document.querySelector("#leftStatus"),
  rightStatus: document.querySelector("#rightStatus"),
  globalStatus: document.querySelector("#globalStatus"),
  diffView: document.querySelector("#diffView"),
  runButton: document.querySelector("#runButton"),
  saveButton: document.querySelector("#saveButton"),
  savedLink: document.querySelector("#savedLink"),
};

function sideParts(side) {
  return {
    text: elements[`${side}Text`],
    path: elements[`${side}Path`],
    status: elements[`${side}Status`],
    radios: document.querySelectorAll(`input[name="${side}-source"]`),
  };
}

function setSourceMode(side, mode) {
  sideParts(side).radios.forEach((radio) => {
    radio.checked = radio.value === mode;
  });
}

function getSourceMode(side) {
  const selected = document.querySelector(`input[name="${side}-source"]:checked`);
  return selected ? selected.value : "paste";
}

function markDiffStale() {
  state.hasFreshDiff = false;
  elements.saveButton.disabled = true;
  elements.savedLink.classList.add("is-hidden");
  elements.savedLink.removeAttribute("href");
  elements.savedLink.textContent = "";
}

async function postJson(url, payload) {
  const response = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const data = await response.json();
  if (!response.ok || data.ok === false) {
    throw new Error(data.error || `Request failed with ${response.status}`);
  }
  return data;
}

async function importSide(side) {
  const parts = sideParts(side);
  parts.status.textContent = "Importing...";
  parts.status.className = "status";
  try {
    const data = await postJson("/api/import", { side, path: parts.path.value });
    parts.text.value = data.text;
    parts.path.value = data.path;
    setSourceMode(side, "path");
    markDiffStale();
    const suffix = data.replacement_characters ? `, ${data.replacement_characters} replacement characters` : "";
    parts.status.textContent = `${data.bytes} bytes loaded${suffix}`;
  } catch (error) {
    parts.status.textContent = error.message;
    parts.status.className = "status error";
  }
}

async function runDiff() {
  elements.globalStatus.textContent = "Running...";
  elements.globalStatus.className = "global-status";
  elements.runButton.disabled = true;
  try {
    const data = await postJson("/api/diff", {
      left_text: elements.leftText.value,
      right_text: elements.rightText.value,
    });
    elements.diffView.innerHTML = data.html;
    state.hasFreshDiff = true;
    elements.saveButton.disabled = false;
    elements.globalStatus.textContent = `${data.stats.deleted} deleted, ${data.stats.inserted} inserted, ${data.stats.substituted} substituted`;
  } catch (error) {
    elements.globalStatus.textContent = error.message;
    elements.globalStatus.className = "global-status error";
  } finally {
    elements.runButton.disabled = false;
  }
}

async function saveDiff() {
  if (!state.hasFreshDiff) {
    return;
  }
  elements.globalStatus.textContent = "Saving...";
  elements.saveButton.disabled = true;
  try {
    const data = await postJson("/api/save", {
      left: {
        text: elements.leftText.value,
        source: { mode: getSourceMode("left"), path: elements.leftPath.value },
      },
      right: {
        text: elements.rightText.value,
        source: { mode: getSourceMode("right"), path: elements.rightPath.value },
      },
      options: {},
    });
    elements.savedLink.href = data.url;
    elements.savedLink.textContent = data.url;
    elements.savedLink.classList.remove("is-hidden");
    elements.globalStatus.textContent = "Saved";
  } catch (error) {
    elements.globalStatus.textContent = error.message;
    elements.globalStatus.className = "global-status error";
  } finally {
    elements.saveButton.disabled = false;
  }
}

document.querySelector("#leftImport").addEventListener("click", () => importSide("left"));
document.querySelector("#rightImport").addEventListener("click", () => importSide("right"));
elements.runButton.addEventListener("click", runDiff);
elements.saveButton.addEventListener("click", saveDiff);

["left", "right"].forEach((side) => {
  const parts = sideParts(side);
  parts.text.addEventListener("input", () => {
    setSourceMode(side, "paste");
    markDiffStale();
  });
  parts.path.addEventListener("input", () => {
    setSourceMode(side, "path");
    markDiffStale();
  });
  parts.radios.forEach((radio) => radio.addEventListener("change", markDiffStale));
});

