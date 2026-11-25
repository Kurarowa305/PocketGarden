import { candidateFootprintPathOverlap, upwardExtendedMaskEllipse } from "./placement.mjs";

const INPAINTING_TARGET = 7;
const INITIAL_SECTION = "初期状態生成プロンプト";
const SECTION_BY_RANK = {
  S: "S ランク inpainting",
  AA: "AA pair prompt",
  A: "A ランク inpainting",
  B: "B ランク inpainting",
  C: "C ランク inpainting",
};
const DEFAULT_DAY_PLAN = [
  { day: 1, sleepScore: 82, sleepHours: 7.1, rank: "A", status: "pending" },
  { day: 2, sleepScore: 68, sleepHours: 6.2, rank: "B", status: "pending" },
  { day: 3, sleepScore: 91, sleepHours: 7.8, rank: "AA", status: "pending" },
  { day: 4, sleepScore: 57, sleepHours: 5.4, rank: "C", status: "pending" },
  { day: 5, sleepScore: 76, sleepHours: 6.8, rank: "A", status: "pending" },
  { day: 6, sleepScore: 63, sleepHours: 6.0, rank: "B", status: "pending" },
  { day: 7, sleepScore: 96, sleepHours: 8.2, rank: "S", status: "pending" },
];
const STEP_ORDER = ["step1", "step2", "step3", "step4", "step5"];
const STEP_META = {
  step1: {
    index: "Step 1",
    label: "初期庭生成",
    lead: "初期庭画像を生成し、以後の解析とinpaintingの基準画像にします。",
    nextLabel: "OpenCV解析へ",
  },
  step2: {
    index: "Step 2",
    label: "OpenCV解析",
    lead: "初期庭画像からfoundationTopPolygonを抽出し、庭座標と画像座標で確認します。",
    nextLabel: "生成条件設定へ",
  },
  step3: {
    index: "Step 3",
    label: "生成条件設定",
    lead: "プロンプト試行に使うDay、ランク、追加オブジェクトを決めます。",
    nextLabel: "配置・mask生成へ",
  },
  step4: {
    index: "Step 4",
    label: "配置・マスク生成",
    lead: "配置計算の結果、座標、mask、visual、footprintを確認します。",
    nextLabel: "AI inpaintingへ",
  },
  step5: {
    index: "Step 5",
    label: "AI inpainting",
    lead: "前回画像、mask、promptを入力として生成し、結果を確認します。",
    nextLabel: "次のDayへ",
  },
};

function createWorkflowRunId() {
  const now = new Date();
  const pad = (value) => String(value).padStart(2, "0");
  return [
    "trial",
    `${now.getFullYear()}${pad(now.getMonth() + 1)}${pad(now.getDate())}`,
    `${pad(now.getHours())}${pad(now.getMinutes())}${pad(now.getSeconds())}`,
  ].join("_");
}

const state = {
  config: null,
  workflowRunId: createWorkflowRunId(),
  runs: [],
  currentImage: null,
  maskImage: null,
  overlayImage: null,
  foundationOverlayImage: null,
  opencvDebugImages: [],
  latestImage: null,
  generationMode: "initial",
  selectedDay: 1,
  dayPlan: DEFAULT_DAY_PLAN.map((item) => ({ ...item })),
  layoutData: null,
  pathMaskData: null,
  placementData: null,
  objectHistory: [],
  confirmedConditionDays: new Set(),
  latestGeneratedRun: null,
  activeStepId: "step1",
  activeWorkbench: "steps",
};

const $ = (id) => document.getElementById(id);

const els = {
  statusLine: $("statusLine"),
  refreshRunsButton: $("refreshRunsButton"),
  initialModeButton: $("initialModeButton"),
  inpaintModeButton: $("inpaintModeButton"),
  sectionSelect: $("sectionSelect"),
  modelInput: $("modelInput"),
  aspectRatioInput: $("aspectRatioInput"),
  imageSizeInput: $("imageSizeInput"),
  objectControls: $("objectControls"),
  objectEmptyLine: $("objectEmptyLine"),
  objectSelect: $("objectSelect"),
  objectOneSelect: $("objectOneSelect"),
  objectTwoSelect: $("objectTwoSelect"),
  pairObjectControls: $("pairObjectControls"),
  dayStrip: $("dayStrip"),
  dayInput: $("dayInput"),
  sleepRankInput: $("sleepRankInput"),
  applyDayButton: $("applyDayButton"),
  nextDayButton: $("nextDayButton"),
  analyzeLayoutButton: $("analyzeLayoutButton"),
  calculatePlacementButton: $("calculatePlacementButton"),
  currentImageInput: $("currentImageInput"),
  maskImageInput: $("maskImageInput"),
  currentImagePreview: $("currentImagePreview"),
  maskImagePreview: $("maskImagePreview"),
  overlayImagePreview: $("overlayImagePreview"),
  foundationOverlayPreview: $("foundationOverlayPreview"),
  layoutCurrentImagePreview: $("layoutCurrentImagePreview"),
  opencvDebugImagesGrid: $("opencvDebugImagesGrid"),
  currentImageMeta: $("currentImageMeta"),
  maskImageMeta: $("maskImageMeta"),
  overlayImageMeta: $("overlayImageMeta"),
  foundationOverlayMeta: $("foundationOverlayMeta"),
  layoutCurrentImageMeta: $("layoutCurrentImageMeta"),
  layoutStatus: $("layoutStatus"),
  layoutSummary: $("layoutSummary"),
  createMaskButton: $("createMaskButton"),
  overlayMaskButton: $("overlayMaskButton"),
  clearInputsButton: $("clearInputsButton"),
  latestOutput: $("latestOutput"),
  useLatestButton: $("useLatestButton"),
  renderedPromptEditor: $("renderedPromptEditor"),
  translatedPromptEditor: $("translatedPromptEditor"),
  renderPromptButton: $("renderPromptButton"),
  sharedPromptBlock: $("sharedPromptBlock"),
  step1PromptHost: $("step1PromptHost"),
  step5PromptHost: $("step5PromptHost"),
  placeholderLine: $("placeholderLine"),
  serverValuesGrid: $("serverValuesGrid"),
  copyValuesButton: $("copyValuesButton"),
  historyList: $("historyList"),
  historyCount: $("historyCount"),
  inpaintingProgress: $("inpaintingProgress"),
  cycleProgressList: $("cycleProgressList"),
  currentDayInline: Array.from(document.querySelectorAll(".currentDayInline")),
  foundationGardenDiagram: $("foundationGardenDiagram"),
  foundationImageDiagram: $("foundationImageDiagram"),
  conditionObjectSize: $("conditionObjectSize"),
  conditionSizeSummary: $("conditionSizeSummary"),
  conditionGardenDiagram: $("conditionGardenDiagram"),
  conditionImageDiagram: $("conditionImageDiagram"),
  gardenCoordinateDiagram: $("gardenCoordinateDiagram"),
  imageCoordinateDiagram: $("imageCoordinateDiagram"),
  regionDiagram: $("regionDiagram"),
  workflowStepList: $("workflowStepList"),
  workbenchTitle: $("workbenchTitle"),
  workbenchLead: $("workbenchLead"),
  workbenchStepIndex: $("workbenchStepIndex"),
  workbenchStepStatus: $("workbenchStepStatus"),
  prevStepButton: $("prevStepButton"),
  nextStepButton: $("nextStepButton"),
  stepCurrentImagePreview: $("stepCurrentImagePreview"),
  stepCurrentImageMeta: $("stepCurrentImageMeta"),
  generationCurrentImagePreview: $("generationCurrentImagePreview"),
  generationCurrentImageLine: $("generationCurrentImageLine"),
  generationMaskPreview: $("generationMaskPreview"),
  generationMaskLine: $("generationMaskLine"),
  workbenchSwitchButtons: Array.from(document.querySelectorAll("[data-workbench-target]")),
  generateButtons: Array.from(document.querySelectorAll("[data-generate-action]")),
};

function setStatus(message, isError = false) {
  els.statusLine.textContent = message;
  els.statusLine.style.color = isError ? "#9b2f25" : "";
}

async function api(path, options = {}) {
  const response = await fetch(path, {
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options,
  });
  const payload = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(payload.error || `HTTP ${response.status}`);
  }
  return payload;
}

function fileToDataUrl(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(String(reader.result));
    reader.onerror = () => reject(reader.error);
    reader.readAsDataURL(file);
  });
}

function imageSource(imageState) {
  return imageState?.dataUrl || imageState?.url || "";
}

function loadImageElement(src) {
  return new Promise((resolve, reject) => {
    const image = new Image();
    image.onload = () => resolve(image);
    image.onerror = () => reject(new Error("画像プレビューを読み込めませんでした。"));
    image.src = src;
  });
}

async function loadImageDimensions(src) {
  const image = await loadImageElement(src);
  return { width: image.naturalWidth, height: image.naturalHeight };
}

async function loadMaskData(src) {
  if (!src) return null;
  const image = await loadImageElement(src);
  const width = image.naturalWidth;
  const height = image.naturalHeight;
  const canvas = document.createElement("canvas");
  canvas.width = width;
  canvas.height = height;
  const ctx = canvas.getContext("2d", { willReadFrequently: true });
  ctx.drawImage(image, 0, 0, width, height);
  return { width, height, data: ctx.getImageData(0, 0, width, height).data };
}

async function preparePathMaskData(layoutData = state.layoutData) {
  state.pathMaskData = null;
  if (!layoutData?.pathMaskDataUrl || layoutData.pathMask?.available === false) return null;
  try {
    state.pathMaskData = await loadMaskData(layoutData.pathMaskDataUrl);
  } catch (error) {
    console.warn("pathMaskを読み込めませんでした。path判定をスキップします。", error);
    state.pathMaskData = null;
  }
  return state.pathMaskData;
}

async function ensurePathMaskData() {
  if (state.pathMaskData || !state.layoutData?.pathMaskDataUrl || state.layoutData.pathMask?.available === false) return state.pathMaskData;
  return preparePathMaskData();
}

function setPreview(img, meta, imageState, emptyText) {
  if (!imageState) {
    img.removeAttribute("src");
    img.style.display = "none";
    meta.textContent = emptyText;
    return;
  }
  const src = imageSource(imageState);
  img.src = src;
  img.style.display = "block";
  const size = imageState.width && imageState.height ? `${imageState.width} x ${imageState.height}` : "サイズ未取得";
  meta.textContent = `${imageState.name || "image"} / ${size}`;
}

function refreshWorkbenchRefs() {
  if (els.layoutCurrentImagePreview && els.layoutCurrentImageMeta) {
    setPreview(els.layoutCurrentImagePreview, els.layoutCurrentImageMeta, state.currentImage, "画像未選択");
  }
  if (els.stepCurrentImagePreview && els.stepCurrentImageMeta) {
    setPreview(els.stepCurrentImagePreview, els.stepCurrentImageMeta, state.currentImage, "現在画像がありません");
  }
  if (els.generationCurrentImagePreview && els.generationCurrentImageLine) {
    setPreview(els.generationCurrentImagePreview, els.generationCurrentImageLine, state.currentImage, "画像未選択");
  }
  if (els.generationMaskPreview && els.generationMaskLine) {
    setPreview(els.generationMaskPreview, els.generationMaskLine, state.maskImage, "mask未選択");
  }
}

function clearLayoutArtifacts() {
  state.layoutData = null;
  state.pathMaskData = null;
  state.foundationOverlayImage = null;
  state.opencvDebugImages = [];
  setPreview(els.foundationOverlayPreview, els.foundationOverlayMeta, null, "overlay未生成");
  renderOpenCvDebugImages();
  renderLayoutSummary();
}

function setTranslation(translation, sourceText) {
  els.translatedPromptEditor.dataset.source = sourceText || "";
  els.translatedPromptEditor.dataset.error = translation?.error || "";
  els.translatedPromptEditor.dataset.provider = translation?.provider || "";
  if (translation?.error) {
    els.translatedPromptEditor.value = `翻訳できませんでした: ${translation.error}`;
    return;
  }
  els.translatedPromptEditor.value = translation?.text || "";
}

function invalidateTranslation() {
  els.translatedPromptEditor.dataset.source = "";
  els.translatedPromptEditor.dataset.error = "";
  els.translatedPromptEditor.dataset.provider = "";
  els.translatedPromptEditor.value = "";
}

async function setCurrentImage(imageState, { resetLayout = true } = {}) {
  const src = imageSource(imageState);
  if (src) {
    const dims = await loadImageDimensions(src);
    imageState.width = dims.width;
    imageState.height = dims.height;
    const defaultX = Math.round(dims.width * 0.39);
    const defaultY = Math.round(dims.height * 0.6);
    if (!$("imageXInput").value || Number($("imageXInput").value) === 1600) {
      $("imageXInput").value = defaultX;
    }
    if (!$("imageYInput").value || Number($("imageYInput").value) === 2450) {
      $("imageYInput").value = defaultY;
    }
    if (!$("maskCenterXInput").value || Number($("maskCenterXInput").value) === 1600) {
      $("maskCenterXInput").value = defaultX;
    }
    if (!$("maskCenterYInput").value || Number($("maskCenterYInput").value) === 2450) {
      $("maskCenterYInput").value = defaultY;
    }
  }
  state.currentImage = imageState;
  if (resetLayout) clearLayoutArtifacts();
  setPreview(els.currentImagePreview, els.currentImageMeta, state.currentImage, "画像未選択");
  refreshWorkbenchRefs();
  renderServerValues();
  renderWorkflow();
}

