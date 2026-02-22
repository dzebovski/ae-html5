<img src="https://r2cdn.perplexity.ai/pplx-full-logo-primary-dark%402x.png" style="height:64px;margin-right:32px"/>

## AE CEP Plugin Coding Agent Manual (Draft)

> This document is a **reference spec**, not a task list. It describes architecture, modules, and options that a coding agent must understand when implementing an AE CEP plugin based on the attached report.[^1]

***

## 1. Purpose \& Scope

- Target: Adobe After Effects CEP plugin that:
    - Extracts animation data (timeline, transforms, shapes, assets) from `.aep` via ExtendScript.[^1]
    - Sends a minimized JSON contract to a Python backend that generates ultra-light HTML5/GSAP banners (<150KB, no Lottie).[^1]
- This manual:
    - Defines architecture, module boundaries, and data contracts.
    - Describes **multiple design options** where appropriate (marked as “Variant A/B/...”), without enforcing a single implementation choice.
    - Does not prescribe concrete tasks or project structure; it is a **knowledge reference and design case**.

***

## 2. Tech Stack \& Boilerplate Options

### 2.1 Core stack

- Host: After Effects (AE 2024/2025+).
- Panel runtime: CEP 8.x (HTML/Chromium).[^1]
- Scripting: ExtendScript (JSX, ES3) with AE scripting API.[^1]
- Panel UI: **TypeScript + React** (current project uses TS; JSX also assumed).[^1]
- Node: CEP-integrated Node.js runtime:
    - `fs`, `path`, `zlib` available.
    - NPM packages like `archiver`, `axios`, `form-data` allowed.[^1]


### 2.2 CEP boilerplate options (variants)

These are **variants** a project can choose from; the manual must describe them, not pick one.

- **Variant A — bolt-cep (Vite-based, multi-framework)**[^1]
    - Repo: `hyperbrew/bolt-cep`.
    - Features:
        - Vite bundler (Svelte/React/Vue).
        - Strong TypeScript support, “Types-for-Adobe” type definitions.
        - Type-safe bridge between UI and JSX (`evalTS`-like pattern).
        - Manifest config + packaging to ZXP/ZIP.
    - Pros:
        - Fast dev server, modern tooling.
        - Multi-framework flexibility.
    - Cons:
        - More moving parts; may be overkill for minimal projects.
- **Variant B — cep-react-webpack-boilerplate (Webpack + React/TS)**[^1]
    - Repo: `tjx666/cep-react-webpack-boilerplate`.
    - Features:
        - React + TypeScript, Webpack bundling.
        - Type definitions for CSInterface/JSX.
        - Built-in messaging/logging between UI and JSX.
    - Pros:
        - React-focused, mature.
        - Good fit when Webpack is already standard.
    - Cons:
        - Slower builds than Vite.
- **Variant C — direct CEP + custom tooling**
    - Use Adobe’s `CEP-Resources` and write your own webpack/vite setup.[^1]
    - Pros:
        - Full control.
    - Cons:
        - More boilerplate to maintain.

The manual should assume **React + TypeScript** as the primary UI language, but acknowledge that any of these variants are technically compatible with the architecture.

***

## 3. High-Level Architecture

### 3.1 Logical layers

1. **ExtendScript Extraction Engine (JSX)**[^1]
    - Runs inside AE.
    - Traverses project/comp/layers/properties.
    - Builds an internal JS object → JSON.
    - Writes JSON to temp file and returns file path (file-based bridge).[^1]
2. **CEP Panel Layer (React/TS)**[^1]
    - Provides user UI.
    - Uses `CSInterface.evalScript()` to call JSX functions and receive temp file paths.[^1]
    - Reads JSON temp file via Node `fs`.
    - Displays status/progress, preview of export summary (optional).
3. **Node Layer (within CEP)**[^1]
    - Bundles JSON + assets into `.zip` via `archiver`.
    - Sends multipart/form-data POST via `axios` to a Python backend.[^1]
    - Handles local temp directories.
