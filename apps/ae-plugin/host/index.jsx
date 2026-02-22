// host/index.jsx
// Цей код виконується безпосередньо в середовищі After Effects (не в браузері).
// Записує JSON у тимчасовий файл і повертає шлях (temp-file pattern для великих даних).

function extractProperty(prop) {
    var isAnimated = prop.numKeys > 0;
    var baseValue = prop.value;
    
    // Якщо значення - це масив (наприклад, position або scale), робимо плоску копію до 2 елементів (x, y)
    if (baseValue instanceof Array) {
        baseValue = [baseValue[0], baseValue[1]];
    }

    var result = {
        animated: isAnimated,
        value: baseValue,
        keyframes: []
    };

    if (isAnimated) {
        for (var k = 1; k <= prop.numKeys; k++) {
            var time = prop.keyTime(k);
            var val = prop.keyValue(k);
            
            if (val instanceof Array) {
                val = [val[0], val[1]]; // Лишаємо тільки x,y для 2D або x,y з 3D (для спрощення)
            }

            var keyframe = {
                time: time,
                value: val
            };

            // Easing Data
            var easeInArr = prop.keyInTemporalEase(k);
            var easeOutArr = prop.keyOutTemporalEase(k);

            // Temporal Ease повертає масив (для 2D/3D властивостей) або один об'єкт (для 1D)
            // Беремо перший вимір (x/основне значення) для спрощення переходу в GSAP CustomEase
            var easeIn = (easeInArr instanceof Array) ? easeInArr[0] : easeInArr;
            var easeOut = (easeOutArr instanceof Array) ? easeOutArr[0] : easeOutArr;

            if (easeIn) {
                keyframe.easeIn = {
                    influence: easeIn.influence,
                    speed: easeIn.speed
                };
            }
            if (easeOut) {
                keyframe.easeOut = {
                    influence: easeOut.influence,
                    speed: easeOut.speed
                };
            }
            
            result.keyframes.push(keyframe);
        }
    }

    return result;
}

function convertTimeline() {
    try {
        var comp = app.project.activeItem;

        if (!comp || !(comp instanceof CompItem)) {
            return "error:NO_COMP";
        }

        var compData = {
            name: comp.name,
            width: comp.width,
            height: comp.height,
            duration: comp.duration,
            fps: comp.frameRate,
            layers: []
        };

        for (var i = 1; i <= comp.numLayers; i++) {
            var layer = comp.layer(i);
            var layerData = {
                name: layer.name,
                index: layer.index,
                type: layer.hasVideo ? "visual" : "other"
            };

            if (layer instanceof TextLayer) {
                layerData.type = "text";
                layerData.content = layer.property("Source Text").value.text;
            } else if (layer instanceof AVLayer && layer.source instanceof FootageItem && layer.source.mainSource.file) {
                layerData.type = "image";
                layerData.filePath = layer.source.mainSource.file.fsName;
            }

            layerData.transform = {
                position: extractProperty(layer.transform.position),
                scale: extractProperty(layer.transform.scale),
                rotation: extractProperty(layer.transform.rotation),
                opacity: extractProperty(layer.transform.opacity)
            };
            compData.layers.push(layerData);
        }

        var jsonStr = serializeJSON(compData);
        var tempFolder = Folder.temp;
        if (!tempFolder.exists) tempFolder.create();
        var fileName = "galika_export_" + Math.round(Date.now() / 1000) + ".json";
        var file = File(tempFolder.fsName + "/" + fileName);
        file.encoding = "UTF-8";
        file.open("w");
        file.write(jsonStr);
        file.close();
        return file.fsName;
    } catch (err) {
        return "error:" + err.message;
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