async function setMaskImage(imageState) {
  const src = imageSource(imageState);
  if (src) {
    const dims = await loadImageDimensions(src);
    imageState.width = dims.width;
    imageState.height = dims.height;
  }
  state.maskImage = imageState;
  setPreview(els.maskImagePreview, els.maskImageMeta, state.maskImage, "mask未選択");
  refreshWorkbenchRefs();
  renderServerValues();
  renderWorkflow();
}

async function setOverlayImage(imageState) {
  const src = imageSource(imageState);
  if (src) {
    const dims = await loadImageDimensions(src);
    imageState.width = dims.width;
    imageState.height = dims.height;
  }
  state.overlayImage = imageState;
  setPreview(els.overlayImagePreview, els.overlayImageMeta, state.overlayImage, "overlay未生成");
  refreshWorkbenchRefs();
}

function clearPlacementArtifacts() {
  state.placementData = null;
  state.maskImage = null;
  state.overlayImage = null;
  state.latestGeneratedRun = null;
  state.confirmedConditionDays.delete(Number(state.selectedDay));
  setPreview(els.maskImagePreview, els.maskImageMeta, null, "mask未選択");
  setPreview(els.overlayImagePreview, els.overlayImageMeta, null, "overlay未生成");
  refreshWorkbenchRefs();
}

async function setFoundationOverlayImage(imageState = null) {
  if (imageState) {
    const dims = await loadImageDimensions(imageSource(imageState));
    imageState.width = dims.width;
    imageState.height = dims.height;
  }
  state.foundationOverlayImage = imageState;
  setPreview(els.foundationOverlayPreview, els.foundationOverlayMeta, state.foundationOverlayImage, "overlay未生成");
  renderLayoutSummary();
}

function renderOpenCvDebugImages() {
  if (!els.opencvDebugImagesGrid) return;
  els.opencvDebugImagesGrid.innerHTML = "";
  if (!state.opencvDebugImages.length) {
    const empty = document.createElement("p");
    empty.className = "muted opencv-debug-empty";
    empty.textContent = "OpenCV解析を実行すると中間画像を表示します。";
    els.opencvDebugImagesGrid.appendChild(empty);
    return;
  }

  for (const imageState of state.opencvDebugImages) {
    const card = document.createElement("div");
    card.className = "media-slot opencv-debug-card";

    const heading = document.createElement("div");
    heading.className = "slot-heading";
    const title = document.createElement("strong");
    title.textContent = imageState.label || imageState.name || "debug image";
    heading.appendChild(title);

    const image = document.createElement("img");
    image.src = imageSource(imageState);
    image.alt = `${title.textContent} preview`;

    const meta = document.createElement("p");
    meta.className = "muted";
    const size = imageState.width && imageState.height ? `${imageState.width} x ${imageState.height}` : "サイズ未取得";
    meta.textContent = `${imageState.name || imageState.id || "debug image"} / ${size}`;

    card.append(heading, image, meta);
    els.opencvDebugImagesGrid.appendChild(card);
  }
}

async function setOpenCvDebugImages(images = []) {
  const nextImages = [];
  for (const image of images) {
    if (!image?.dataUrl) continue;
    const imageState = {
      id: image.id || image.fileName || "opencv_debug",
      label: image.label || image.id || "OpenCV debug",
      name: image.fileName || `${image.id || "opencv_debug"}.png`,
      dataUrl: image.dataUrl,
    };
    try {
      const dims = await loadImageDimensions(imageSource(imageState));
      imageState.width = dims.width;
      imageState.height = dims.height;
    } catch (_error) {
      imageState.width = 0;
      imageState.height = 0;
    }
    nextImages.push(imageState);
  }
  state.opencvDebugImages = nextImages;
  renderOpenCvDebugImages();
}

function fillSelect(select, options, valueKey = "value", labelKey = "label") {
  select.innerHTML = "";
  select.disabled = options.length === 0;
  if (!options.length) {
    const element = document.createElement("option");
    element.value = "";
    element.textContent = "選択肢なし";
    select.appendChild(element);
    return;
  }
  for (const option of options) {
    const element = document.createElement("option");
    element.value = option[valueKey];
    element.textContent = option[labelKey];
    select.appendChild(element);
  }
}

function rankFromSection(section) {
  if (!section || section === INITIAL_SECTION) return "";
  if (section === "AA pair prompt") return "AA";
  if (section.includes("S ランク")) return "S";
  if (section.includes("A ランク")) return "A";
  if (section.includes("B ランク")) return "B";
  if (section.includes("C ランク")) return "C";
  return "";
}

function currentRank() {
  return rankFromSection(els.sectionSelect.value);
}

function isPairSection() {
  return els.sectionSelect.value === "AA pair prompt";
}

function isInitialSection(section = els.sectionSelect.value) {
  return section === INITIAL_SECTION;
}

function rankFromSleepScore(score) {
  const value = Number(score);
  if (value >= 95) return "S";
  if (value >= 85) return "AA";
  if (value >= 75) return "A";
  if (value >= 60) return "B";
  return "C";
}

function selectedDayRecord() {
  return state.dayPlan.find((record) => Number(record.day) === Number(state.selectedDay)) || state.dayPlan[0];
}

function defaultDayPlan() {
  return (state.config?.defaultDayPlan || DEFAULT_DAY_PLAN).map((item) => ({ ...item }));
}

function sectionForRank(rank) {
  return SECTION_BY_RANK[rank] || firstInpaintingSection();
}

function updateSleepRankFromScore() {
  const rank = els.sleepRankInput.value || "A";
  els.sleepRankInput.value = rank;
  const record = selectedDayRecord();
  if (record) {
    record.rank = rank;
  }
  renderDayStrip();
  return rank;
}

function objectOptionsForRank(rank) {
  return state.config?.objectCatalog?.[rank] || [];
}

function selectedObject(select = els.objectSelect) {
  const rank = currentRank();
  const options = objectOptionsForRank(rank);
  return options.find((item) => item.key === select.value) || options[0] || null;
}

function applySizePreset(sizeName) {
  const preset = state.config?.sizePresets?.[sizeName];
  if (!preset) return;
  for (const [key, value] of Object.entries(preset)) {
    const input = document.querySelector(`[data-server-key="${key}"]`);
    if (input) input.value = value;
  }
}

function currentSizeValuesFromInputs() {
  return {
    maskWidth: Number($("maskWidthInput").value || 1),
    maskHeight: Number($("maskHeightInput").value || 1),
    visualRadiusX: Number($("visualRadiusXInput").value || 1),
    visualRadiusY: Number($("visualRadiusYInput").value || 1),
    footprintRadiusX: Number($("footprintRadiusXInput").value || 1),
    footprintRadiusY: Number($("footprintRadiusYInput").value || 1),
  };
}

function updateObjectSelects() {
  const rank = currentRank();
  const options = objectOptionsForRank(rank);
  const optionItems = options.map((item) => ({ value: item.key, label: `${item.label} (${item.key})` }));
  const pairMode = isPairSection();
  const previousObject = els.objectSelect.value;
  const previousObjectOne = els.objectOneSelect.value;
  const previousObjectTwo = els.objectTwoSelect.value;

  els.objectControls.classList.toggle("hidden", !rank);
  els.objectEmptyLine.classList.toggle("hidden", Boolean(rank));
  els.objectSelect.closest("label").classList.toggle("hidden", pairMode);
  els.pairObjectControls.classList.toggle("hidden", !pairMode);

  fillSelect(els.objectSelect, optionItems);
  fillSelect(els.objectOneSelect, optionItems);
  fillSelect(els.objectTwoSelect, optionItems);
  if (optionItems.some((item) => item.value === previousObject)) els.objectSelect.value = previousObject;
  if (optionItems.some((item) => item.value === previousObjectOne)) els.objectOneSelect.value = previousObjectOne;
  if (optionItems.some((item) => item.value === previousObjectTwo)) {
    els.objectTwoSelect.value = previousObjectTwo;
  } else if (options[1]) {
    els.objectTwoSelect.value = options[1].key;
  }

  const object = selectedObject(pairMode ? els.objectOneSelect : els.objectSelect);
  if (object) applySizePreset(object.size);
  renderConditionSizePreview();
  renderServerValues();
}

function firstInpaintingSection() {
  return state.config?.sections?.find((section) => section !== INITIAL_SECTION) || "";
}

function syncModeFromSection() {
  state.generationMode = isInitialSection() ? "initial" : "inpainting";
  els.initialModeButton.classList.toggle("active", state.generationMode === "initial");
  els.inpaintModeButton.classList.toggle("active", state.generationMode === "inpainting");
  const rank = currentRank();
  if (rank) {
    els.sleepRankInput.value = rank;
    const record = selectedDayRecord();
    if (record) record.rank = rank;
    renderDayStrip();
  }
  updateObjectSelects();
  renderWorkflow();
}

function syncExecutionDefaultsForStep(stepId) {
  if (!state.config) return;
  let mode = stepId === "step1" ? "initial" : "inpainting";
  let section = stepId === "step1" ? INITIAL_SECTION : els.sectionSelect.value;

  if (stepId === "step3" || stepId === "step4" || stepId === "step5") {
    const record = selectedDayRecord();
    const rank = record?.rank || els.sleepRankInput.value || "A";
    section = sectionForRank(rank);
  } else if (stepId === "step2" && isInitialSection(section)) {
    const record = selectedDayRecord();
    section = sectionForRank(record?.rank || els.sleepRankInput.value || "A");
  }

  state.generationMode = mode;
  els.initialModeButton.classList.toggle("active", mode === "initial");
  els.inpaintModeButton.classList.toggle("active", mode === "inpainting");
  if (section && els.sectionSelect.value !== section) {
    els.sectionSelect.value = section;
  }
  updateObjectSelects();
}

function updateMode(mode) {
  state.generationMode = mode;
  els.initialModeButton.classList.toggle("active", mode === "initial");
  els.inpaintModeButton.classList.toggle("active", mode === "inpainting");
  if (mode === "initial") {
    els.sectionSelect.value = INITIAL_SECTION;
  } else if (isInitialSection()) {
    els.sectionSelect.value = firstInpaintingSection();
  }
  syncModeFromSection();
  setActiveStep(mode === "initial" ? "step1" : currentStepInfo().stepId);
  renderPrompt({ translate: false }).catch((error) => setStatus(error.message, true));
}

function renderDayStrip() {
  if (!els.dayStrip) return;
  els.dayStrip.innerHTML = "";
  for (const record of state.dayPlan) {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "day-pill";
    button.textContent = `D${record.day} ${record.rank}`;
    button.classList.toggle("active", Number(record.day) === Number(state.selectedDay));
    button.classList.toggle("done", isGeneratedDayRecord(record));
    button.addEventListener("click", () => selectDay(record.day, { apply: true }));
    els.dayStrip.appendChild(button);
  }
}

function renderCycleProgress() {
  if (!els.cycleProgressList) return;
  els.cycleProgressList.innerHTML = "";
  for (const record of state.dayPlan) {
    const item = document.createElement("button");
    item.type = "button";
    item.className = "cycle-day";
    item.classList.toggle("active", Number(record.day) === Number(state.selectedDay));
    item.classList.toggle("done", isGeneratedDayRecord(record));
    item.innerHTML = `<strong>D${record.day}</strong>`;
    item.addEventListener("click", () => {
      selectDay(record.day, { apply: true });
      setActiveStep("step3");
    });
    els.cycleProgressList.appendChild(item);
  }
  for (const node of els.currentDayInline) {
    node.textContent = String(state.selectedDay);
  }
}

function syncDayInputsFromRecord() {
  const record = selectedDayRecord();
  if (!record) return;
  if (els.dayInput) els.dayInput.value = record.day;
  els.sleepRankInput.value = record.rank || rankFromSleepScore(record.sleepScore);
  renderDayStrip();
}

function selectDay(day, { apply = false } = {}) {
  const previousDay = Number(state.selectedDay);
  state.selectedDay = clamp(Number(day) || 1, 1, INPAINTING_TARGET);
  syncDayInputsFromRecord();
  if (Number(state.selectedDay) !== previousDay) {
    clearPlacementArtifacts();
  }
  if (apply) applySelectedDay();
  renderServerValues();
  renderWorkflow();
}

function applySelectedDay() {
  const record = selectedDayRecord();
  if (!record) return;
  updateSleepRankFromScore();
  const rank = record.rank || rankFromSleepScore(record.sleepScore);
  const section = sectionForRank(rank);
  const previousSection = els.sectionSelect.value;
  if (section) {
    els.sectionSelect.value = section;
    syncModeFromSection();
  } else {
    updateMode("inpainting");
  }
  if (previousSection !== els.sectionSelect.value) clearPlacementArtifacts();
  state.confirmedConditionDays.add(Number(state.selectedDay));
  setStatus(`Day ${record.day} / rank ${rank}`);
  renderPrompt({ translate: false }).catch((error) => setStatus(error.message, true));
  renderServerValues();
  renderWorkflow();
}