4. **Backend (Python, out-of-scope here)**
    - Accepts uploaded zip.
    - Generates optimized HTML/GSAP payload.
    - Responds with URL/zip or structured result.

### 3.2 Data flow

```text
AE (UI & project)
    |
    | ExtendScript (JSX)
    v
Extraction Engine  ---> writes JSON ---> Temp file (.json)
    ^                                       |
    | evalScript(path)                      v
CEP Panel (React/TS + Node)  --fs--> read JSON
    |                                       |
    v                                       v
Node bundler ---- archiver ----> zip(JSON + assets)
    |
    v
HTTP POST (axios, multipart/form-data) ---> Python backend
```


***

## 4. ExtendScript Extraction Engine

### 4.1 Project and comp traversal

- Entry points:[^1]
    - `app.project` → main project.
    - `app.project.activeItem` → current UI item, often `CompItem`.
    - `app.project.item(i)` (1-based index) → `Item` (could be `CompItem`, `FootageItem`, etc.).

Key pattern:

```jsx
function getAllComps() {
    var proj = app.project;
    var comps = [];
    for (var i = 1; i <= proj.numItems; i++) {
        var item = proj.item(i);
        if (item instanceof CompItem) {
            comps.push(item);
        }
    }
    return comps;
}

function iterateCompLayers(comp) {
    for (var i = 1; i <= comp.numLayers; i++) {
        var layer = comp.layer(i);
        // classify layer, extract transforms, etc.
    }
}
```


### 4.2 Layer classification

- `AVLayer`: layer with `source` (footage/precomp).[^1]
- Classification example:

```jsx
function classifyLayer(layer) {
    if (layer instanceof AVLayer) {
        var src = layer.source;
        if (src instanceof CompItem) {
            return { type: "precomp", name: src.name, item: src };
        } else if (src instanceof FootageItem) {
            return { type: "footage", name: src.name, item: src };
        } else {
            return { type: "av-other", name: src.name, item: src };
        }
    }
    if (layer instanceof TextLayer) return { type: "text" };
    if (layer instanceof ShapeLayer) return { type: "shape" };
    return { type: "other" }; // Camera, Light, etc.
}
```


### 4.3 Property traversal

- Property groups: `PropertyGroup` with `.numProperties`, `.property(i)`.[^1]
- Animated properties:
    - `.numKeys > 0` or `.isTimeVarying`.[^1]

Generic walker:

```jsx
function walkProperties(propGroup, path, out) {
    if (!propGroup || !propGroup.numProperties) return;
    for (var i = 1; i <= propGroup.numProperties; i++) {
        var p = propGroup.property(i);
        var newPath = path.concat([p.matchName]); // stable identifier

        if (p.propertyType === PropertyType.PROPERTY) {
            if (p.numKeys > 0 || p.isTimeVarying) {
                out.push({
                    path: newPath,
                    matchName: p.matchName,
                    isSpatial: p.isSpatial,
                    is3D: p.value instanceof Array && p.value.length === 3,
                    numKeys: p.numKeys
                });
            }
        } else {
            walkProperties(p, newPath, out);
        }
    }
}
```


### 4.4 Transform and timing extraction

- Needed per layer:[^1]
    - `inPoint`, `outPoint`, `startTime`.
    - `threeDLayer`.
    - Transform group: `layer.property("ADBE Transform Group")`.

Core transforms:

