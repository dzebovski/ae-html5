# After Effects Plugin Development: Ultimate Technical Reference

This reference contains concentrated technical knowledge for developing CEP plugins, extracted from architectural research and practical experience.

---

## 1. Architectural Layers (CEP Architecture)
A plugin (Extension) consists of two isolated environments interacting with each other:

1.  **CEP Panel (Frontend):**
    *   **Environment:** Chromium (CEF). HTML5/CSS3/Modern JS.
    *   **Capabilities:** UI building (React, Vue, Svelte), network requests, file system access via built-in Node.js.
    *   **Node.js in CEP:** Enabled via `<Parameter>--enable-nodejs</Parameter>` in `manifest.xml`. Allows using `fs`, `path`, `zlib`, and NPM packages (`axios`, `archiver`).

2.  **ExtendScript / JSX (Backend):**
    *   **Environment:** Legacy ECMAScript 3 (ES3) engine.
    *   **Capabilities:** Direct access to the After Effects Object Model (projects, compositions, layers, properties).
    *   **Limitations:** No `let`, `const`, `Promise`, arrow functions, or modern array methods like `map/filter`.

---

## 2. Communication Bridge
Communication between the Panel and AE is handled via `CSInterface.evalScript()`.

*   **Data Transfer:** Strings only. Objects must be serialized to JSON.
*   **Large Data Issue:** Passing multi-megabyte JSON strings through `evalScript` is unstable and can cause hangs.
*   **Best Practice (Temp File Pattern):**
    1.  ExtendScript collects data and writes it to a `.json` file in the OS temporary directory (`Folder.temp`).
    2.  Returns only the file path to the panel.
    3.  The panel reads the file via Node.js `fs.readFileSync()`.

---

## 3. ExtendScript (JSX): Best Practices
*   **Isolation:** Always wrap code in an IIFE and use your own Namespaces to avoid conflicts with other plugins:
    ```javascript
    var MyPlugin = MyPlugin || {};
    (function() { MyPlugin.doSomething = function() { ... }; })();
    ```
*   **Match Names:** Never use localized UI names (e.g., "Position"). Use universal **Match Names** (e.g., `"ADBE Position"`) to ensure the plugin works across all language versions of AE.
*   **Indexing:** Collections in AE (layers, keys) are **1-based**, not 0-based.
*   **Undo Groups:** Group changes so the user can revert them with a single "Undo" command:
    ```javascript
    app.beginUndoGroup("My Action");
    // logic
    app.endUndoGroup();
    ```

---

## 4. Data Extraction
### Project Navigation:
*   `app.project.activeItem` — current composition (check `instanceof CompItem`).
*   `comp.layer(i)` — access layer by index.
*   `layer.property("ADBE Transform Group")` — access transformations.

### Animation and Keys:
*   `prop.numKeys > 0` — check if a property is animated.
*   `prop.keyTime(k)` / `prop.keyValue(k)` — keyframe time and value.
*   **Easing:** AE uses `KeyframeEase` with `speed` and `influence` (0.1–100.0).
*   **Normalization:** For web output, coordinates are typically normalized to a `[0, 1]` range relative to comp width/height, and time is converted to seconds.

---

## 5. Specialized Operations
### Text -> Shapes Conversion:
No direct scripting API exists. Use the system menu command:
```javascript
app.executeCommand(app.findMenuCommandId('Create Shapes from Text'));
```
*Note:* This creates a new Shape layer and hides the original Text layer.

### Asset Collection:
*   `FootageItem.file` provides access to the file object.
*   Use Node.js (`fs`) in the panel layer to copy assets to a temporary folder for archiving/uploading.

---

## 6. Distribution & Tooling
*   **Format:** `.zxp` (signed ZIP archive).
*   **Signing:** Plugins must be signed with a certificate. A self-signed certificate is sufficient for internal/testing use.
*   **UXP:** The modern standard for Adobe, but for After Effects (as of 2025/26), CEP remains the primary and most stable choice for panel-based plugins.

---

## 7. Useful Resources

### Documentation
*   [Official After Effects Scripting Guide](https://ae-scripting.docsforadobe.dev/) — Comprehensive API reference.
*   [Adobe CEP Resources (GitHub)](https://github.com/Adobe-CEP/CEP-Resources) — Samples and documentation for CEP.
*   [Adobe Developer Console](https://developer.adobe.com/console/) — Management of plugins and API keys.

### Frameworks & Boilerplates
*   [Bolt-CEP](https://github.com/hyperbrew/bolt-cep) — Modern boilerplate for Vite, React, and TypeScript.
*   [CEP-React-Webpack-Boilerplate](https://github.com/tjx666/cep-react-webpack-boilerplate) — Popular React-based starter.

### Tools
*   [ExtendScript Debugger for VS Code](https://marketplace.visualstudio.com/items?itemName=Adobe.extendscript-debug) — Essential tool for debugging JSX code.
*   [ZXPSignCmd](https://github.com/Adobe-CEP/CEP-Resources/tree/master/ZXPSignCmd) — Utility for signing and packaging ZXP files.
*   [Types-for-Adobe](https://github.com/pravdomil/Types-for-Adobe) — TypeScript definitions for AE and other Adobe apps.

### Blogs & Learning
*   [Hyper Brew](https://hyperbrew.co/blog/) — Excellent technical articles on modern Adobe development.
*   [AEScripts.com Knowledge Base](https://aescripts.com/learn/) — Community-driven tips and scripts.