function getVariables() {
  const object = selectedObject();
  const objectOne = selectedObject(els.objectOneSelect);
  const objectTwo = selectedObject(els.objectTwoSelect);
  return {
    rank: currentRank(),
    object_key: object?.key || "",
    object_label: object?.label || "",
    object_key_1: objectOne?.key || "",
    object_label_1: objectOne?.label || "",
    object_key_2: objectTwo?.key || "",
    object_label_2: objectTwo?.label || "",
  };
}

function isGeneratedRun(run) {
  const kind = run?.metadata?.step_kind;
  if (kind === "artifact") return false;
  if (kind === "generate") return true;
  return Boolean(run?.images?.[0] && run?.section && !["マスク生成", "配置・マスク生成"].includes(run.section));
}

function isGeneratedDayRecord(record) {
  return record?.status === "generated";
}

function getInpaintingRunCount() {
  return state.dayPlan.filter(isGeneratedDayRecord).length;
}

function latestGeneratedRun() {
  return state.runs.find(isGeneratedRun) || null;
}

function currentStepInfo() {
  if (state.generationMode === "initial") {
    return { stepId: "step1", stepLabel: "初期庭生成", inpaintingIndex: 0 };
  }
  const completed = Math.min(getInpaintingRunCount(), INPAINTING_TARGET);
  const record = selectedDayRecord();
  if (!state.layoutData) return { stepId: "step2", stepLabel: "OpenCV解析", inpaintingIndex: completed + 1 };
  if (!currentRank() || !selectedObject()) return { stepId: "step3", stepLabel: "生成条件設定", inpaintingIndex: completed + 1 };
  if (!state.placementData || !state.maskImage) return { stepId: "step4", stepLabel: "配置・マスク生成", inpaintingIndex: completed + 1 };
  if (!state.latestGeneratedRun && !isGeneratedDayRecord(record)) {
    return { stepId: "step5", stepLabel: "AI inpainting", inpaintingIndex: completed + 1 };
  }
  return { stepId: "step5", stepLabel: "AI inpainting", inpaintingIndex: completed };
}

function getServerValues() {
  const rank = currentRank();
  const object = selectedObject(isPairSection() ? els.objectOneSelect : els.objectSelect);
  const inferredStep = currentStepInfo();
  const activeMeta = STEP_META[state.activeStepId];
  const step = activeMeta
    ? { stepId: state.activeStepId, stepLabel: activeMeta.label, inpaintingIndex: inferredStep.inpaintingIndex }
    : inferredStep;
  const dayRecord = selectedDayRecord();
  const values = {
    workflowRunId: state.workflowRunId,
    section: els.sectionSelect.value,
    mode: state.generationMode,
    stepId: step.stepId,
    stepLabel: step.stepLabel,
    inpaintingIndex: step.inpaintingIndex,
    inpaintingTarget: INPAINTING_TARGET,
    day: Number(state.selectedDay),
    sleepScore: Number(dayRecord?.sleepScore || 0),
    sleepHours: Number(dayRecord?.sleepHours || 0),
    sleepRank: dayRecord?.rank || els.sleepRankInput.value || rank,
    rank,
    objectKey: rank ? object?.key || "" : "",
    objectLabel: rank ? object?.label || "" : "",
    objectSize: rank ? object?.size || "" : "",
    inputImage: state.currentImage
      ? { name: state.currentImage.name, path: state.currentImage.path || null, width: state.currentImage.width, height: state.currentImage.height }
      : null,
    maskImage: state.maskImage
      ? { name: state.maskImage.name, path: state.maskImage.path || null, width: state.maskImage.width, height: state.maskImage.height }
      : null,
    overlayImage: state.overlayImage
      ? { name: state.overlayImage.name, width: state.overlayImage.width, height: state.overlayImage.height }
      : null,
    layoutData: state.layoutData
      ? {
          engine: state.layoutData.engine,
          imageWidth: state.layoutData.imageWidth,
          imageHeight: state.layoutData.imageHeight,
          foundationTopPolygon: state.layoutData.foundationTopPolygon,
          pathMask: state.layoutData.pathMask || null,
          metrics: state.layoutData.metrics,
        }
      : null,
    placementData: state.placementData,
    objectHistoryCount: state.objectHistory.length,
  };
  for (const input of document.querySelectorAll("[data-server-key]")) {
    const key = input.dataset.serverKey;
    const value = input.value;
    values[key] = value === "" || Number.isNaN(Number(value)) ? value : Number(value);
  }
  values.totalScore =
    Number(values.densityScore || 0) +
    Number(values.clusterScore || 0) +
    Number(values.emptyAreaScore || 0) +
    Number(values.pathScore || 0) -
    Number(values.edgePenalty || 0) -
    Number(values.maskPenalty || 0);
  return values;
}

function formatNumber(value, digits = 3) {
  const number = Number(value);
  if (!Number.isFinite(number)) return "0";
  return Number.isInteger(number) ? String(number) : number.toFixed(digits);
}

function clamp(value, min, max) {
  return Math.max(min, Math.min(max, value));
}

function finiteNumber(value, fallback = 0) {
  const number = Number(value);
  return Number.isFinite(number) ? number : fallback;
}

function fitRectToAspect({ x, y, width, height, sourceWidth, sourceHeight }) {
  const aspectRatio = Math.max(0.01, finiteNumber(sourceWidth, 1) / Math.max(1, finiteNumber(sourceHeight, 1)));
  let fittedWidth = width;
  let fittedHeight = fittedWidth / aspectRatio;
  if (fittedHeight > height) {
    fittedHeight = height;
    fittedWidth = fittedHeight * aspectRatio;
  }
  return {
    x: x + (width - fittedWidth) / 2,
    y: y + (height - fittedHeight) / 2,
    width: fittedWidth,
    height: fittedHeight,
  };
}

function foundationImageBounds(imageWidth, imageHeight) {
  const points = polygonPointEntries(state.layoutData?.foundationTopPolygon).map((entry) => entry.point);
  if (!points.length) {
    return { width: Math.max(1, imageWidth), height: Math.max(1, imageHeight) };
  }
  const xs = points.map((point) => finiteNumber(point.x));
  const ys = points.map((point) => finiteNumber(point.y));
  return {
    width: Math.max(1, Math.max(...xs) - Math.min(...xs)),
    height: Math.max(1, Math.max(...ys) - Math.min(...ys)),
  };
}

function diagramPlacementEntries(values) {
  const historyEntries = state.objectHistory
    .map((object) => ({
      current: false,
      gardenX: finiteNumber(object.gardenX, NaN),
      gardenY: finiteNumber(object.gardenY, NaN),
      imageX: finiteNumber(object.imageCenterX, NaN),
      imageY: finiteNumber(object.imageCenterY, NaN),
      visualRadiusX: finiteNumber(object.visualRadiusX, 1),
      visualRadiusY: finiteNumber(object.visualRadiusY, 1),
      footprintRadiusX: finiteNumber(object.footprintRadiusX, 1),
      footprintRadiusY: finiteNumber(object.footprintRadiusY, 1),
    }))
    .filter((entry) => Number.isFinite(entry.gardenX) && Number.isFinite(entry.gardenY));

  const pairPlacements = Array.isArray(state.placementData?.pairPlacements) ? state.placementData.pairPlacements : null;
  const currentPlacements =
    pairPlacements?.length
      ? pairPlacements
      : [
          {
            gardenX: values.gardenX,
            gardenY: values.gardenY,
            imageCenterX: values.imageX,
            imageCenterY: values.imageY,
          },
        ];
  const currentEntries = currentPlacements
    .map((placement) => ({
      current: true,
      gardenX: finiteNumber(placement.gardenX, NaN),
      gardenY: finiteNumber(placement.gardenY, NaN),
      imageX: finiteNumber(placement.imageCenterX ?? values.imageX, NaN),
      imageY: finiteNumber(placement.imageCenterY ?? values.imageY, NaN),
      visualRadiusX: finiteNumber(values.visualRadiusX, 1),
      visualRadiusY: finiteNumber(values.visualRadiusY, 1),
      footprintRadiusX: finiteNumber(values.footprintRadiusX, 1),
      footprintRadiusY: finiteNumber(values.footprintRadiusY, 1),
    }))
    .filter((entry) => Number.isFinite(entry.gardenX) && Number.isFinite(entry.gardenY));

  return [...historyEntries, ...currentEntries];
}

function mulberry32(seed) {
  return function random() {
    let value = (seed += 0x6d2b79f5);
    value = Math.imul(value ^ (value >>> 15), value | 1);
    value ^= value + Math.imul(value ^ (value >>> 7), value | 61);
    return ((value ^ (value >>> 14)) >>> 0) / 4294967296;
  };
}

function hashText(text) {
  let hash = 2166136261;
  for (let index = 0; index < text.length; index += 1) {
    hash ^= text.charCodeAt(index);
    hash = Math.imul(hash, 16777619);
  }
  return hash >>> 0;
}

function gardenToImagePoint(gardenX, gardenY) {
  const imageWidth = Number(state.currentImage?.width || state.layoutData?.imageWidth || 1024);
  const imageHeight = Number(state.currentImage?.height || state.layoutData?.imageHeight || 1024);
  const polygon =
    state.layoutData?.foundationTopPolygon || {
      top: { x: imageWidth * 0.5, y: imageHeight * 0.25 },
      right: { x: imageWidth * 0.78, y: imageHeight * 0.5 },
      bottom: { x: imageWidth * 0.5, y: imageHeight * 0.75 },
      left: { x: imageWidth * 0.22, y: imageHeight * 0.5 },
    };
  const x =
    polygon.top.x * (1 - gardenX) * (1 - gardenY) +
    polygon.right.x * gardenX * (1 - gardenY) +
    polygon.bottom.x * gardenX * gardenY +
    polygon.left.x * (1 - gardenX) * gardenY;
  const y =
    polygon.top.y * (1 - gardenX) * (1 - gardenY) +
    polygon.right.y * gardenX * (1 - gardenY) +
    polygon.bottom.y * gardenX * gardenY +
    polygon.left.y * (1 - gardenX) * gardenY;
  return { x: Math.round(x), y: Math.round(y) };
}

function polygonPointEntries(polygon) {
  return ["top", "right", "bottom", "left"]
    .map((key) => ({ key, point: polygon?.[key] }))
    .filter((entry) => entry.point);
}

function setSvgPlaceholder(svg, message) {
  if (!svg) return;
  svg.innerHTML = `
    <rect x="20" y="24" width="280" height="132" rx="8" class="svg-image-frame"></rect>
    <text x="160" y="94" text-anchor="middle" class="svg-label">${message}</text>
  `;
}