```jsx
function extractLayerTransform(layer) {
    var t = layer.property("ADBE Transform Group");

    function extractProp(p) {
        if (!p) return null;
        var res = {
            matchName: p.matchName,
            isTimeVarying: p.isTimeVarying,
            numKeys: p.numKeys,
            value: (!p.isTimeVarying) ? p.value : null
        };
        if (p.numKeys > 0) {
            res.keys = [];
            for (var k = 1; k <= p.numKeys; k++) {
                res.keys.push({
                    index: k,
                    time: p.keyTime(k),
                    value: p.keyValue(k),
                    inInterp: p.keyInInterpolationType(k),
                    outInterp: p.keyOutInterpolationType(k)
                });
            }
        }
        return res;
    }

    return {
        position:    extractProp(t.property("ADBE Position")),
        scale:       extractProp(t.property("ADBE Scale")),
        rotationZ:   extractProp(t.property("ADBE Rotate Z")),
        rotationX:   extractProp(t.property("ADBE Rotate X")),
        rotationY:   extractProp(t.property("ADBE Rotate Y")),
        opacity:     extractProp(t.property("ADBE Opacity")),
        anchorPoint: extractProp(t.property("ADBE Anchor Point")),
        inPoint:  layer.inPoint,
        outPoint: layer.outPoint,
        startTime: layer.startTime
    };
}
```


***

## 5. Temporal \& Spatial Easing

### 5.1 Temporal easing (KeyframeEase)

- `KeyframeEase` has:
    - `speed`: rate of change at keyframe.
    - `influence`: 0.1–100.0 (% handle length).[^1]
- Per keyframe:
    - `keyInTemporalEase(k)` / `keyOutTemporalEase(k)` return arrays (per dimension).[^1]

Example extraction:

```jsx
function extractTemporalEase(prop, k) {
    var inArr = prop.keyInTemporalEase(k);
    var outArr = prop.keyOutTemporalEase(k);
    var inEase = [];
    var outEase = [];

    for (var i = 0; i < inArr.length; i++) {
        inEase.push({ speed: inArr[i].speed, influence: inArr[i].influence });
        outEase.push({ speed: outArr[i].speed, influence: outArr[i].influence });
    }
    return { inEase: inEase, outEase: outEase };
}
```


### 5.2 Spatial tangents

- For spatial properties (e.g. Position), per keyframe:
    - `keyInSpatialTangent(k)` / `keyOutSpatialTangent(k)` → arrays of tangents.[^1]

Example:

```jsx
function extractSpatialTangents(prop, k) {
    if (!prop.isSpatial) return null;
    return {
        inTangent: prop.keyInSpatialTangent(k),
        outTangent: prop.keyOutSpatialTangent(k)
    };
}
```


### 5.3 Full keyframe payload

Combined:

```jsx
function extractAnimatedProperty(prop) {
    if (!prop || prop.numKeys === 0) return null;

    var keys = [];
    for (var k = 1; k <= prop.numKeys; k++) {
        var ease = extractTemporalEase(prop, k);
        var spatial = extractSpatialTangents(prop, k);

        keys.push({
            index: k,
            time: prop.keyTime(k),
            value: prop.keyValue(k),
            inInterp: prop.keyInInterpolationType(k),
            outInterp: prop.keyOutInterpolationType(k),
            temporalIn: ease.inEase,
            temporalOut: ease.outEase,
            spatialIn: spatial ? spatial.inTangent : null,
            spatialOut: spatial ? spatial.outTangent : null
        });
    }

    return {
        matchName: prop.matchName,
        isSpatial: prop.isSpatial,
        is3D: prop.value instanceof Array && prop.value.length === 3,
        numKeys: prop.numKeys,
        keys: keys
    };
}
```


***

## 6. Text-to-Shape Handling

### 6.1 Conversion mechanism

- Use AE menu command: “Create Shapes from Text”.
- Scripting call: `app.executeCommand(app.findMenuCommandId("Create Shapes from Text"))`.[^1]

Batch example:

