// host/index.jsx
// Цей код виконується безпосередньо в середовищі After Effects (не в браузері).

function convertTimeline() {
    try {
        var comp = app.project.activeItem;
        
        // Перевіряємо, чи користувач обрав композицію
        if (!comp || !(comp instanceof CompItem)) {
            alert("Galika Convertor: Будь ласка, виділіть композицію у вікні Project або Timeline.");
            return "error";
        }
        
        var compData = {
            name: comp.name,
            width: comp.width,
            height: comp.height,
            duration: comp.duration,
            fps: comp.frameRate,
            layers: []
        };
        
        // Перебір всіх шарів
        for (var i = 1; i <= comp.numLayers; i++) {
            var layer = comp.layer(i);
            var layerData = {
                name: layer.name,
                index: layer.index,
                type: layer.hasVideo ? "visual" : "other"
            };
            
            // Якщо це текстовий шар
            if (layer instanceof TextLayer) {
                layerData.type = "text";
                layerData.content = layer.property("Source Text").value.text;
            }
            // Якщо це зображення (AVLayer)
            else if (layer instanceof AVLayer && layer.source instanceof FootageItem && layer.source.mainSource.file) {
                layerData.type = "image";
                layerData.filePath = layer.source.mainSource.file.fsName; // Шлях до картинки на диску
            }

            // Читаємо базові координати (Position, Scale, Rotation, Opacity)
            var pos = layer.transform.position.value;
            var scale = layer.transform.scale.value;
            
            layerData.transform = {
                position: [pos[0], pos[1]],
                scale: [scale[0], scale[1]],
                rotation: layer.transform.rotation.value,
                opacity: layer.transform.opacity.value
            };
            
            compData.layers.push(layerData);
        }
        
        // Перетворюємо об'єкт в JSON рядок, щоб повернути в CEP панель
        // (Оскільки ExtendScript не має вбудованого JSON.stringify, ми використовуємо базовий формат або поліфіл.
        // Для MVP повернемо простий рядок або використаємо eval)
        
        return serializeJSON(compData);
        
    } catch (err) {
        alert("Galika Error: " + err.message);
        return "error";
    }
}

// Простий JSON поліфіл для ExtendScript (ES3)
function serializeJSON(obj) {
    if (typeof obj === 'string') return '"' + obj.replace(/"/g, '\\"') + '"';
    if (typeof obj === 'number' || typeof obj === 'boolean') return String(obj);
    if (obj instanceof Array) {
        var res = [];
        for (var i=0; i<obj.length; i++) res.push(serializeJSON(obj[i]));
        return '[' + res.join(',') + ']';
    }
    if (typeof obj === 'object' && obj !== null) {
        var res = [];
        for (var key in obj) {
            res.push('"' + key + '":' + serializeJSON(obj[key]));
        }
        return '{' + res.join(',') + '}';
    }
    return 'null';
}