function renderFoundationDiagrams() {
  if (!state.layoutData?.foundationTopPolygon) {
    setSvgPlaceholder(els.foundationGardenDiagram, "OpenCV解析後に表示");
    setSvgPlaceholder(els.foundationImageDiagram, "OpenCV解析後に表示");
    return;
  }

  const polygon = state.layoutData.foundationTopPolygon;
  const imageWidth = Number(state.layoutData.imageWidth || state.currentImage?.width || 4096);
  const imageHeight = Number(state.layoutData.imageHeight || state.currentImage?.height || 4096);
  const gardenLeft = 85;
  const gardenTop = 22;
  const gardenSize = 146;
  const gardenPoints = {
    topLeft: { x: gardenLeft, y: gardenTop, label: "top-left", coord: "(0, 0)", textX: gardenLeft + 8, anchor: "start" },
    topRight: {
      x: gardenLeft + gardenSize,
      y: gardenTop,
      label: "top-right",
      coord: "(1, 0)",
      textX: gardenLeft + gardenSize - 8,
      anchor: "end",
    },
    bottomRight: {
      x: gardenLeft + gardenSize,
      y: gardenTop + gardenSize,
      label: "bottom-right",
      coord: "(1, 1)",
      textX: gardenLeft + gardenSize - 8,
      anchor: "end",
    },
    bottomLeft: {
      x: gardenLeft,
      y: gardenTop + gardenSize,
      label: "bottom-left",
      coord: "(0, 1)",
      textX: gardenLeft + 8,
      anchor: "start",
    },
  };
  const gardenPolygon = ["topLeft", "topRight", "bottomRight", "bottomLeft"].map((key) => `${gardenPoints[key].x},${gardenPoints[key].y}`).join(" ");
  els.foundationGardenDiagram.innerHTML = `
    <polygon points="${gardenPolygon}" class="svg-foundation-flat"></polygon>
    <line x1="${gardenPoints.topLeft.x}" y1="${(gardenPoints.topLeft.y + gardenPoints.bottomLeft.y) / 2}" x2="${gardenPoints.topRight.x}" y2="${(gardenPoints.topRight.y + gardenPoints.bottomRight.y) / 2}" class="svg-grid-line"></line>
    <line x1="${(gardenPoints.topLeft.x + gardenPoints.topRight.x) / 2}" y1="${gardenPoints.topLeft.y}" x2="${(gardenPoints.bottomLeft.x + gardenPoints.bottomRight.x) / 2}" y2="${gardenPoints.bottomLeft.y}" class="svg-grid-line"></line>
    ${Object.values(gardenPoints)
      .map(
        (point) => `
          <circle cx="${point.x}" cy="${point.y}" r="6" class="svg-point"></circle>
          <text x="${point.textX}" y="${point.y - 8}" text-anchor="${point.anchor}" class="svg-label">${point.label}</text>
          <text x="${point.textX}" y="${point.y + 15}" text-anchor="${point.anchor}" class="svg-label">${point.coord}</text>
        `,
      )
      .join("")}
  `;

  const imageFrame = fitRectToAspect({
    x: 28,
    y: 24,
    width: 264,
    height: 142,
    sourceWidth: imageWidth,
    sourceHeight: imageHeight,
  });
  const imageLeft = imageFrame.x;
  const imageTop = imageFrame.y;
  const imageBoxW = imageFrame.width;
  const imageBoxH = imageFrame.height;
  const scaled = Object.fromEntries(
    polygonPointEntries(polygon).map(({ key, point }) => [
      key,
      {
        x: imageLeft + (Number(point.x) / imageWidth) * imageBoxW,
        y: imageTop + (Number(point.y) / imageHeight) * imageBoxH,
        source: point,
      },
    ]),
  );
  const imagePolygon = ["top", "right", "bottom", "left"].map((key) => `${scaled[key].x},${scaled[key].y}`).join(" ");
  els.foundationImageDiagram.innerHTML = `
    <rect x="${imageLeft}" y="${imageTop}" width="${imageBoxW}" height="${imageBoxH}" rx="6" class="svg-image-frame"></rect>
    <polygon points="${imagePolygon}" class="svg-foundation-iso muted-fill"></polygon>
    ${Object.entries(scaled)
      .map(
        ([key, point]) => `
          <circle cx="${point.x}" cy="${point.y}" r="5" class="svg-point-alt"></circle>
          <text x="${point.x + 7}" y="${point.y - 7}" class="svg-label">${key}</text>
        `,
      )
      .join("")}
    <text x="28" y="184" class="svg-label">image ${imageWidth} x ${imageHeight}</text>
  `;
}

function renderLayoutSummary() {
  renderFoundationDiagrams();
  if (!state.layoutData) {
    els.layoutStatus.textContent = "未解析";
    els.layoutSummary.textContent = "OpenCV解析を実行すると、foundationTopPolygonの4点と抽出指標を表示します。";
    return;
  }
  const metrics = state.layoutData.metrics || {};
  const polygon = state.layoutData.foundationTopPolygon || {};
  els.layoutStatus.textContent = `${state.layoutData.engine} / confidence ${formatNumber(metrics.confidence || 0, 2)}`;
  const rows = polygonPointEntries(polygon)
    .map(
      ({ key, point }) => `
        <div>
          <strong>${key}</strong><br>
          <code>x: ${formatNumber(point.x, 0)}, y: ${formatNumber(point.y, 0)}</code>
        </div>
      `,
    )
    .join("");
  els.layoutSummary.innerHTML = `
    <div class="foundation-values-grid">
      <div><strong>engine</strong><br><code>${state.layoutData.engine}</code></div>
      <div><strong>image</strong><br><code>${state.layoutData.imageWidth} x ${state.layoutData.imageHeight}</code></div>
      <div><strong>detectedAreaRatio</strong><br><code>${formatNumber(metrics.detectedAreaRatio || 0, 4)}</code></div>
      <div><strong>rectAreaRatio</strong><br><code>${formatNumber(metrics.rectAreaRatio || 0, 4)}</code></div>
      <div><strong>confidence</strong><br><code>${formatNumber(metrics.confidence || 0, 2)}</code></div>
      <div><strong>selectedContours</strong><br><code>${metrics.selectedContourCount || 0} / ${metrics.totalContourCount || 0}</code></div>
      <div><strong>fallback</strong><br><code>${metrics.fallbackUsed ? metrics.fallbackReason || "used" : "none"}</code></div>
      ${rows}
    </div>
  `;
}

function renderSizeCell(label, value) {
  const cell = document.createElement("div");
  cell.className = "condition-size-cell";
  const labelNode = document.createElement("span");
  labelNode.textContent = label;
  const valueNode = document.createElement("strong");
  valueNode.textContent = value;
  cell.append(labelNode, valueNode);
  return cell;
}

function renderRegionDiagram(svg, values) {
  if (!svg) return;
  const maskW = Math.max(1, Number(values.maskWidth || 1));
  const maskH = Math.max(1, Number(values.maskHeight || 1));
  const visualX = Math.max(1, Number(values.visualRadiusX || 1));
  const visualY = Math.max(1, Number(values.visualRadiusY || 1));
  const footprintX = Math.max(1, Number(values.footprintRadiusX || 1));
  const footprintY = Math.max(1, Number(values.footprintRadiusY || 1));
  const mask = upwardExtendedMaskEllipse(0, 0, maskW, maskH);
  const maxX = Math.max(Math.abs(mask.left), Math.abs(mask.right), visualX, footprintX);
  const maxY = Math.max(Math.abs(mask.top), Math.abs(mask.bottom), visualY, footprintY);
  const scale = Math.min(118 / maxX, 62 / maxY);
  const cx = 160;
  const cy = 88;
  svg.innerHTML = `
    <ellipse cx="${cx + mask.centerX * scale}" cy="${cy + mask.centerY * scale}" rx="${mask.radiusX * scale}" ry="${mask.radiusY * scale}" class="svg-mask"></ellipse>
    <ellipse cx="${cx}" cy="${cy}" rx="${visualX * scale}" ry="${visualY * scale}" class="svg-visual"></ellipse>
    <ellipse cx="${cx}" cy="${cy}" rx="${footprintX * scale}" ry="${footprintY * scale}" class="svg-footprint"></ellipse>
    <line x1="${cx}" y1="20" x2="${cx}" y2="156" class="svg-crosshair"></line>
    <line x1="36" y1="${cy}" x2="284" y2="${cy}" class="svg-crosshair"></line>
    <text x="32" y="174" class="svg-label">mask ${maskW}x${maskH} / visual ${visualX}x${visualY} / footprint ${footprintX}x${footprintY}</text>
  `;
}

function renderConditionGardenDiagram(svg, values) {
  if (!svg) return;
  const imageWidth = Number(state.layoutData?.imageWidth || state.currentImage?.width || state.maskImage?.width || 4096);
  const imageHeight = Number(state.layoutData?.imageHeight || state.currentImage?.height || state.maskImage?.height || 4096);
  const foundationBounds = foundationImageBounds(imageWidth, imageHeight);
  const gardenLeft = 89;
  const gardenTop = 24;
  const gardenSize = 142;
  const cx = gardenLeft + gardenSize / 2;
  const cy = gardenTop + gardenSize / 2;
  const radiusScaleX = gardenSize / foundationBounds.width;
  const radiusScaleY = gardenSize / foundationBounds.height;
  const maskW = Math.max(1, Number(values.maskWidth || 1));
  const maskH = Math.max(1, Number(values.maskHeight || 1));
  const visualX = Math.max(1, Number(values.visualRadiusX || 1));
  const visualY = Math.max(1, Number(values.visualRadiusY || 1));
  const footprintX = Math.max(1, Number(values.footprintRadiusX || 1));
  const footprintY = Math.max(1, Number(values.footprintRadiusY || 1));
  const mask = upwardExtendedMaskEllipse(0, 0, maskW, maskH);

  svg.innerHTML = `
    <rect x="${gardenLeft}" y="${gardenTop}" width="${gardenSize}" height="${gardenSize}" rx="4" class="svg-foundation-flat"></rect>
    <line x1="${gardenLeft}" y1="${cy}" x2="${gardenLeft + gardenSize}" y2="${cy}" class="svg-grid-line"></line>
    <line x1="${cx}" y1="${gardenTop}" x2="${cx}" y2="${gardenTop + gardenSize}" class="svg-grid-line"></line>
    <ellipse cx="${cx + mask.centerX * radiusScaleX}" cy="${cy + mask.centerY * radiusScaleY}" rx="${mask.radiusX * radiusScaleX}" ry="${mask.radiusY * radiusScaleY}" class="svg-mask"></ellipse>
    <ellipse cx="${cx}" cy="${cy}" rx="${visualX * radiusScaleX}" ry="${visualY * radiusScaleY}" class="svg-visual"></ellipse>
    <ellipse cx="${cx}" cy="${cy}" rx="${footprintX * radiusScaleX}" ry="${footprintY * radiusScaleY}" class="svg-footprint"></ellipse>
    <circle cx="${cx}" cy="${cy}" r="5" class="svg-current-point"></circle>
    <text x="${gardenLeft - 4}" y="${gardenTop - 7}" class="svg-label">(0,0)</text>
    <text x="${gardenLeft + gardenSize - 18}" y="${gardenTop + gardenSize + 16}" class="svg-label">(1,1)</text>
    <text x="${gardenLeft}" y="184" class="svg-label">center garden(0.5, 0.5)</text>
  `;
}

function renderConditionImageDiagram(svg, values) {
  if (!svg) return;
  const imageWidth = Number(state.layoutData?.imageWidth || state.currentImage?.width || state.maskImage?.width || 4096);
  const imageHeight = Number(state.layoutData?.imageHeight || state.currentImage?.height || state.maskImage?.height || 4096);
  const imageFrame = fitRectToAspect({
    x: 42,
    y: 30,
    width: 236,
    height: 132,
    sourceWidth: imageWidth,
    sourceHeight: imageHeight,
  });
  const imageLeft = imageFrame.x;
  const imageTop = imageFrame.y;
  const imageBoxW = imageFrame.width;
  const imageBoxH = imageFrame.height;
  const cx = imageLeft + imageBoxW / 2;
  const cy = imageTop + imageBoxH / 2;
  const maskW = Math.max(1, Number(values.maskWidth || 1));
  const maskH = Math.max(1, Number(values.maskHeight || 1));
  const visualX = Math.max(1, Number(values.visualRadiusX || 1));
  const visualY = Math.max(1, Number(values.visualRadiusY || 1));
  const footprintX = Math.max(1, Number(values.footprintRadiusX || 1));
  const footprintY = Math.max(1, Number(values.footprintRadiusY || 1));
  const mask = upwardExtendedMaskEllipse(0, 0, maskW, maskH);
  const layoutPolygon = state.layoutData?.foundationTopPolygon || null;
  const polygonPoints = layoutPolygon
    ? ["top", "right", "bottom", "left"]
        .map((key) => {
          const point = layoutPolygon[key];
          const x = imageLeft + (Number(point.x) / imageWidth) * imageBoxW;
          const y = imageTop + (Number(point.y) / imageHeight) * imageBoxH;
          return `${x},${y}`;
        })
        .join(" ")
    : "";

  svg.innerHTML = `
    <rect x="${imageLeft}" y="${imageTop}" width="${imageBoxW}" height="${imageBoxH}" rx="6" class="svg-image-frame"></rect>
    ${polygonPoints ? `<polygon points="${polygonPoints}" class="svg-foundation-iso muted-fill"></polygon>` : ""}
    <ellipse cx="${cx + (mask.centerX / imageWidth) * imageBoxW}" cy="${cy + (mask.centerY / imageHeight) * imageBoxH}" rx="${(mask.radiusX / imageWidth) * imageBoxW}" ry="${(mask.radiusY / imageHeight) * imageBoxH}" class="svg-mask"></ellipse>
    <ellipse cx="${cx}" cy="${cy}" rx="${(visualX / imageWidth) * imageBoxW}" ry="${(visualY / imageHeight) * imageBoxH}" class="svg-visual"></ellipse>
    <ellipse cx="${cx}" cy="${cy}" rx="${(footprintX / imageWidth) * imageBoxW}" ry="${(footprintY / imageHeight) * imageBoxH}" class="svg-footprint"></ellipse>
    <circle cx="${cx}" cy="${cy}" r="5" class="svg-current-point"></circle>
    <line x1="${cx}" y1="${imageTop}" x2="${cx}" y2="${imageTop + imageBoxH}" class="svg-crosshair"></line>
    <line x1="${imageLeft}" y1="${cy}" x2="${imageLeft + imageBoxW}" y2="${cy}" class="svg-crosshair"></line>
    <text x="42" y="22" class="svg-label">image ${imageWidth} x ${imageHeight}</text>
    <text x="42" y="180" class="svg-label">center image(${formatNumber(imageWidth / 2, 0)}, ${formatNumber(imageHeight / 2, 0)})</text>
  `;
}