```jsx
function convertAllTextToShapes() {
    var proj = app.project;
    var cmdId = app.findMenuCommandId("Create Shapes from Text");
    if (!cmdId) return;

    app.beginUndoGroup("Convert Text to Shapes");

    for (var i = 1; i <= proj.numItems; i++) {
        var item = proj.item(i);
        if (!(item instanceof CompItem)) continue;

        for (var j = 1; j <= item.numLayers; j++) {
            var layer = item.layer(j);
            if (layer instanceof TextLayer && layer.enabled && !layer.locked) {
                for (var k = 1; k <= item.numLayers; k++) {
                    item.layer(k).selected = false;
                }
                layer.selected = true;
                app.executeCommand(cmdId);
            }
        }
    }

    app.endUndoGroup();
}
```


### 6.2 Behavior \& stability

- Behavior:[^1]
    - Creates new `ShapeLayer` visually matching original `TextLayer`.
    - Original text layer remains but is hidden.
    - Transforms (position/scale/rotation/time range) are visually preserved.
    - Text animators may be baked into path keyframes and/or group transforms; mapping is partially undocumented (some behavior UNKNOWN).[^1]
- Stability:
    - Community code and scripts rely on `findMenuCommandId("Create Shapes from Text")` in CC 2024, indicating stable behavior.[^1]
    - Numeric IDs are not guaranteed stable; `findMenuCommandId` is recommended.


### 6.3 Transform preservation snapshot

To guard against internal changes:

```jsx
function snapshotLayerTransform(layer) {
    var t = layer.transform;
    return {
        position: t.position.value,
        scale: t.scale.value,
        rotation: t.rotation.value,
        opacity: t.opacity.value,
        anchorPoint: t.anchorPoint.value
    };
}

function applyTransformSnapshot(layer, snap) {
    var t = layer.transform;
    t.position.setValue(snap.position);
    t.scale.setValue(snap.scale);
    t.rotation.setValue(snap.rotation);
    t.opacity.setValue(snap.opacity);
    t.anchorPoint.setValue(snap.anchorPoint);
}
```

Around conversion:

```jsx
var snap = snapshotLayerTransform(textLayer);
textLayer.selected = true;
app.executeCommand(cmdId);
var shapeLayer = textLayer.containingComp.selectedLayers[^0];
applyTransformSnapshot(shapeLayer, snap);
```


### 6.4 Shape path extraction

After conversion:

```jsx
function extractShapePaths(shapeLayer) {
    var contents = shapeLayer.property("ADBE Root Vectors Group");
    var shapes = [];

    for (var i = 1; i <= contents.numProperties; i++) {
        var group = contents.property(i); // ADBE Vector Group
        var groupName = group.name;
        var pathProps = [];

        for (var j = 1; j <= group.numProperties; j++) {
            var p = group.property(j);
            if (p.matchName === "ADBE Vector Shape") {
                var path = p.value; // Shape object
                pathProps.push({
                    name: p.name,
                    vertices: path.vertices,
                    inTangents: path.inTangents,
                    outTangents: path.outTangents,
                    closed: path.closed
                });
            }
        }

        if (pathProps.length > 0) {
            shapes.push({ groupName: groupName, paths: pathProps });
        }
    }

    return shapes;
}
```


### 6.5 Variants (strategy options)

- **Variant A — Always convert Text → Shape before export**
    - Pros: uniform vector pipeline, no text animators.
    - Cons: loses semantic text info; expensive on huge projects.
- **Variant B — Convert only marked text layers**
    - E.g. layers with specific label or comment.
    - Pros: selective, more controllable.
- **Variant C — No auto-conversion, only read TextLayer transforms**
    - Pros: minimal side effects.
    - Cons: harder mapping of text animators to web.

The manual must describe these variants and trade-offs; project can choose one or allow user configuration via UI.

***

## 7. Asset Collection

### 7.1 Footage detection and file paths

- `FootageItem.file` → `File` object or `null`.[^1]
- Copy to temp:

```jsx
function copyFootageToTemp(footageItem) {
    var f = footageItem.file;
    if (!f || !f.exists) return null;

    var tempFolder = Folder.temp;
    if (!tempFolder.exists) tempFolder.create();

    var dest = File(tempFolder.fsName + "/" + f.name);
    f.copy(dest.fsName);

    return dest;
}
```