function renderConditionSizePreview() {
  if (!els.conditionSizeSummary) return;
  const pairMode = isPairSection();
  const primaryObject = selectedObject(pairMode ? els.objectOneSelect : els.objectSelect);
  const secondaryObject = pairMode ? selectedObject(els.objectTwoSelect) : null;
  const values = currentSizeValuesFromInputs();
  const objectText =
    pairMode && secondaryObject
      ? `${primaryObject?.label || "未選択"} / ${secondaryObject.label}`
      : primaryObject?.label || "未選択";
  const sizeText =
    primaryObject && secondaryObject && secondaryObject.size !== primaryObject.size
      ? `${primaryObject.size} / ${secondaryObject.size}`
      : primaryObject?.size || "未選択";

  if (els.conditionObjectSize) {
    els.conditionObjectSize.textContent = sizeText;
  }
  els.conditionSizeSummary.innerHTML = "";
  [
    ["rank", currentRank() || "-"],
    ["object", objectText],
    ["mask", `${values.maskWidth} x ${values.maskHeight}`],
    ["visual", `${values.visualRadiusX} x ${values.visualRadiusY}`],
    ["footprint", `${values.footprintRadiusX} x ${values.footprintRadiusY}`],
    ["size preset", sizeText],
  ].forEach(([label, value]) => {
    els.conditionSizeSummary.appendChild(renderSizeCell(label, value));
  });
  renderConditionGardenDiagram(els.conditionGardenDiagram, values);
  renderConditionImageDiagram(els.conditionImageDiagram, values);
}

function renderDiagrams(values) {
  const gardenX = clamp(Number(values.gardenX || 0), 0, 1);
  const gardenY = clamp(Number(values.gardenY || 0), 0, 1);
  const imageWidth = Number(state.currentImage?.width || state.maskImage?.width || 4096);
  const imageHeight = Number(state.currentImage?.height || state.maskImage?.height || 4096);
  const placementEntries = diagramPlacementEntries(values);
  const foundationBounds = foundationImageBounds(imageWidth, imageHeight);
  const gardenLeft = 89;
  const gardenTop = 24;
  const gardenSize = 142;
  const radiusScaleX = gardenSize / foundationBounds.width;
  const radiusScaleY = gardenSize / foundationBounds.height;
  const gardenPx = gardenLeft + gardenX * gardenSize;
  const gardenPy = gardenTop + gardenY * gardenSize;
  const gardenEntryPoint = (entry) => {
    const gx = clamp(entry.gardenX, 0, 1);
    const gy = clamp(entry.gardenY, 0, 1);
    return {
      flatX: gardenLeft + gx * gardenSize,
      flatY: gardenTop + gy * gardenSize,
    };
  };
  const gardenObjectLayer = (entry) => {
    const point = gardenEntryPoint(entry);
    const visualRx = Math.max(2, Math.min(44, entry.visualRadiusX * radiusScaleX));
    const visualRy = Math.max(2, Math.min(44, entry.visualRadiusY * radiusScaleY));
    const footprintRx = Math.max(2, Math.min(44, entry.footprintRadiusX * radiusScaleX));
    const footprintRy = Math.max(2, Math.min(44, entry.footprintRadiusY * radiusScaleY));
    const visualClass = entry.current ? "svg-current-visual" : "svg-history-visual";
    const footprintClass = entry.current ? "svg-current-footprint" : "svg-history-footprint";
    const pointClass = entry.current ? "svg-current-point" : "svg-point-alt";
    return `
      <ellipse cx="${point.flatX}" cy="${point.flatY}" rx="${visualRx}" ry="${visualRy}" class="${visualClass}"></ellipse>
      <ellipse cx="${point.flatX}" cy="${point.flatY}" rx="${footprintRx}" ry="${footprintRy}" class="${footprintClass}"></ellipse>
      <circle cx="${point.flatX}" cy="${point.flatY}" r="${entry.current ? 5 : 3.5}" class="${pointClass}"></circle>
    `;
  };
  const historyGardenLayers = placementEntries
    .filter((entry) => !entry.current)
    .map(gardenObjectLayer)
    .join("");
  const currentGardenLayers = placementEntries
    .filter((entry) => entry.current)
    .map(gardenObjectLayer)
    .join("");

  els.gardenCoordinateDiagram.innerHTML = `
    <rect x="${gardenLeft}" y="${gardenTop}" width="${gardenSize}" height="${gardenSize}" rx="4" class="svg-foundation-flat"></rect>
    <line x1="${gardenLeft}" y1="${gardenTop + gardenSize / 2}" x2="${gardenLeft + gardenSize}" y2="${gardenTop + gardenSize / 2}" class="svg-grid-line"></line>
    <line x1="${gardenLeft + gardenSize / 2}" y1="${gardenTop}" x2="${gardenLeft + gardenSize / 2}" y2="${gardenTop + gardenSize}" class="svg-grid-line"></line>
    <text x="${gardenLeft - 4}" y="${gardenTop - 7}" class="svg-label">(0,0)</text>
    <text x="${gardenLeft + gardenSize - 18}" y="${gardenTop + gardenSize + 16}" class="svg-label">(1,1)</text>
    ${historyGardenLayers}
    ${currentGardenLayers || `<circle cx="${gardenPx}" cy="${gardenPy}" r="6" class="svg-current-point"></circle>`}
    <text x="${gardenLeft}" y="184" class="svg-label">garden(${formatNumber(gardenX)}, ${formatNumber(gardenY)})</text>
  `;

  const imageX = clamp(Number(values.imageX || values.maskCenterX || 0), 0, imageWidth);
  const imageY = clamp(Number(values.imageY || values.maskCenterY || 0), 0, imageHeight);
  const maskCenterX = clamp(Number(values.maskCenterX || imageX), 0, imageWidth);
  const maskCenterY = clamp(Number(values.maskCenterY || imageY), 0, imageHeight);
  const imageFrame = fitRectToAspect({
    x: 42,
    y: 30,
    width: 236,
    height: 132,
    sourceWidth: imageWidth,
    sourceHeight: imageHeight,
  });
  const imageLeft = imageFrame.x;
  const imageTop = imageFrame.y;
  const imageBoxW = imageFrame.width;
  const imageBoxH = imageFrame.height;
  const layoutPolygon = state.layoutData?.foundationTopPolygon || null;
  const polygonPoints = layoutPolygon
    ? ["top", "right", "bottom", "left"]
        .map((key) => {
          const point = layoutPolygon[key];
          const x = imageLeft + (Number(point.x) / imageWidth) * imageBoxW;
          const y = imageTop + (Number(point.y) / imageHeight) * imageBoxH;
          return `${x},${y}`;
        })
        .join(" ")
    : "";
  const markerX = imageLeft + (imageX / imageWidth) * imageBoxW;
  const markerY = imageTop + (imageY / imageHeight) * imageBoxH;
  const mask = upwardExtendedMaskEllipse(maskCenterX, maskCenterY, Number(values.maskWidth || 1), Number(values.maskHeight || 1));
  const maskX = imageLeft + (mask.centerX / imageWidth) * imageBoxW;
  const maskY = imageTop + (mask.centerY / imageHeight) * imageBoxH;
  const maskRx = Math.max(3, (mask.radiusX / imageWidth) * imageBoxW);
  const maskRy = Math.max(3, (mask.radiusY / imageHeight) * imageBoxH);
  const imageEntryPoint = (entry) => {
    if (Number.isFinite(entry.imageX) && Number.isFinite(entry.imageY)) {
      return { x: entry.imageX, y: entry.imageY };
    }
    const point = gardenToImagePoint(entry.gardenX, entry.gardenY);
    return { x: point.x, y: point.y };
  };
  const imageObjectLayer = (entry) => {
    const point = imageEntryPoint(entry);
    const cx = imageLeft + (clamp(point.x, 0, imageWidth) / imageWidth) * imageBoxW;
    const cy = imageTop + (clamp(point.y, 0, imageHeight) / imageHeight) * imageBoxH;
    const visualRx = Math.max(2, (entry.visualRadiusX / imageWidth) * imageBoxW);
    const visualRy = Math.max(2, (entry.visualRadiusY / imageHeight) * imageBoxH);
    const footprintRx = Math.max(2, (entry.footprintRadiusX / imageWidth) * imageBoxW);
    const footprintRy = Math.max(2, (entry.footprintRadiusY / imageHeight) * imageBoxH);
    const visualClass = entry.current ? "svg-current-visual" : "svg-history-visual";
    const footprintClass = entry.current ? "svg-current-footprint" : "svg-history-footprint";
    return `
      <ellipse cx="${cx}" cy="${cy}" rx="${visualRx}" ry="${visualRy}" class="${visualClass}"></ellipse>
      <ellipse cx="${cx}" cy="${cy}" rx="${footprintRx}" ry="${footprintRy}" class="${footprintClass}"></ellipse>
    `;
  };
  const historyImageLayers = placementEntries
    .filter((entry) => !entry.current)
    .map(imageObjectLayer)
    .join("");
  const currentImageLayers = placementEntries
    .filter((entry) => entry.current)
    .map(imageObjectLayer)
    .join("");

  els.imageCoordinateDiagram.innerHTML = `
    <rect x="${imageLeft}" y="${imageTop}" width="${imageBoxW}" height="${imageBoxH}" rx="6" class="svg-image-frame"></rect>
    ${polygonPoints ? `<polygon points="${polygonPoints}" class="svg-foundation-iso muted-fill"></polygon>` : ""}
    ${historyImageLayers}
    <ellipse cx="${maskX}" cy="${maskY}" rx="${maskRx}" ry="${maskRy}" class="svg-mask"></ellipse>
    ${currentImageLayers}
    <circle cx="${markerX}" cy="${markerY}" r="5" class="svg-current-point"></circle>
    <line x1="${markerX}" y1="${imageTop}" x2="${markerX}" y2="${imageTop + imageBoxH}" class="svg-crosshair"></line>
    <line x1="${imageLeft}" y1="${markerY}" x2="${imageLeft + imageBoxW}" y2="${markerY}" class="svg-crosshair"></line>
    <text x="42" y="22" class="svg-label">${layoutPolygon ? `image ${imageWidth} x ${imageHeight}` : "foundationTopPolygon 未解析"}</text>
    <text x="42" y="180" class="svg-label">image(${formatNumber(imageX, 0)}, ${formatNumber(imageY, 0)}) mask(${formatNumber(maskCenterX, 0)}, ${formatNumber(maskCenterY, 0)})</text>
  `;

  renderRegionDiagram(els.regionDiagram, values);
}

function renderServerValues() {
  const values = getServerValues();
  els.serverValuesGrid.innerHTML = "";
  for (const [key, value] of Object.entries(values)) {
    const cell = document.createElement("div");
    cell.className = "value-cell";
    const label = document.createElement("span");
    label.textContent = key;
    const body = document.createElement("strong");
    body.textContent = value && typeof value === "object" ? JSON.stringify(value) : String(value ?? "");
    cell.append(label, body);
    els.serverValuesGrid.appendChild(cell);
  }
  renderConditionSizePreview();
  renderDiagrams(values);
}

function setStepClass(card, status) {
  card.classList.toggle("active", status === "active");
  card.classList.toggle("done", status === "done");
}

function hasInitialRun() {
  return state.runs.some((run) => isGeneratedRun(run) && isInitialSection(run.section || ""));
}

function stepDoneMap() {
  const record = selectedDayRecord();
  const generationConditionsConfirmed = state.confirmedConditionDays.has(Number(state.selectedDay));
  const generationConditionsReady = Boolean(currentRank() && selectedObject());
  return {
    step1: hasInitialRun() || Boolean(state.currentImage),
    step2: Boolean(state.layoutData),
    step3:
      generationConditionsReady &&
      (generationConditionsConfirmed || Boolean(state.placementData) || record?.status === "generated" || record?.status === "saved"),
    step4: Boolean(state.placementData && state.maskImage),
    step5: isGeneratedDayRecord(record),
  };
}

function setActiveStep(stepId) {
  if (!STEP_ORDER.includes(stepId)) return;
  state.activeStepId = stepId;
  state.activeWorkbench = "steps";
  syncExecutionDefaultsForStep(stepId);
  renderWorkflow();
  if (stepId === "step1" || stepId === "step5") {
    renderPrompt({ translate: stepId === "step1" }).catch((error) => setStatus(error.message, true));
  }
}

function setActiveWorkbench(workbench, { refresh = true } = {}) {
  state.activeWorkbench = workbench || "steps";
  for (const view of document.querySelectorAll("[data-workbench-view]")) {
    view.classList.toggle("hidden", view.dataset.workbenchView !== state.activeWorkbench);
  }
  for (const button of els.workbenchSwitchButtons) {
    button.classList.toggle("active", button.dataset.workbenchTarget === state.activeWorkbench);
  }
  if (!refresh) return;
  if (state.activeWorkbench === "values") {
    renderServerValues();
  } else if (state.activeWorkbench === "history") {
    renderHistory();
  }
}

function mountPromptBlock(activeStepId) {
  const host = activeStepId === "step1" ? els.step1PromptHost : activeStepId === "step5" ? els.step5PromptHost : null;
  if (!host || !els.sharedPromptBlock || els.sharedPromptBlock.parentElement === host) return;
  host.appendChild(els.sharedPromptBlock);
}

function renderWorkbench() {
  const activeStepId = state.activeStepId || currentStepInfo().stepId;
  const meta = STEP_META[activeStepId] || STEP_META.step1;
  const done = stepDoneMap();
  els.workbenchStepIndex.textContent = meta.index;
  els.workbenchTitle.textContent = meta.label;
  els.workbenchLead.textContent = meta.lead;
  els.workbenchStepStatus.textContent = done[activeStepId] ? "確認済み" : "確認待ち";
  els.workbenchStepStatus.classList.toggle("done", Boolean(done[activeStepId]));
  for (const pane of document.querySelectorAll("[data-workbench-step]")) {
    pane.classList.toggle("hidden", pane.dataset.workbenchStep !== activeStepId);
  }
  const index = STEP_ORDER.indexOf(activeStepId);
  els.prevStepButton.disabled = index <= 0;
  els.nextStepButton.textContent = meta.nextLabel || "次のステップへ";
  if (activeStepId === "step5" && Number(state.selectedDay) >= INPAINTING_TARGET && done.step5) {
    els.nextStepButton.textContent = "試行完了";
  }
  mountPromptBlock(activeStepId);
  refreshWorkbenchRefs();
  setActiveWorkbench(state.activeWorkbench, { refresh: false });
}

function renderWorkflow() {
  const inpaintingCount = Math.min(getInpaintingRunCount(), INPAINTING_TARGET);
  els.inpaintingProgress.textContent = `${inpaintingCount}/${INPAINTING_TARGET}`;

  const done = stepDoneMap();
  for (const card of els.workflowStepList.querySelectorAll("[data-flow-step]")) {
    const stepId = card.dataset.flowStep;
    card.classList.toggle("done", Boolean(done[stepId]));
    card.classList.toggle("active", state.activeStepId === stepId);
  }
  renderDayStrip();
  renderCycleProgress();
  renderWorkbench();
}

function renderPlaceholderLine(missing = []) {
  els.placeholderLine.innerHTML = "";
  if (!missing.length) {
    const ok = document.createElement("span");
    ok.className = "chip";
    ok.textContent = "未解決placeholderなし";
    els.placeholderLine.appendChild(ok);
    return;
  }
  for (const item of missing) {
    const chip = document.createElement("span");
    chip.className = "chip warn";
    chip.textContent = `{${item}}`;
    els.placeholderLine.appendChild(chip);
  }
}

async function renderPrompt({ translate = false } = {}) {
  const payload = {
    section: els.sectionSelect.value,
    variables: getVariables(),
    allowPlaceholders: true,
    translatePrompt: translate,
  };
  const result = await api("/api/render-prompt", {
    method: "POST",
    body: JSON.stringify(payload),
  });
  els.renderedPromptEditor.value = result.text;
  renderPlaceholderLine(result.missingPlaceholders || []);
  if (translate) {
    setTranslation(result.translation, result.text);
  } else if (els.translatedPromptEditor.dataset.source !== result.text) {
    invalidateTranslation();
  }
  return result;
}

async function translateCurrentPrompt() {
  const promptText = els.renderedPromptEditor.value;
  const result = await api("/api/translate-prompt", {
    method: "POST",
    body: JSON.stringify({ text: promptText }),
  });
  setTranslation(result.translation, promptText);
  return result.translation;
}

function setLatestOutput(run) {
  const image = run?.images?.[0];
  state.latestImage = image || null;
  if (!image) {
    els.latestOutput.className = "latest-output empty";
    els.latestOutput.textContent = "生成画像はまだありません";
    return;
  }
  els.latestOutput.className = "latest-output";
  els.latestOutput.innerHTML = "";
  const img = document.createElement("img");
  img.src = image.url;
  img.alt = "生成画像";
  els.latestOutput.appendChild(img);
}

function renderHistory() {
  els.historyList.innerHTML = "";
  els.historyCount.textContent = `${state.runs.length}件`;
  for (const run of state.runs) {
    const generated = isGeneratedRun(run);
    const card = document.createElement("article");
    card.className = "history-card";
    const title = document.createElement("h3");
    title.textContent = run.metadata?.step_label ? `${run.metadata.step_label} / ${run.section || run.id}` : run.section || run.id;
    const meta = document.createElement("p");
    meta.textContent = `${run.createdAt || ""} / ${run.model || run.metadata?.step_kind || ""}`;
    card.append(title, meta);

    if (run.images?.[0]) {
      const img = document.createElement("img");
      img.src = run.images[0].url;
      img.alt = run.section || "生成画像";
      card.appendChild(img);
    }

    const actions = document.createElement("div");
    actions.className = "history-actions";
    const useButton = document.createElement("button");
    useButton.type = "button";
    const canUseMask = run.metadata?.step_id === "step4" || run.metadata?.step_id === "step8";
    useButton.textContent = generated ? "画像を使用" : canUseMask ? "maskを使用" : "読み込み";
    const maskImage = canUseMask ? run.images?.find((image) => image.name.includes("mask") && !image.name.includes("overlay")) : null;
    useButton.disabled = generated ? !run.images?.[0] : !maskImage;
    useButton.addEventListener("click", () => {
      if (generated) {
        const image = run.images[0];
        updateMode("inpainting");
        setCurrentImage({ url: image.url, path: image.path, name: image.name }).catch((error) => setStatus(error.message, true));
        return;
      }
      if (maskImage) {
        setMaskImage({ url: maskImage.url, path: maskImage.path, name: maskImage.name }).catch((error) => setStatus(error.message, true));
      }
    });

    const promptButton = document.createElement("button");
    promptButton.type = "button";
    promptButton.textContent = "Prompt読込";
    promptButton.disabled = !run.promptText;
    promptButton.addEventListener("click", () => {
      els.renderedPromptEditor.value = run.promptText || "";
      els.translatedPromptEditor.value = run.promptTranslation || "";
      els.translatedPromptEditor.dataset.source = run.promptText || "";
      els.translatedPromptEditor.dataset.error = "";
      if (generated) setLatestOutput(run);
    });
    actions.append(useButton, promptButton);
    card.appendChild(actions);
    els.historyList.appendChild(card);
  }
  renderWorkflow();
}

async function refreshRuns() {
  const result = await api("/api/runs");
  state.runs = result.runs || [];
  const historyRun = state.runs.find((run) => Array.isArray(run?.metadata?.object_history));
  if (historyRun && !state.objectHistory.length) {
    state.objectHistory = historyRun.metadata.object_history;
  }
  const dayPlanRun = state.runs.find((run) => Array.isArray(run?.metadata?.day_plan));
  if (dayPlanRun) {
    state.dayPlan = dayPlanRun.metadata.day_plan;
    syncDayInputsFromRecord();
  }
  renderHistory();
  setLatestOutput(latestGeneratedRun());
}

async function analyzeLayout() {
  if (!state.currentImage) {
    setStatus("OpenCV解析には初期庭画像または現在画像が必要です。", true);
    return;
  }
  els.analyzeLayoutButton.disabled = true;
  setStatus("OpenCV解析中");
  try {
    const payload = {
      inputImagePath: state.currentImage?.path || "",
      inputImageDataUrl: state.currentImage?.path ? "" : state.currentImage?.dataUrl || "",
    };
    const result = await api("/api/analyze-layout", {
      method: "POST",
      body: JSON.stringify(payload),
    });
    const { opencvDebugImages = [], ...layoutData } = result.layout;
    state.layoutData = layoutData;
    await preparePathMaskData(layoutData);
    await setOpenCvDebugImages(opencvDebugImages);
    await setFoundationOverlayImage({ dataUrl: result.layout.foundationOverlayDataUrl, name: "foundation_top_polygon_overlay.png" });
    renderServerValues();
    renderWorkflow();
    await saveStepArtifacts({
      includeFoundationOverlay: true,
      stepId: "step2",
      stepLabel: STEP_META.step2.label,
    });
    setStatus(`OpenCV解析完了: ${result.layout.engine}`);
  } catch (error) {
    setStatus(error.message, true);
  } finally {
    els.analyzeLayoutButton.disabled = false;
  }
}

function nearestObjectScore(candidate, visualRadiusX) {
  if (!state.objectHistory.length) {
    const centerDistance = Math.hypot(candidate.gardenX - 0.5, candidate.gardenY - 0.5) * 180;
    return {
      densityScore: Math.max(0, 80 - centerDistance),
      clusterScore: 0,
      nearestDistance: null,
    };
  }

  let nearestDistance = Infinity;
  for (const object of state.objectHistory) {
    const distance = Math.hypot(candidate.imageX - object.imageCenterX, candidate.imageY - object.imageCenterY);
    nearestDistance = Math.min(nearestDistance, distance);
  }
  const ideal = visualRadiusX + Number($("visualRadiusXInput").value || 0) - Number(document.querySelector('[data-server-key="visualOverlapAllowance"]').value || 16);
  const densityScore = Math.max(0, 100 - Math.abs(nearestDistance - ideal) * 2);
  let clusterScore = -20;
  if (nearestDistance <= ideal * 1.2) clusterScore = 40;
  else if (nearestDistance <= ideal * 1.8) clusterScore = 20;
  return { densityScore, clusterScore, nearestDistance };
}

function footprintOverlapsObjectHistory(candidate, footprintRadiusX) {
  for (const object of state.objectHistory) {
    const distance = Math.hypot(candidate.imageX - object.imageCenterX, candidate.imageY - object.imageCenterY);
    const footprintGap = Number(object.footprintRadiusX || 0) + footprintRadiusX;
    if (distance < footprintGap) return true;
  }
  return false;
}

function calculatePlacement() {
  updateSleepRankFromScore();
  const object = selectedObject(isPairSection() ? els.objectOneSelect : els.objectSelect);
  if (!object) {
    setStatus("Objectを選択してください。", true);
    return false;
  }
  const candidateCount = Number(document.querySelector('[data-server-key="candidateCount"]').value || 200);
  const random = mulberry32(hashText(`${state.selectedDay}:${object.key}:${currentRank()}:${state.objectHistory.length}`));
  const visualRadiusX = Number($("visualRadiusXInput").value || 0);
  const footprintRadiusX = Number($("footprintRadiusXInput").value || 0);
  const footprintRadiusY = Number($("footprintRadiusYInput").value || 0);
  let best = null;

  for (let index = 0; index < candidateCount; index += 1) {
    const gardenX = 0.08 + random() * 0.84;
    const gardenY = 0.08 + random() * 0.84;
    const imagePoint = gardenToImagePoint(gardenX, gardenY);
    const candidateBase = { gardenX, gardenY, imageX: imagePoint.x, imageY: imagePoint.y };
    if (footprintOverlapsObjectHistory(candidateBase, footprintRadiusX)) continue;
    if (candidateFootprintPathOverlap(candidateBase, footprintRadiusX, footprintRadiusY, state.pathMaskData)) continue;
    const scoreParts = nearestObjectScore(candidateBase, visualRadiusX);
    const edgeDistance = Math.min(gardenX, gardenY, 1 - gardenX, 1 - gardenY) * 100;
    const edgePenalty = edgeDistance < 8 ? 40 : edgeDistance < 16 ? 20 : 0;
    const emptyAreaScore = state.objectHistory.length ? 20 : 45;
    const pathScore = Math.abs(gardenX - 0.5) > 0.18 ? 30 : 15;
    const maskPenalty = Number(document.querySelector('[data-server-key="maskOutsideRatio"]').value || 0) > 0.05 ? 20 : 0;
    const totalScore = scoreParts.densityScore + scoreParts.clusterScore + emptyAreaScore + pathScore - edgePenalty - maskPenalty;
    const candidate = {
      gardenX,
      gardenY,
      imageCenterX: imagePoint.x,
      imageCenterY: imagePoint.y,
      densityScore: Math.round(scoreParts.densityScore),
      clusterScore: Math.round(scoreParts.clusterScore),
      emptyAreaScore,
      pathScore,
      edgePenalty,
      maskPenalty,
      totalScore: Math.round(totalScore),
      nearestDistance: scoreParts.nearestDistance,
    };
    if (!best || candidate.totalScore > best.totalScore) best = candidate;
  }

  if (!best) {
    setStatus("有効な配置候補がありません。footprintを小さくするか履歴を減らしてください。", true);
    return false;
  }

  $("gardenXInput").value = best.gardenX.toFixed(3);
  $("gardenYInput").value = best.gardenY.toFixed(3);
  $("imageXInput").value = best.imageCenterX;
  $("imageYInput").value = best.imageCenterY;
  $("maskCenterXInput").value = best.imageCenterX;
  $("maskCenterYInput").value = best.imageCenterY;
  document.querySelector('[data-server-key="densityScore"]').value = best.densityScore;
  document.querySelector('[data-server-key="clusterScore"]').value = best.clusterScore;
  document.querySelector('[data-server-key="emptyAreaScore"]').value = best.emptyAreaScore;
  document.querySelector('[data-server-key="pathScore"]').value = best.pathScore;
  document.querySelector('[data-server-key="edgePenalty"]').value = best.edgePenalty;
  document.querySelector('[data-server-key="maskPenalty"]').value = best.maskPenalty;
  state.placementData = {
    ...best,
    candidateCount,
    rank: currentRank(),
    objectKey: object.key,
    objectLabel: object.label,
  };
  if (isPairSection()) {
    const offsetX = best.gardenX < 0.52 ? 0.09 : -0.09;
    const offsetY = best.gardenY < 0.52 ? 0.07 : -0.07;
    const secondGardenX = clamp(best.gardenX + offsetX, 0.08, 0.92);
    const secondGardenY = clamp(best.gardenY + offsetY, 0.08, 0.92);
    const secondPoint = gardenToImagePoint(secondGardenX, secondGardenY);
    state.placementData.pairPlacements = [
      { gardenX: best.gardenX, gardenY: best.gardenY, imageCenterX: best.imageCenterX, imageCenterY: best.imageCenterY },
      { gardenX: secondGardenX, gardenY: secondGardenY, imageCenterX: secondPoint.x, imageCenterY: secondPoint.y },
    ];
  }
  state.maskImage = null;
  state.overlayImage = null;
  setPreview(els.maskImagePreview, els.maskImageMeta, null, "mask未選択");
  setPreview(els.overlayImagePreview, els.overlayImageMeta, null, "overlay未生成");
  renderServerValues();
  renderWorkflow();
  setStatus(`配置計算完了: score ${best.totalScore}`);
  return true;
}