### 7.2 Strategy variants

- **Variant A — Include all referenced assets**
    - For each exported comp, collect all `FootageItem`s referenced by its layers.
    - Pros: self-contained zip.
    - Cons: possible size blow-up for banners.
- **Variant B — Include only whitelisted asset types**
    - E.g. only PNG/JPG, exclude video footage.
    - Pros: safer for 150KB budget.
- **Variant C — No assets in v1**
    - Only JSON; backend uses static assets repo.
    - Pros: simplest; but less flexible.

Manual should document all variants.

***

## 8. CEP Bridge Layer

### 8.1 `evalScript` behavior

- `CSInterface.evalScript(script, callback)`:
    - First arg: string of JSX code.
    - Callback receives a **string** result of last expression.[^1]
- No native object passing; use JSON.[^1]

Panel side pattern:

```ts
const csInterface = new CSInterface();

function callHostFunction(funcName: string, argObj: any, cb: (res: string) => void) {
    const json = JSON.stringify(argObj);
    const safeJson = json.replace(/\\/g, "\\\\").replace(/\"/g, "\\\"");
    const script = `${funcName}("${safeJson}")`;

    csInterface.evalScript(script, (resultStr: string) => {
        cb(resultStr);
    });
}
```

JSX side (with `json2.js`):

```jsx
#include "json2.js"

function someHostFunction(jsonStr) {
    var params = JSON.parse(jsonStr);
    // ...
    var result = { ok: true };
    return JSON.stringify(result);
}
```


### 8.2 Large payload constraints

- Large strings (tens/hundreds of KB) in `evalScript` can be unreliable; exact limits UNKNOWN.[^1]
- Encoding issues: quotes, backslashes, non-ASCII, newlines.[^1]


### 8.3 Safer strategy: file-based JSON

- Recommended in report:[^1]
    - JSX writes JSON to temp file.
    - Returns only `fsName` as string.
    - Panel reads file via Node `fs`.

JSX:

```jsx
#include "json2.js"

function exportCompToTempFile(jsonStr) {
    var params = JSON.parse(jsonStr);
    var comp = app.project.item(params.compIndex);

    var data = buildCompExportData(comp); // main extraction function
    var outJson = JSON.stringify(data);

    var tempFolder = Folder.temp;
    if (!tempFolder.exists) tempFolder.create();

    var fileName = "ae_export_" + (new Date().valueOf()) + ".json";
    var file = File(tempFolder.fsName + "/" + fileName);
    file.encoding = "UTF-8";
    file.open("w");
    file.write(outJson);
    file.close();

    return file.fsName;
}
```

Panel/Node:

```ts
import * as fs from "fs";

csInterface.evalScript('exportCompToTempFile("{\\"compIndex\\":1}")', (path: string) => {
    const jsonStr = fs.readFileSync(path, "utf8");
    const data = JSON.parse(jsonStr);
    // ...
});
```


### 8.4 UXP vs CEP (context)

- CEP:
    - HTML/Chromium + optional Node.
    - Primary mechanism for AE panels as of CC 2024.[^1]
- UXP:
    - Modern runtime, no HTML; panel parity for AE still evolving; exact coverage UNKNOWN.[^1]
- Recommendation in report:
    - Keep extraction logic and data contract **host-agnostic**.
    - Treat CEP panel as a replaceable shell (for future UXP migration).[^1]

***

## 9. Node Layer: Zipping \& Upload

### 9.1 Node capabilities in CEP

- Node in CEP can use:[^1]
    - `fs`, `path`, `zlib`.
    - `archiver` for .zip.
    - `axios` for HTTP.
    - `form-data` for multipart uploads.

Exact Node version depends on CEP version (often Node 7.x era); check `process.version`.[^1]

### 9.2 Zipping JSON + assets

Using `archiver`:

```ts
import * as fs from "fs";
import * as path from "path";
import archiver = require("archiver");

export function bundleExport(jsonPath: string, assetPaths: string[], outZipPath: string): Promise<string> {
    return new Promise((resolve, reject) => {
        const output = fs.createWriteStream(outZipPath);
        const archive = archiver("zip", { zlib: { level: 9 } });

        output.on("close", () => resolve(outZipPath));
        archive.on("error", (err: any) => reject(err));

        archive.pipe(output);

        archive.file(jsonPath, { name: "data/export.json" });
        assetPaths.forEach((p) => {
            const base = path.basename(p);
            archive.file(p, { name: "assets/" + base });
        });

        archive.finalize();
    });
}
```


### 9.3 HTTP multipart upload via Axios

```ts
import axios from "axios";
import * as fs from "fs";
const FormData = require("form-data");

export async function uploadBundle(
    zipPath: string,
    meta: any,
    endpointUrl: string,
    apiKey?: string
): Promise<any> {
    const form = new FormData();
    form.append("bundle", fs.createReadStream(zipPath));
    form.append("meta", JSON.stringify(meta));

    const headers = form.getHeaders();
    if (apiKey) headers["Authorization"] = "Bearer " + apiKey;

    const res = await axios.post(endpointUrl, form, {
        headers,
        maxContentLength: 50 * 1024 * 1024,
        maxBodyLength: 50 * 1024 * 1024
    });

    return res.data;
}
```


### 9.4 End-to-end in CEP (concept)

```ts
async function exportActiveCompAndUpload() {
    csInterface.evalScript('exportActiveCompJson()', async (jsonPath: string) => {
        try {
            const assetPaths = await discoverAssetsFromJson(jsonPath);
            const zipPath = path.join(osTmpDir(), "ae_banner_" + Date.now() + ".zip");

            await bundleExport(jsonPath, assetPaths, zipPath);
            const response = await uploadBundle(zipPath, { aeVersion: "2025.0" }, BACKEND_URL, API_KEY);

            console.log("Uploaded:", response);
        } catch (e) {
            console.error("Export/upload failed", e);
        }
    });
}
```


***

## 10. JSON Data Contract (Version 1, Extensible)

### 10.1 Philosophy

- **Versioned contract**, starting with `version: 1`.[^1]
- Manual allows **extensions**:
    - New optional fields, nested objects.
    - Version bump when breaking changes are introduced.
- Contract described by:
    - Example JSON snippets (as in report).
    - Textual description of fields.


### 10.2 Example structure

Top-level:

```json
{
  "version": 1,
  "aeProject": {
    "name": "campaign_v12",
    "frameRate": 25,
    "pixelAspect": 1
  },
  "composition": {
    "id": "comp_1",
    "name": "Main Banner",
    "width": 300,
    "height": 250,
    "duration": 6.0,
    "frameRate": 25,
    "bgColor": [0, 0, 0, 0],
    "timeUnit": "seconds"
  },
  "layers": [ /* see below */ ],
  "assets": [ /* see below */ ]
}
```

Layer example:

```json
{
  "id": "layer_1",
  "name": "Logo",
  "type": "shape",
  "sourceRef": "asset_3",
  "index": 1,
  "inPoint": 0.0,
  "outPoint": 6.0,
  "startTime": 0.0,
  "threeD": false,
  "transform": { /* position/scale/rotation/opacity/anchor */ },
  "shapes": [ /* groups and paths */ ]
}
```

Asset example:

```json
{
  "id": "asset_3",
  "type": "image",
  "name": "logo.png",
  "path": "/tmp/ae_export/logo.png",
  "width": 600,
  "height": 500,
  "pixelRatio": 2.0
}
```


### 10.3 Coordinate normalization

- Time:
    - Use seconds relative to comp (e.g. `t = keyTime`).[^1]
- Space:
    - Normalize coordinates to `[0..1]` relative to comp width/height:
        - `xNorm = xPx / compWidth`, `yNorm = yPx / compHeight`.[^1]
    - Anchor point:
        - Prefer normalization by layer bounds if known; fallback: comp dimensions.[^1]