function commitGeneratedObjectHistory(run) {
  if (!run?.images?.[0]) return;
  const values = getServerValues();
  const pairPlacements = state.placementData?.pairPlacements || [];
  const objectOne = selectedObject(els.objectOneSelect);
  const objectTwo = selectedObject(els.objectTwoSelect);
  const makeObject = (index, placement, objectKey, objectLabel) => ({
    id: `day-${state.selectedDay}-${index}-${Date.now()}`,
    day: Number(state.selectedDay),
    rank: values.rank,
    objectIndex: index,
    objectKey,
    objectLabel,
    gardenX: Number(placement?.gardenX ?? values.gardenX),
    gardenY: Number(placement?.gardenY ?? values.gardenY),
    imageCenterX: Number(placement?.imageCenterX ?? values.imageX),
    imageCenterY: Number(placement?.imageCenterY ?? values.imageY),
    maskWidth: Number(values.maskWidth),
    maskHeight: Number(values.maskHeight),
    visualRadiusX: Number(values.visualRadiusX),
    visualRadiusY: Number(values.visualRadiusY),
    footprintRadiusX: Number(values.footprintRadiusX),
    footprintRadiusY: Number(values.footprintRadiusY),
    imagePath: run.images[0].path,
  });
  const objects = isPairSection()
    ? [
        makeObject(1, pairPlacements[0], objectOne?.key || values.objectKey, objectOne?.label || values.objectLabel),
        makeObject(2, pairPlacements[1], objectTwo?.key || values.objectKey, objectTwo?.label || values.objectLabel),
      ]
    : [makeObject(1, null, values.objectKey, values.objectLabel)];
  state.objectHistory = [...state.objectHistory, ...objects];
  const record = selectedDayRecord();
  if (record) {
    record.status = "generated";
    record.latestImagePath = objects[0].imagePath;
  }
}

async function saveStepArtifacts({
  includeOverlay = false,
  includeFoundationOverlay = false,
  stepId = null,
  stepLabel = null,
  includePrompt = false,
} = {}) {
  if (!state.currentImage && !state.maskImage && !(includeOverlay && state.overlayImage)) {
    const hasMetadata = state.layoutData || state.placementData || selectedDayRecord();
    if (!hasMetadata) return null;
  }
  const activeMeta = STEP_META[state.activeStepId] || STEP_META.step1;
  const step =
    stepId && stepLabel
      ? { id: stepId, label: stepLabel }
      : currentStepInfo().stepId === "step4" || state.maskImage
        ? { id: "step4", label: "配置・マスク生成" }
        : { id: "step2", label: "OpenCV解析" };
  const payload = {
    workflowRunId: state.workflowRunId,
    stepId: step.id,
    stepLabel: step.label,
    serverValues: getServerValues(),
    layoutData: state.layoutData,
    placementData: state.placementData,
    objectHistory: state.objectHistory,
    sleepRecord: selectedDayRecord(),
    dayPlan: state.dayPlan,
    latestImagePath: state.latestImage?.path || state.latestGeneratedRun?.images?.[0]?.path || selectedDayRecord()?.latestImagePath || "",
    inputImagePath: state.currentImage?.path || "",
    inputImageDataUrl: state.currentImage?.path ? "" : state.currentImage?.dataUrl || "",
    maskImagePath: state.maskImage?.path || "",
    maskImageDataUrl: state.maskImage?.path ? "" : state.maskImage?.dataUrl || "",
    overlayImageDataUrl: includeOverlay ? state.overlayImage?.dataUrl || "" : "",
    foundationOverlayDataUrl: includeFoundationOverlay ? state.foundationOverlayImage?.dataUrl || "" : "",
    opencvDebugImages: includeFoundationOverlay
      ? state.opencvDebugImages.map((image) => ({
          id: image.id,
          label: image.label,
          fileName: image.name,
          width: image.width,
          height: image.height,
          dataUrl: image.dataUrl || "",
        }))
      : [],
    promptText: includePrompt ? els.renderedPromptEditor.value || "" : "",
    promptTranslation: includePrompt && !els.translatedPromptEditor.dataset.error ? els.translatedPromptEditor.value || "" : "",
    promptTranslationProvider: includePrompt ? els.translatedPromptEditor.dataset.provider || "" : "",
  };
  const result = await api("/api/save-step", {
    method: "POST",
    body: JSON.stringify(payload),
  });
  state.runs = result.runs || [];
  renderHistory();
  setStatus(`保存しました: ${result.run?.id || activeMeta.label}`);
  return result;
}

async function createMaskFromControls({ save = true } = {}) {
  const width = state.currentImage?.width || 4096;
  const height = state.currentImage?.height || 4096;
  const centerX = Number($("maskCenterXInput").value || width / 2);
  const centerY = Number($("maskCenterYInput").value || height / 2);
  const maskWidth = Number($("maskWidthInput").value || 160);
  const maskHeight = Number($("maskHeightInput").value || 115);
  const canvas = document.createElement("canvas");
  canvas.width = width;
  canvas.height = height;
  const ctx = canvas.getContext("2d");
  ctx.fillStyle = "#000";
  ctx.fillRect(0, 0, width, height);
  ctx.fillStyle = "#fff";
  ctx.beginPath();
  const mask = upwardExtendedMaskEllipse(centerX, centerY, maskWidth, maskHeight);
  ctx.ellipse(mask.centerX, mask.centerY, mask.radiusX, mask.radiusY, 0, 0, Math.PI * 2);
  ctx.fill();
  if (isPairSection() && state.placementData?.pairPlacements?.[1]) {
    const second = state.placementData.pairPlacements[1];
    const secondMask = upwardExtendedMaskEllipse(second.imageCenterX, second.imageCenterY, maskWidth, maskHeight);
    ctx.beginPath();
    ctx.ellipse(secondMask.centerX, secondMask.centerY, secondMask.radiusX, secondMask.radiusY, 0, 0, Math.PI * 2);
    ctx.fill();
  }
  const dataUrl = canvas.toDataURL("image/png");
  await setMaskImage({ dataUrl, name: "generated_mask.png", width, height });
  state.overlayImage = null;
  setPreview(els.overlayImagePreview, els.overlayImageMeta, null, "overlay未生成");
  if (save) await saveStepArtifacts({ includeOverlay: false });
}

async function createOverlayDataUrl() {
  if (!state.currentImage || !state.maskImage) {
    throw new Error("overlay生成には前回画像とmaskが必要です。");
  }
  const current = await loadImageElement(imageSource(state.currentImage));
  const mask = await loadImageElement(imageSource(state.maskImage));
  const width = current.naturalWidth;
  const height = current.naturalHeight;
  const canvas = document.createElement("canvas");
  canvas.width = width;
  canvas.height = height;
  const ctx = canvas.getContext("2d");
  ctx.drawImage(current, 0, 0, width, height);

  const maskCanvas = document.createElement("canvas");
  maskCanvas.width = width;
  maskCanvas.height = height;
  const maskCtx = maskCanvas.getContext("2d", { willReadFrequently: true });
  maskCtx.drawImage(mask, 0, 0, width, height);
  const maskData = maskCtx.getImageData(0, 0, width, height);
  for (let index = 0; index < maskData.data.length; index += 4) {
    const brightness = (maskData.data[index] + maskData.data[index + 1] + maskData.data[index + 2]) / 3;
    if (brightness > 128) {
      maskData.data[index] = 47;
      maskData.data[index + 1] = 111;
      maskData.data[index + 2] = 94;
      maskData.data[index + 3] = 128;
    } else {
      maskData.data[index + 3] = 0;
    }
  }
  maskCtx.putImageData(maskData, 0, 0);
  ctx.drawImage(maskCanvas, 0, 0);
  return canvas.toDataURL("image/png");
}

async function overlayMaskOnCurrentImage({ save = true } = {}) {
  const dataUrl = await createOverlayDataUrl();
  await setOverlayImage({ dataUrl, name: "mask_overlay.png" });
  if (save) await saveStepArtifacts({ includeOverlay: true });
}

async function calculatePlacementAndMask() {
  await ensurePathMaskData();
  const placed = calculatePlacement();
  if (!placed) return;
  await createMaskFromControls({ save: false });
  if (state.currentImage) {
    await overlayMaskOnCurrentImage({ save: false });
  }
  await saveStepArtifacts({ includeOverlay: Boolean(state.overlayImage) });
  setStatus("配置・maskを生成しました。");
}

function resetServerKeyInputsToDefaults() {
  for (const input of document.querySelectorAll("[data-server-key]")) {
    input.value = input.defaultValue;
  }
}

function resetTrialStateForNewWorkflow({ clearRuns = false } = {}) {
  state.workflowRunId = createWorkflowRunId();
  state.currentImage = null;
  state.maskImage = null;
  state.overlayImage = null;
  state.foundationOverlayImage = null;
  state.opencvDebugImages = [];
  state.latestImage = null;
  state.generationMode = "initial";
  state.selectedDay = 1;
  state.dayPlan = defaultDayPlan();
  state.layoutData = null;
  state.pathMaskData = null;
  state.placementData = null;
  state.objectHistory = [];
  state.confirmedConditionDays.clear();
  state.latestGeneratedRun = null;
  state.activeStepId = "step1";
  state.activeWorkbench = "steps";
  if (clearRuns) state.runs = [];

  resetServerKeyInputsToDefaults();
  els.currentImageInput.value = "";
  els.maskImageInput.value = "";
  els.renderedPromptEditor.value = "";
  invalidateTranslation();
  els.placeholderLine.innerHTML = "";
  if (state.config?.defaults) {
    els.modelInput.value = state.config.defaults.model;
    els.aspectRatioInput.value = state.config.defaults.aspectRatio;
    els.imageSizeInput.value = state.config.defaults.imageSize;
  }
  if (Array.from(els.sectionSelect.options).some((option) => option.value === INITIAL_SECTION)) {
    els.sectionSelect.value = INITIAL_SECTION;
  }
  els.initialModeButton.classList.add("active");
  els.inpaintModeButton.classList.remove("active");

  syncDayInputsFromRecord();
  updateObjectSelects();
  setPreview(els.currentImagePreview, els.currentImageMeta, null, "画像未選択");
  setPreview(els.maskImagePreview, els.maskImageMeta, null, "mask未選択");
  setPreview(els.overlayImagePreview, els.overlayImageMeta, null, "overlay未生成");
  setPreview(els.layoutCurrentImagePreview, els.layoutCurrentImageMeta, null, "画像未選択");
  setPreview(els.foundationOverlayPreview, els.foundationOverlayMeta, null, "overlay未生成");
  setLatestOutput(null);
  renderOpenCvDebugImages();
  renderLayoutSummary();
  setActiveWorkbench("steps", { refresh: false });
  setActiveStep("step1");
  renderServerValues();
  if (clearRuns) renderHistory();
}

function clearInputs() {
  state.workflowRunId = createWorkflowRunId();
  state.currentImage = null;
  state.maskImage = null;
  state.overlayImage = null;
  state.foundationOverlayImage = null;
  state.opencvDebugImages = [];
  state.layoutData = null;
  state.pathMaskData = null;
  state.placementData = null;
  state.confirmedConditionDays.clear();
  state.latestGeneratedRun = null;
  els.currentImageInput.value = "";
  els.maskImageInput.value = "";
  setPreview(els.currentImagePreview, els.currentImageMeta, null, "画像未選択");
  setPreview(els.maskImagePreview, els.maskImageMeta, null, "mask未選択");
  setPreview(els.overlayImagePreview, els.overlayImageMeta, null, "overlay未生成");
  setPreview(els.layoutCurrentImagePreview, els.layoutCurrentImageMeta, null, "画像未選択");
  setPreview(els.foundationOverlayPreview, els.foundationOverlayMeta, null, "overlay未生成");
  renderOpenCvDebugImages();
  renderLayoutSummary();
  renderServerValues();
  renderWorkflow();
}