This enables resolution-independent reuse and easier scaling for multiple banner sizes.[^1]

### 10.4 Pixel density

- Include:
    - `width` / `height` in pixels for assets.
    - `pixelRatio` (e.g. 2.0 for retina) if known or inferred.[^1]
- Backend is responsible for downscaling/compressing to meet size limits.[^1]


### 10.5 Easing conversion philosophy

- Direct formula from AE `speed`/`influence` to CSS cubic-bezier is **not documented** (UNKNOWN).[^1]
- Recommended approach:[^1]
    - Export raw AE easing data (`influence`, optionally `speed`).
    - Backend approximates cubic-bezier per segment:
        - `cp1x ≈ outInfluence(k)/100`
        - `cp2x ≈ 1 - inInfluence(k+1)/100`
        - `cp1y`, `cp2y` via heuristics or lookup tables.

Example segment representation:

```json
"segments": [
  {
    "fromKey": 0,
    "toKey": 1,
    "ease": {
      "type": "cubic-bezier",
      "cp": [0.25, 0.1, 0.25, 1.0]
    }
  }
]
```


### 10.6 Timeline normalization

- Additional derived fields:[^1]
    - `tNorm = (t - inPoint) / (outPoint - inPoint)` per layer.
    - `tCompNorm = t / compDuration` at comp level.
- Allows backend to:
    - Map segments to GSAP durations.
    - Globally scale all animation into ad spec duration (e.g. 15s total).[^1]

***

## 11. Performance \& Limits

### 11.1 ExtendScript constraints

- Single-threaded, UI-blocking execution.[^1]
- No documented hard keyframe limit; complexity scales with:
    - number of properties touched,
    - presence of expensive calls (`valueAtTime`, `sampleImage`).[^1]
- Large in-memory JSON strings can affect performance.[^1]


### 11.2 Recommended strategies

- Scope control:[^1]
    - Export:
        - Active comp,
        - selected comps,
        - or comps tagged by naming convention/label color.
- Property whitelist:[^1]
    - Only Position, Scale, Rotation, Opacity, Anchor, shapes (paths) and masks when needed.
- Avoid per-frame sampling:
    - Use keyframes + ease/tangents, not frame-by-frame `valueAtTime`.[^1]
- File-based JSON:
    - Avoid returning huge strings via `evalScript`.[^1]

Load and perf limits remain empirical (thresholds UNKNOWN); rely on testing with complex projects.[^1]

***

## 12. CEP vs UXP Risk Context

| Aspect | CEP (HTML/Node) | UXP in AE (2024/25) |
| :-- | :-- | :-- |
| UI stack | CEF + HTML/CSS/JS | Modern JS runtime, no DOM/HTML |
| Node | Optional Node runtime (fs, HTTP, etc.). [^1] | No Node; host-specific APIs |
| Status in AE | Primary panel mechanism (bolt-cep supports it). [^1] | Scripting focus, panel parity evolving (UNKNOWN). [^1] |
| Future | Legacy/maintenance for some apps. [^1] | Strategic direction in Adobe ecosystem. [^1] |

Guideline: treat CEP as current implementation target; design extraction + contract so only panel shell needs replacement in future UXP migration.[^1]

***

## 13. Summary for Coding Agent Usage

- This manual describes:
    - Architecture layers and data flow.
    - ExtendScript APIs and extraction patterns.
    - JSON contract v1 (extensible) and normalization conventions.
    - CEP/Node capabilities for zipping and HTTP uploads.
    - Options/variants (boilerplates, asset strategies, text-to-shape strategies).

Coding agents should use this as **reference knowledge** when generating implementations or discussing plugin design, not as a fixed to-do list.

<div align="center">⁂</div>

[^1]: AE-Plugin-Technical-Research-Report.pdf