async function ensurePromptTranslation() {
  const promptText = els.renderedPromptEditor.value;
  if (!promptText.trim()) return;
  if (els.translatedPromptEditor.dataset.source === promptText) return;
  await translateCurrentPrompt();
}

async function generate() {
  let section = els.sectionSelect.value;
  let sectionChanged = false;
  if (state.activeStepId === "step1" && !isInitialSection(section)) {
    els.sectionSelect.value = INITIAL_SECTION;
    syncModeFromSection();
    section = els.sectionSelect.value;
    sectionChanged = true;
  } else if (state.activeStepId === "step5" && isInitialSection(section)) {
    els.sectionSelect.value = firstInpaintingSection();
    syncModeFromSection();
    section = els.sectionSelect.value;
    sectionChanged = true;
  }
  const isInitial = isInitialSection(section);
  if (!isInitial && (!state.currentImage || !state.maskImage)) {
    setStatus("inpaintingには前回画像とmaskが必要です。", true);
    return;
  }
  if (!isInitial && isGeneratedDayRecord(selectedDayRecord())) {
    setStatus(`Day ${state.selectedDay} のinpaintingは既に完了しています。`, true);
    return;
  }

  for (const button of els.generateButtons) button.disabled = true;
  setStatus("画像生成中");
  try {
    if (sectionChanged || !els.renderedPromptEditor.value.trim()) {
      await renderPrompt({ translate: true });
    } else {
      await ensurePromptTranslation();
    }
    const payload = {
      section,
      variables: getVariables(),
      serverValues: getServerValues(),
      workflowRunId: state.workflowRunId,
      model: els.modelInput.value.trim(),
      aspectRatio: els.aspectRatioInput.value.trim(),
      imageSize: els.imageSizeInput.value.trim(),
      promptText: els.renderedPromptEditor.value,
      promptTranslation: els.translatedPromptEditor.dataset.error ? "" : els.translatedPromptEditor.value,
      promptTranslationProvider: els.translatedPromptEditor.dataset.provider || "",
      inputImagePath: state.currentImage?.path || "",
      inputImageDataUrl: state.currentImage?.path ? "" : state.currentImage?.dataUrl || "",
      maskImagePath: state.maskImage?.path || "",
      maskImageDataUrl: state.maskImage?.path ? "" : state.maskImage?.dataUrl || "",
    };
    const result = await api("/api/generate", {
      method: "POST",
      body: JSON.stringify(payload),
    });
    state.runs = result.runs || [];
    renderHistory();
    setLatestOutput(result.run);
    state.latestGeneratedRun = !isInitial ? result.run : null;
    if (isInitial) {
      const generatedImage = result.run?.images?.[0];
      if (generatedImage) {
        await setCurrentImage({ url: generatedImage.url, path: generatedImage.path, name: generatedImage.name }, { resetLayout: true });
      }
    } else {
      commitGeneratedObjectHistory(result.run);
      const generatedImage = result.run?.images?.[0];
      if (generatedImage) {
        await setCurrentImage({ url: generatedImage.url, path: generatedImage.path, name: generatedImage.name }, { resetLayout: false });
      }
    }
    if (result.run?.promptTranslation) {
      els.translatedPromptEditor.value = result.run.promptTranslation;
      els.translatedPromptEditor.dataset.source = els.renderedPromptEditor.value;
      els.translatedPromptEditor.dataset.error = "";
    }
    renderWorkflow();
    setStatus(`生成完了: ${result.run?.id || ""}`);
  } catch (error) {
    setStatus(error.message, true);
  } finally {
    for (const button of els.generateButtons) button.disabled = false;
  }
}

async function goToNextStep() {
  const activeStepId = state.activeStepId || currentStepInfo().stepId;
  if (activeStepId === "step1") {
    if (!state.currentImage && state.latestImage) {
      await setCurrentImage({ url: state.latestImage.url, path: state.latestImage.path, name: state.latestImage.name });
    }
    if (!state.currentImage) {
      setStatus("初期庭画像を生成するか、庭画像を選択してください。", true);
      return;
    }
    updateMode("inpainting");
    setActiveStep("step2");
    setStatus("OpenCV解析でfoundationTopPolygonを確認してください。");
    return;
  }

  if (activeStepId === "step2") {
    if (!state.layoutData) {
      setStatus("OpenCV解析を実行して、解析結果を確認してください。", true);
      return;
    }
    setActiveStep("step3");
    setStatus("生成条件を設定してください。");
    return;
  }

  if (activeStepId === "step3") {
    applySelectedDay();
    if (!currentRank() || !selectedObject()) {
      setStatus("ランクとObjectを選択してください。", true);
      return;
    }
    setActiveStep("step4");
    setStatus("配置・maskを生成して結果を確認してください。");
    return;
  }

  if (activeStepId === "step4") {
    if (!state.placementData || !state.maskImage) {
      setStatus("配置・maskを生成してください。", true);
      return;
    }
    await renderPrompt({ translate: false });
    if (!state.latestGeneratedRun) setLatestOutput(null);
    setActiveStep("step5");
    setStatus("Promptと入力画像を確認し、生成実行してください。");
    return;
  }

  if (activeStepId === "step5") {
    const done = stepDoneMap();
    if (!done.step5) {
      setStatus("AI inpaintingを実行して生成結果を確認してください。", true);
      return;
    }
    if (Number(state.selectedDay) >= INPAINTING_TARGET) {
      setStatus("7日分の画像生成試行が完了しています。");
      return;
    }
    selectDay(Number(state.selectedDay) + 1, { apply: true });
    setActiveStep("step3");
    setStatus(`Day ${state.selectedDay} のStep 3に戻りました。生成条件を設定してください。`);
  }
}

function goToPreviousStep() {
  const index = STEP_ORDER.indexOf(state.activeStepId || "step1");
  if (index <= 0) return;
  setActiveStep(STEP_ORDER[index - 1]);
}

async function saveCurrentStepToHistoryAndReset() {
  const activeMeta = STEP_META[state.activeStepId] || STEP_META.step1;
  els.refreshRunsButton.disabled = true;
  setStatus(`${activeMeta.label}を履歴に保存中`);
  try {
    if (state.activeStepId === "step5" && els.renderedPromptEditor.value.trim()) {
      await ensurePromptTranslation();
    }
    await saveStepArtifacts({
      includeOverlay: Boolean(state.overlayImage),
      stepId: state.activeStepId,
      stepLabel: activeMeta.label,
      includePrompt: state.activeStepId === "step1" || state.activeStepId === "step5",
    });
    resetTrialStateForNewWorkflow({ clearRuns: true });
    setStatus(`${activeMeta.label}を履歴に保存しました。内部値と履歴をリセットし、Step 1に戻りました。`);
  } catch (error) {
    setStatus(error.message, true);
  } finally {
    els.refreshRunsButton.disabled = false;
  }
}

async function init() {
  const config = await api("/api/config");
  state.config = config;
  state.dayPlan = (config.defaultDayPlan || DEFAULT_DAY_PLAN).map((item) => ({ ...item }));
  fillSelect(
    els.sectionSelect,
    config.sections.map((section) => ({ value: section, label: section })),
  );
  els.modelInput.value = config.defaults.model;
  els.aspectRatioInput.value = config.defaults.aspectRatio;
  els.imageSizeInput.value = config.defaults.imageSize;
  updateMode("initial");
  await refreshRuns();
  syncDayInputsFromRecord();
  setPreview(els.currentImagePreview, els.currentImageMeta, state.currentImage, "画像未選択");
  setPreview(els.maskImagePreview, els.maskImageMeta, state.maskImage, "mask未選択");
  setPreview(els.overlayImagePreview, els.overlayImageMeta, state.overlayImage, "overlay未生成");
  setPreview(els.layoutCurrentImagePreview, els.layoutCurrentImageMeta, state.currentImage, "画像未選択");
  setPreview(els.foundationOverlayPreview, els.foundationOverlayMeta, state.foundationOverlayImage, "overlay未生成");
  renderOpenCvDebugImages();
  renderLayoutSummary();
  const messages = [];
  if (!config.defaults.apiKeyConfigured) messages.push("GEMINI_API_KEY が未設定です");
  if (!config.defaults.translationConfigured) messages.push("翻訳を利用できません");
  setActiveStep("step1");
  setActiveWorkbench("steps");
  setStatus(messages.length ? messages.join(" / ") : "", messages.length > 0);
}

for (const card of els.workflowStepList.querySelectorAll("[data-flow-step]")) {
  card.addEventListener("click", () => setActiveStep(card.dataset.flowStep));
  card.tabIndex = 0;
  card.addEventListener("keydown", (event) => {
    if (event.key === "Enter" || event.key === " ") {
      event.preventDefault();
      setActiveStep(card.dataset.flowStep);
    }
  });
}
els.prevStepButton.addEventListener("click", goToPreviousStep);
els.nextStepButton.addEventListener("click", () => goToNextStep().catch((error) => setStatus(error.message, true)));
for (const button of els.workbenchSwitchButtons) {
  button.addEventListener("click", () => setActiveWorkbench(button.dataset.workbenchTarget));
}
els.initialModeButton.addEventListener("click", () => updateMode("initial"));
els.inpaintModeButton.addEventListener("click", () => updateMode("inpainting"));
if (els.dayInput) {
  els.dayInput.addEventListener("change", () => selectDay(els.dayInput.value, { apply: false }));
}
els.sleepRankInput.addEventListener("change", applySelectedDay);
if (els.applyDayButton) els.applyDayButton.addEventListener("click", applySelectedDay);
if (els.nextDayButton) {
  els.nextDayButton.addEventListener("click", () => selectDay(Math.min(INPAINTING_TARGET, Number(state.selectedDay) + 1), { apply: true }));
}
els.analyzeLayoutButton.addEventListener("click", analyzeLayout);
els.calculatePlacementButton.addEventListener("click", () => calculatePlacementAndMask().catch((error) => setStatus(error.message, true)));
els.sectionSelect.addEventListener("change", () => {
  clearPlacementArtifacts();
  syncModeFromSection();
  renderPrompt({ translate: false }).catch((error) => setStatus(error.message, true));
});
els.objectSelect.addEventListener("change", () => {
  const object = selectedObject();
  if (object) applySizePreset(object.size);
  clearPlacementArtifacts();
  renderPrompt({ translate: false }).catch((error) => setStatus(error.message, true));
  renderServerValues();
  renderWorkflow();
});
els.objectOneSelect.addEventListener("change", () => {
  const object = selectedObject(els.objectOneSelect);
  if (object) applySizePreset(object.size);
  clearPlacementArtifacts();
  renderPrompt({ translate: false }).catch((error) => setStatus(error.message, true));
  renderServerValues();
  renderWorkflow();
});
els.objectTwoSelect.addEventListener("change", () => {
  clearPlacementArtifacts();
  renderPrompt({ translate: false }).catch((error) => setStatus(error.message, true));
  renderServerValues();
  renderWorkflow();
});
for (const input of document.querySelectorAll("[data-server-key]")) {
  input.addEventListener("input", () => {
    renderServerValues();
    renderWorkflow();
  });
}
els.currentImageInput.addEventListener("change", async () => {
  const file = els.currentImageInput.files?.[0];
  if (!file) return;
  const dataUrl = await fileToDataUrl(file);
  await setCurrentImage({ dataUrl, name: file.name });
});
els.maskImageInput.addEventListener("change", async () => {
  const file = els.maskImageInput.files?.[0];
  if (!file) return;
  const dataUrl = await fileToDataUrl(file);
  await setMaskImage({ dataUrl, name: file.name });
});
els.createMaskButton.addEventListener("click", () => createMaskFromControls().catch((error) => setStatus(error.message, true)));
els.overlayMaskButton.addEventListener("click", () => overlayMaskOnCurrentImage().catch((error) => setStatus(error.message, true)));
els.clearInputsButton.addEventListener("click", clearInputs);
els.useLatestButton.addEventListener("click", () => {
  if (!state.latestImage) return;
  updateMode("inpainting");
  setCurrentImage({ url: state.latestImage.url, path: state.latestImage.path, name: state.latestImage.name }, { resetLayout: false }).catch((error) =>
    setStatus(error.message, true),
  );
});
els.renderPromptButton.addEventListener("click", () => renderPrompt({ translate: true }).catch((error) => setStatus(error.message, true)));
els.renderedPromptEditor.addEventListener("input", invalidateTranslation);
els.copyValuesButton.addEventListener("click", async () => {
  await navigator.clipboard.writeText(JSON.stringify(getServerValues(), null, 2));
  setStatus("内部値JSONをコピーしました。");
});
els.refreshRunsButton.addEventListener("click", () => saveCurrentStepToHistoryAndReset());
for (const button of els.generateButtons) {
  button.addEventListener("click", () => {
    if (button.dataset.generateAction === "initial") setActiveStep("step1");
    if (button.dataset.generateAction === "inpainting") setActiveStep("step5");
    generate().catch((error) => setStatus(error.message, true));
  });
}

init().catch((error) => setStatus(error.message, true));
